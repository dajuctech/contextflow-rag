import hashlib
import uuid
from pathlib import Path

from sqlalchemy import text

from contextflow_rag.core.access import require_document, require_kb, require_manager
from contextflow_rag.core.config import ROOT
from contextflow_rag.core.exceptions import Conflict, IngestionError
from contextflow_rag.core.telemetry import audit
from contextflow_rag.core.types import Principal
from contextflow_rag.database.connection import get_engine
from contextflow_rag.ingestion.chunker import CHUNKING_REVISION, chunk_text
from contextflow_rag.ingestion.parser import parse_file, validate_file

RAW_DIR = ROOT / "data/raw"


def fail_job(job_id: str, code: str = "processing_failed") -> None:
    with get_engine().begin() as connection:
        job = (
            connection.execute(
                text("SELECT * FROM ingestion_jobs WHERE id=:id FOR UPDATE"), {"id": job_id}
            )
            .mappings()
            .one()
        )
        if job["status"] in {"ready", "failed"}:
            return
        connection.execute(
            text("""
            DELETE FROM document_chunks WHERE document_id=:doc AND document_version=:version
        """),
            {"doc": job["document_id"], "version": job["document_version"]},
        )
        connection.execute(
            text("""
            UPDATE ingestion_jobs SET status='failed', error_code=:code,
                finished_at=CURRENT_TIMESTAMP WHERE id=:id
        """),
            {"code": code, "id": job_id},
        )
        # On update failure the previous active version remains searchable.
        connection.execute(
            text("""
            UPDATE documents SET status='failed' WHERE id=:id AND version=0
        """),
            {"id": job["document_id"]},
        )


def stage_document(
    raw: bytes,
    filename: str,
    principal: Principal,
    *,
    knowledge_base_id: str,
    document_id: str | None = None,
    title: str | None = None,
    category: str | None = None,
    language: str = "en",
    force: bool = False,
) -> dict:
    require_manager(principal)
    suffix = validate_file(raw, filename)
    filename = Path(filename.replace("\\", "/")).name[:255]
    digest = hashlib.sha256(raw).hexdigest()
    job_id = str(uuid.uuid4())
    document_id = document_id or "DOC-" + uuid.uuid4().hex[:20]
    # A UUID is used for storage, so a hostile filename cannot escape RAW_DIR.
    raw_filename = job_id + suffix
    with get_engine().begin() as connection:
        require_kb(connection, principal, knowledge_base_id, write=True)
        doc = (
            connection.execute(
                text("SELECT * FROM documents WHERE id=:id FOR UPDATE"), {"id": document_id}
            )
            .mappings()
            .first()
        )
        if doc is not None:
            require_document(connection, principal, document_id, write=True)
            if doc["knowledge_base_id"] != knowledge_base_id:
                raise Conflict("Updates cannot move documents between knowledge bases")
        duplicate = connection.execute(
            text("""
            SELECT id FROM documents WHERE knowledge_base_id=:kb AND content_hash=:hash
        """),
            {"kb": knowledge_base_id, "hash": digest},
        ).scalar()
        if duplicate is not None and not (force and duplicate == document_id):
            return {"document_id": duplicate, "job_id": None, "status": "already_ready"}
        if doc is None:
            connection.execute(
                text("""
                INSERT INTO documents (id,knowledge_base_id,title,filename,file_type,category,language)
                VALUES (:id,:kb,:title,:filename,:type,:category,:language)
            """),
                {
                    "id": document_id,
                    "kb": knowledge_base_id,
                    "title": title or filename,
                    "filename": filename,
                    "type": suffix[1:],
                    "category": category,
                    "language": language,
                },
            )
        busy = connection.execute(
            text("""
            SELECT 1 FROM ingestion_jobs WHERE document_id=:id AND status IN ('processing','embedding')
        """),
            {"id": document_id},
        ).first()
        if busy:
            raise Conflict("An ingestion job is already running; inspect it before retrying")
        latest = connection.execute(
            text("""
            SELECT MAX(document_version) FROM ingestion_jobs WHERE document_id=:id
        """),
            {"id": document_id},
        ).scalar()
        version = max(latest or 0, doc["version"] if doc else 0) + 1
        connection.execute(
            text("""
            INSERT INTO ingestion_jobs
            (id,document_id,document_version,status,raw_filename,content_hash,
             source_filename,proposed_title,proposed_category,proposed_language)
            VALUES (:id,:doc,:version,'processing',:raw,:hash,:filename,:title,:category,:language)
        """),
            {
                "id": job_id,
                "doc": document_id,
                "version": version,
                "raw": raw_filename,
                "hash": digest,
                "filename": filename,
                "title": title or (doc["title"] if doc else filename),
                "category": category
                if category is not None
                else (doc["category"] if doc else None),
                "language": language,
            },
        )
        connection.execute(
            text("UPDATE documents SET status='processing' WHERE id=:id AND version=0"),
            {"id": document_id},
        )
        audit(connection, principal.user_id, "ingestion_started", document_id)
    try:
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        raw_path = RAW_DIR / raw_filename
        raw_path.write_bytes(raw)
        raw_path.chmod(0o600)
        sections = parse_file(raw_path)
        chunks = [(piece, section) for section in sections for piece in chunk_text(section.text)]
        if not chunks or len(chunks) > 2000:
            raise IngestionError("No chunks or more than 2000 chunks")
        with get_engine().begin() as connection:
            # Re-check the job after expensive parsing; an operator may have cancelled it.
            job = connection.execute(
                text("SELECT status FROM ingestion_jobs WHERE id=:id FOR UPDATE"), {"id": job_id}
            ).scalar_one()
            if job != "processing":
                raise Conflict("Ingestion job is no longer processing")
            for index, (piece, section) in enumerate(chunks):
                connection.execute(
                    text("""
                    INSERT INTO document_chunks
                        (id,document_id,document_version,chunk_index,content,page_number,
                         section,source_record_id,chunking_revision)
                    VALUES (:id,:doc,:version,:index,:content,:page,:section,:record,:revision)
                """),
                    {
                        "id": f"{document_id}:v{version}:{index:04d}",
                        "doc": document_id,
                        "version": version,
                        "index": index,
                        "content": piece,
                        "page": section.page,
                        "section": section.heading,
                        "record": section.record_id,
                        "revision": CHUNKING_REVISION,
                    },
                )
            connection.execute(
                text("""
                UPDATE ingestion_jobs SET status='embedding', chunks_created=:n WHERE id=:id
            """),
                {"id": job_id, "n": len(chunks)},
            )
            connection.execute(
                text("UPDATE documents SET status='embedding' WHERE id=:id AND version=0"),
                {"id": document_id},
            )
        return {"document_id": document_id, "job_id": job_id, "status": "embedding"}
    except Exception as exc:
        fail_job(job_id)
        if isinstance(exc, (IngestionError, Conflict)):
            raise
        raise IngestionError("Ingestion failed; inspect the job status") from exc

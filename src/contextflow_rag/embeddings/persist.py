from sqlalchemy import text

from contextflow_rag.core.access import require_document, require_manager
from contextflow_rag.core.config import get_settings
from contextflow_rag.core.exceptions import Conflict, IngestionError, NotFound
from contextflow_rag.core.telemetry import audit
from contextflow_rag.core.types import Principal
from contextflow_rag.database.connection import get_engine
from contextflow_rag.embeddings.local import embed_texts, to_vector_literal
from contextflow_rag.ingestion.pipeline import fail_job


def finish_job(job_id: str, principal: Principal) -> dict:
    require_manager(principal)
    with get_engine().connect() as connection:
        job = (
            connection.execute(text("SELECT * FROM ingestion_jobs WHERE id=:id"), {"id": job_id})
            .mappings()
            .first()
        )
        if job is None:
            raise NotFound("Job not found")
        require_document(connection, principal, job["document_id"], write=True)
        if job["status"] == "ready":
            return {"document_id": job["document_id"], "job_id": job_id, "status": "ready"}
        if job["status"] != "embedding":
            raise Conflict("Job must be awaiting embeddings; retry failed jobs by re-uploading")
        rows = (
            connection.execute(
                text("""
            SELECT id, content FROM document_chunks
            WHERE document_id=:doc AND document_version=:version ORDER BY chunk_index
        """),
                {"doc": job["document_id"], "version": job["document_version"]},
            )
            .mappings()
            .all()
        )
    settings = get_settings()
    try:
        if not rows:
            raise IngestionError("Cannot activate an empty document")
        # CPU/network work happens before the write transaction.
        vectors = embed_texts([row["content"] for row in rows])
        if len(vectors) != len(rows):
            raise IngestionError("Embedding count mismatch")
        with get_engine().begin() as connection:
            state = connection.execute(
                text("SELECT status FROM ingestion_jobs WHERE id=:id FOR UPDATE"), {"id": job_id}
            ).scalar_one()
            if state != "embedding":
                raise Conflict("Another worker completed or cancelled this job")
            require_document(connection, principal, job["document_id"], write=True)
            for row, vector in zip(rows, vectors, strict=True):
                connection.execute(
                    text("""
                    UPDATE document_chunks SET embedding=:vec, embedding_model=:model,
                        embedding_revision=:revision WHERE id=:id
                """),
                    {
                        "id": row["id"],
                        "vec": to_vector_literal(vector),
                        "model": settings.embedding_model,
                        "revision": settings.embedding_revision,
                    },
                )
            connection.execute(
                text("""
                UPDATE documents SET version=:version, content_hash=:hash, status='ready',
                    filename=:filename,file_type=:type,title=:title,category=:category,language=:language
                WHERE id=:id
            """),
                {
                    "id": job["document_id"],
                    "version": job["document_version"],
                    "hash": job["content_hash"],
                    "filename": job["source_filename"],
                    "type": job["raw_filename"].rsplit(".", 1)[1],
                    "title": job["proposed_title"],
                    "category": job["proposed_category"],
                    "language": job["proposed_language"],
                },
            )
            connection.execute(
                text("""
                UPDATE ingestion_jobs SET status='ready', finished_at=CURRENT_TIMESTAMP WHERE id=:id
            """),
                {"id": job_id},
            )
            audit(connection, principal.user_id, "document_activated", job["document_id"])
        return {"document_id": job["document_id"], "job_id": job_id, "status": "ready"}
    except Exception as exc:
        fail_job(job_id, "embedding_failed")
        if isinstance(exc, Conflict):
            raise
        raise IngestionError("Embedding failed; previous active version is retained") from exc

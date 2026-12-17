import json
import uuid

from sqlalchemy import text

from contextflow_rag.core.access import require_document, require_kb, require_manager
from contextflow_rag.core.exceptions import Conflict, NotFound, PermissionDenied
from contextflow_rag.core.telemetry import audit
from contextflow_rag.database.connection import get_engine
from contextflow_rag.ingestion.pipeline import RAW_DIR


def list_kbs(principal):
    with get_engine().connect() as connection:
        return [
            dict(row)
            for row in connection.execute(
                text("""
            SELECT k.*, p.can_write FROM knowledge_bases k
            JOIN document_permissions p ON p.knowledge_base_id=k.id
            WHERE p.role=:role AND p.can_read=TRUE ORDER BY k.id
        """),
                {"role": principal.role},
            ).mappings()
        ]


def list_documents(principal, limit=20, offset=0):
    with get_engine().connect() as connection:
        return [
            dict(row)
            for row in connection.execute(
                text("""
            SELECT d.*, (SELECT COUNT(*) FROM document_chunks c
                         WHERE c.document_id=d.id AND c.document_version=d.version) AS chunks
            FROM documents d JOIN document_permissions p ON p.knowledge_base_id=d.knowledge_base_id
            WHERE p.role=:role AND p.can_read=TRUE ORDER BY d.id LIMIT :limit OFFSET :offset
        """),
                {"role": principal.role, "limit": limit, "offset": offset},
            ).mappings()
        ]


def inspect_document(principal, document_id):
    with get_engine().connect() as connection:
        doc = require_document(connection, principal, document_id)
        chunks = (
            connection.execute(
                text("""
            SELECT id,document_version,chunk_index,content,page_number,section,source_record_id
            FROM document_chunks WHERE document_id=:id AND document_version=:version
            ORDER BY chunk_index LIMIT 100
        """),
                {"id": document_id, "version": doc["version"]},
            )
            .mappings()
            .all()
        )
        return {**doc, "chunks": [dict(row) for row in chunks]}


def delete_document(principal, document_id):
    require_manager(principal)
    with get_engine().begin() as connection:
        require_document(connection, principal, document_id, write=True)
        busy = connection.execute(
            text("""
            SELECT 1 FROM ingestion_jobs WHERE document_id=:id AND status IN ('processing','embedding')
        """),
            {"id": document_id},
        ).first()
        if busy:
            raise Conflict("Cancel or complete the ingestion job before deleting")
        files = (
            connection.execute(
                text("SELECT raw_filename FROM ingestion_jobs WHERE document_id=:id"),
                {"id": document_id},
            )
            .scalars()
            .all()
        )
        # Scrub stored answer text which cited a deleted document, not just retrieval rows.
        for message in connection.execute(
            text("SELECT id,source_documents FROM messages")
        ).mappings():
            if document_id in json.loads(message["source_documents"]):
                connection.execute(
                    text("""
                    UPDATE messages SET answer='[Source deleted]', source_documents='[]' WHERE id=:id
                """),
                    {"id": message["id"]},
                )
        connection.execute(
            text("DELETE FROM document_chunks WHERE document_id=:id"), {"id": document_id}
        )
        connection.execute(
            text("DELETE FROM ingestion_jobs WHERE document_id=:id"), {"id": document_id}
        )
        connection.execute(text("DELETE FROM documents WHERE id=:id"), {"id": document_id})
        audit(connection, principal.user_id, "document_deleted", document_id)
    failures = 0
    for filename in files:
        try:
            (RAW_DIR / filename).unlink(missing_ok=True)
        except OSError:
            failures += 1
    return {"deleted": document_id, "raw_file_cleanup_pending": failures}


def get_job(principal, job_id):
    with get_engine().connect() as connection:
        job = (
            connection.execute(
                text("""
            SELECT id,document_id,document_version,status,chunks_created,error_code,started_at,finished_at
            FROM ingestion_jobs WHERE id=:id
        """),
                {"id": job_id},
            )
            .mappings()
            .first()
        )
        if job is None:
            raise NotFound("Job not found")
        require_document(connection, principal, job["document_id"])
        return dict(job)


def create_kb(principal, body):
    require_manager(principal)
    with get_engine().begin() as connection:
        if connection.execute(
            text("SELECT 1 FROM knowledge_bases WHERE id=:id"), {"id": body.id}
        ).first():
            raise Conflict("Knowledge base already exists")
        connection.execute(
            text("""
            INSERT INTO knowledge_bases (id,name,visibility) VALUES (:id,:name,:visibility)
        """),
            body.model_dump(),
        )
        # New KBs are private to managers/admin until an explicit grant. visibility is a label.
        for role in {"admin", principal.role}:
            connection.execute(
                text("""
                INSERT INTO document_permissions (knowledge_base_id,role,can_read,can_write)
                VALUES (:id,:role,TRUE,TRUE)
            """),
                {"id": body.id, "role": role},
            )
        audit(connection, principal.user_id, "knowledge_base_created", body.id)
    return body.model_dump()


def patch_document(principal, document_id, body):
    require_manager(principal)
    values = body.model_dump(exclude_none=True)
    if not values:
        raise ValueError("Supply at least one metadata field")
    with get_engine().begin() as connection:
        require_document(connection, principal, document_id, write=True)
        # Keys can only come from DocumentPatch, whose extra fields are forbidden.
        setters = ", ".join(f"{name}=:{name}" for name in values)
        connection.execute(
            text(f"UPDATE documents SET {setters} WHERE id=:id"), {**values, "id": document_id}
        )
        audit(connection, principal.user_id, "document_metadata_updated", document_id)
    return inspect_document(principal, document_id)


def feedback(principal, body):
    with get_engine().begin() as connection:
        owned = connection.execute(
            text("""
            SELECT 1 FROM messages m JOIN conversations c ON c.id=m.conversation_id
            WHERE m.id=:id AND c.user_id=:user
        """),
            {"id": body.message_id, "user": principal.user_id},
        ).first()
        if not owned:
            raise NotFound("Message not found")
        connection.execute(
            text("INSERT INTO feedback (id,message_id,rating) VALUES (:id,:message,:rating)"),
            {"id": str(uuid.uuid4()), "message": body.message_id, "rating": body.rating},
        )
    return {"saved": True}


def settings_view(principal):
    from contextflow_rag.core.config import get_settings

    if principal.role not in {"admin", "auditor"}:
        raise PermissionDenied("Administrator or auditor required")
    settings = get_settings()
    # An explicit allowlist prevents accidental secrets in a model_dump() response.
    names = (
        "app_env",
        "embedding_model",
        "embedding_revision",
        "embedding_dim",
        "top_k",
        "rrf_k",
        "context_byte_budget",
        "model_context_tokens",
        "max_output_tokens",
        "bedrock_text_model_id",
    )
    return {name: getattr(settings, name) for name in names}


def update_permission(principal, kb, role, body):
    from contextflow_rag.core.types import ROLES

    if principal.role != "admin" or role not in ROLES:
        raise PermissionDenied("Administrator and known role required")
    if body.can_write and (role not in {"admin", "knowledge_manager"} or not body.can_read):
        raise ValueError("Write requires read access and a manager role")
    if role == "agent_service" and (body.can_write or (body.can_read and kb != "techmart-public")):
        raise PermissionDenied("Agent service may only read techmart-public")
    with get_engine().begin() as connection:
        require_kb(connection, principal, kb, write=True)
        connection.execute(
            text("""
            INSERT INTO document_permissions (knowledge_base_id,role,can_read,can_write)
            VALUES (:kb,:role,:read,:write)
            ON DUPLICATE KEY UPDATE can_read=VALUES(can_read),can_write=VALUES(can_write)
        """),
            {"kb": kb, "role": role, "read": body.can_read, "write": body.can_write},
        )
        audit(connection, principal.user_id, "permission_updated", kb)
    return {"updated": True}

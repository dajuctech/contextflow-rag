import json
import uuid

from sqlalchemy import text

from contextflow_rag.core.access import require_document
from contextflow_rag.core.exceptions import NotFound, PermissionDenied
from contextflow_rag.core.types import Principal
from contextflow_rag.database.connection import get_engine


def recent_history(principal: Principal, conversation_id: str) -> list[dict]:
    with get_engine().connect() as connection:
        owned = connection.execute(
            text("""
            SELECT 1 FROM conversations WHERE id=:id AND user_id=:user
        """),
            {"id": conversation_id, "user": principal.user_id},
        ).first()
        if not owned:
            raise NotFound("Conversation not found")
        rows = (
            connection.execute(
                text("""
            SELECT * FROM messages WHERE conversation_id=:id
            ORDER BY created_at DESC,id DESC LIMIT 6
        """),
                {"id": conversation_id},
            )
            .mappings()
            .all()
        )
        result = []
        for row in reversed(rows):
            visible = True
            for document_id in json.loads(row["source_documents"]):
                if document_id.startswith("PRODUCT:"):
                    continue
                try:
                    require_document(connection, principal, document_id)
                except (NotFound, PermissionDenied):
                    visible = False
            # A changed permission or deletion must not leak content through stored answers.
            result.append(
                {
                    "question": row["question"][:2000],
                    "answer": row["answer"] if visible else "[Source no longer available]",
                    "message_id": row["id"],
                    "status": row["status"],
                }
            )
        return result


def save_exchange(
    principal: Principal, conversation_id: str | None, question: str, result: dict
) -> dict:
    conversation_id = conversation_id or str(uuid.uuid4())
    message_id = str(uuid.uuid4())
    with get_engine().begin() as connection:
        existing = connection.execute(
            text("SELECT user_id FROM conversations WHERE id=:id"), {"id": conversation_id}
        ).scalar()
        if existing is None:
            connection.execute(
                text("INSERT INTO conversations (id,user_id) VALUES (:id,:user)"),
                {"id": conversation_id, "user": principal.user_id},
            )
        elif existing != principal.user_id:
            raise NotFound("Conversation not found")
        connection.execute(
            text("""
            INSERT INTO messages (id,conversation_id,question,answer,source_documents,status)
            VALUES (:id,:conversation,:question,:answer,:sources,:status)
        """),
            {
                "id": message_id,
                "conversation": conversation_id,
                "question": question,
                "answer": result["answer"],
                "status": result["status"],
                "sources": json.dumps(sorted({c["document_id"] for c in result["citations"]})),
            },
        )
    return {**result, "conversation_id": conversation_id, "message_id": message_id}

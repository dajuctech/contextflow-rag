from sqlalchemy import text

from contextflow_rag.core.exceptions import NotFound, PermissionDenied
from contextflow_rag.core.types import Principal
from contextflow_rag.database.connection import get_engine


def principal_for(user_id: str) -> Principal:
    # Trusted CLI entry points only. HTTP obtains user_id from a verified token.
    with get_engine().connect() as connection:
        row = (
            connection.execute(
                text("SELECT id, role FROM users WHERE id=:id AND active=TRUE"), {"id": user_id}
            )
            .mappings()
            .first()
        )
    if row is None:
        raise PermissionDenied("Unknown or inactive identity")
    return Principal(row["id"], row["role"])


def require_kb(connection, principal: Principal, kb: str, *, write: bool = False) -> None:
    # The SQL column is a fixed choice in our code; no user supplies an identifier.
    column = "can_write" if write else "can_read"
    permitted = connection.execute(
        text(f"""
        SELECT 1 FROM document_permissions
        WHERE knowledge_base_id=:kb AND role=:role AND {column}=TRUE
    """),
        {"kb": kb, "role": principal.role},
    ).first()
    if permitted is None:
        raise PermissionDenied("Knowledge base access denied")


def require_document(connection, principal: Principal, document_id: str, *, write=False):
    row = (
        connection.execute(text("SELECT * FROM documents WHERE id=:id"), {"id": document_id})
        .mappings()
        .first()
    )
    if row is None:
        raise NotFound("Document not found")
    require_kb(connection, principal, row["knowledge_base_id"], write=write)
    return dict(row)


def require_manager(principal: Principal) -> None:
    if principal.role not in {"knowledge_manager", "admin"}:
        raise PermissionDenied("A knowledge manager or administrator is required")

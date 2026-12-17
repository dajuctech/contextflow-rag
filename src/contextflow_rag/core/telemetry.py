import json
import logging
import uuid
from datetime import datetime, timezone

from sqlalchemy import text

from contextflow_rag.database.connection import get_engine

logger = logging.getLogger("contextflow")


def event(name: str, **fields):
    # Callers supply safe metadata only. Never pass questions, answers, tokens or file text.
    logger.info(
        json.dumps(
            {"time": datetime.now(timezone.utc).isoformat(), "event": name, **fields}, default=str
        )
    )


def audit(connection, user_id: str, action: str, resource_id: str):
    connection.execute(
        text("""
        INSERT INTO audit_events (id,user_id,action,resource_id) VALUES (:id,:user,:action,:resource)
    """),
        {"id": str(uuid.uuid4()), "user": user_id, "action": action, "resource": resource_id},
    )


def record_retrieval(user_id: str, method: str, chars: int, hits: int, latency_ms: float):
    with get_engine().begin() as connection:
        connection.execute(
            text("""
            INSERT INTO retrieval_logs (id,user_id,method,query_chars,hits,latency_ms)
            VALUES (:id,:user,:method,:chars,:hits,:ms)
        """),
            {
                "id": str(uuid.uuid4()),
                "user": user_id,
                "method": method,
                "chars": chars,
                "hits": hits,
                "ms": latency_ms,
            },
        )


def record_generation(user_id: str, status: str, model: str, usage: dict, latency_ms: float):
    with get_engine().begin() as connection:
        connection.execute(
            text("""
            INSERT INTO generation_logs
                (id,user_id,model_id,status,input_tokens,output_tokens,latency_ms)
            VALUES (:id,:user,:model,:status,:input,:output,:ms)
        """),
            {
                "id": str(uuid.uuid4()),
                "user": user_id,
                "model": model,
                "status": status,
                "input": usage.get("inputTokens"),
                "output": usage.get("outputTokens"),
                "ms": latency_ms,
            },
        )

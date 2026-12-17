import hashlib
import threading
import time
from collections import deque

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import text

from contextflow_rag.core.config import get_settings
from contextflow_rag.core.types import Principal
from contextflow_rag.database.connection import get_engine

bearer = HTTPBearer(auto_error=False)
_requests: dict[str, deque] = {}
_lock = threading.Lock()


def get_principal(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> Principal:
    if get_settings().app_env != "local":
        raise HTTPException(503, "Local lab authentication disabled; configure verified OIDC first")
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(401, "Bearer token required", headers={"WWW-Authenticate": "Bearer"})
    digest = hashlib.sha256(credentials.credentials.encode()).hexdigest()
    with get_engine().connect() as connection:
        row = (
            connection.execute(
                text("""
            SELECT id,role FROM users WHERE token_hash=:hash AND active=TRUE
        """),
                {"hash": digest},
            )
            .mappings()
            .first()
        )
    if row is None:
        raise HTTPException(401, "Invalid token", headers={"WWW-Authenticate": "Bearer"})
    principal = Principal(row["id"], row["role"])
    # A bounded per-known-user, per-process limiter for the one-worker local lab.
    now = time.monotonic()
    with _lock:
        queue = _requests.setdefault(principal.user_id, deque())
        while queue and queue[0] <= now - 60:
            queue.popleft()
        if len(queue) >= get_settings().rate_limit_per_minute:
            raise HTTPException(429, "Too many requests", headers={"Retry-After": "60"})
        queue.append(now)
    return principal


def human_user(principal: Principal = Depends(get_principal)) -> Principal:
    if principal.role == "agent_service":
        raise HTTPException(403, "Service identity is restricted to search endpoints")
    return principal

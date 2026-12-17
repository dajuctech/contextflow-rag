"""SQLite adapter for OFFLINE control-flow tests, not proof of TiDB search/index behavior."""

import importlib
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.pool import StaticPool

from contextflow_rag.core.config import get_settings

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def database(monkeypatch, tmp_path):
    monkeypatch.setenv("TIDB_HOST", "offline.invalid")
    monkeypatch.setenv("TIDB_USER", "offline")
    monkeypatch.setenv("TIDB_PASSWORD", "offline")
    monkeypatch.setenv("EMBEDDING_REVISION", "a" * 40)
    monkeypatch.setenv("APP_ENV", "local")
    get_settings.cache_clear()
    engine = create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )

    @event.listens_for(engine, "before_cursor_execute", retval=True)
    def adapt(connection, cursor, statement, parameters, context, many):
        statement = statement.replace(" FOR UPDATE", "").replace(
            "INSERT IGNORE", "INSERT OR IGNORE"
        )
        if "ON DUPLICATE KEY UPDATE" in statement:
            statement = statement.replace(
                "ON DUPLICATE KEY UPDATE", "ON CONFLICT(knowledge_base_id,role) DO UPDATE SET"
            )
            statement = re.sub(r"VALUES\((\w+)\)", r"excluded.\1", statement)

        def convert(value):
            return str(value) if isinstance(value, Decimal) else value

        if isinstance(parameters, tuple):
            parameters = tuple(convert(value) for value in parameters)
        return statement, parameters

    def distance(a, b):
        if a is None or b is None:
            return None
        x, y = json.loads(a), json.loads(b)
        norm = sum(v * v for v in x) ** 0.5 * sum(v * v for v in y) ** 0.5
        return 1 - sum(i * j for i, j in zip(x, y, strict=True)) / norm if norm else None

    with engine.begin() as connection:
        driver = connection.connection.driver_connection
        driver.create_function("VEC_COSINE_DISTANCE", 2, distance)
        driver.create_function(
            "FTS_MATCH_WORD",
            2,
            lambda q, c: len(
                set(re.findall(r"\w+", q.lower())) & set(re.findall(r"\w+", c.lower()))
            ),
        )
        ddl = (ROOT / "sql/01_schema.sql").read_text()
        ddl = re.sub(r"ON UPDATE CURRENT_TIMESTAMP", "", ddl)
        ddl = re.sub(r"VECTOR\(384\)", "TEXT", ddl)
        ddl = re.sub(r"^\s*INDEX [^\n]+\n", "", ddl, flags=re.M)
        ddl = re.sub(r"UNIQUE KEY \w+ ", "UNIQUE ", ddl)
        for statement in ddl.split(";"):
            if statement.strip():
                connection.exec_driver_sql(statement)
    # Patch each module's imported function, not just the original definition.
    modules = [
        "core.access",
        "api.services",
        "api.dependencies",
        "api.routes",
        "core.telemetry",
        "ingestion.pipeline",
        "embeddings.persist",
        "retrieval.queries",
        "rag.history",
        "evaluation.runner",
    ]
    for name in modules:
        module = importlib.import_module("contextflow_rag." + name)
        if hasattr(module, "get_engine"):
            monkeypatch.setattr(module, "get_engine", lambda: engine)
    pipeline = importlib.import_module("contextflow_rag.ingestion.pipeline")
    monkeypatch.setattr(pipeline, "RAW_DIR", tmp_path / "raw")
    services = importlib.import_module("contextflow_rag.api.services")
    monkeypatch.setattr(services, "RAW_DIR", tmp_path / "raw")
    sys.path.insert(0, str(ROOT / "scripts"))
    samples = importlib.import_module("make_samples")
    monkeypatch.setattr(samples, "ROOT", tmp_path)
    samples.main()
    seed = importlib.import_module("seed")
    monkeypatch.setattr(seed, "ROOT", tmp_path)
    monkeypatch.setattr(seed, "get_engine", lambda: engine)
    seed.seed()
    from contextflow_rag.api.dependencies import _requests

    _requests.clear()
    yield engine
    engine.dispose()
    get_settings.cache_clear()


@pytest.fixture
def active_document(database, monkeypatch):
    from contextflow_rag.core.types import Principal
    from contextflow_rag.embeddings import persist
    from contextflow_rag.ingestion.pipeline import stage_document

    monkeypatch.setattr(persist, "embed_texts", lambda texts: [[1.0] + [0.0] * 383 for _ in texts])

    def ingest(
        content=b"Return unused products within 30 days for a refund.",
        doc="DOC001",
        kb="techmart-public",
    ):
        result = stage_document(
            content,
            doc + ".txt",
            Principal("admin-demo", "admin"),
            document_id=doc,
            knowledge_base_id=kb,
        )
        if result["job_id"]:
            persist.finish_job(result["job_id"], Principal("admin-demo", "admin"))
        return result

    return ingest

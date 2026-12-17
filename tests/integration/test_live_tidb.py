import os
import uuid

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from contextflow_rag.core.config import get_settings
from contextflow_rag.core.types import Principal
from contextflow_rag.database.connection import get_engine
from contextflow_rag.retrieval.queries import Filters, full_text_search

pytestmark = pytest.mark.integration


@pytest.fixture(autouse=True)
def dedicated_database():
    if os.getenv("CONTEXTFLOW_LIVE_TESTS") != "1":
        pytest.skip("Opt in with CONTEXTFLOW_LIVE_TESTS=1")
    if get_settings().tidb_database != "contextflow_test":
        pytest.fail("Live tests require a separately migrated/seeded contextflow_test database")


def test_native_fulltext_and_permissions():
    hits = full_text_search(
        "refund",
        Principal("customer-demo", "customer"),
        filters=Filters(knowledge_base_id="techmart-public"),
    )
    assert any(hit["document_id"] == "DOC001" and hit["score"] > 0 for hit in hits)
    assert all(hit["document_id"] != "DOC010" for hit in hits)


def test_foreign_key_rejects_missing_knowledge_base():
    with get_engine().connect() as connection:
        transaction = connection.begin()
        try:
            with pytest.raises(IntegrityError):
                connection.execute(
                    text("""
                    INSERT INTO documents (id,knowledge_base_id,title,filename,file_type)
                    VALUES (:id,'missing-kb-for-test','Test','test.txt','txt')
                """),
                    {"id": "fk-test-" + uuid.uuid4().hex[:16]},
                )
        finally:
            transaction.rollback()

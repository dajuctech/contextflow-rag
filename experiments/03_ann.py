"""ANN experiment over PUBLIC synthetic data only, never a customer request path."""

from sqlalchemy import text

from contextflow_rag.database.connection import get_engine
from contextflow_rag.embeddings.local import embed_query, to_vector_literal

vector = to_vector_literal(embed_query("How long may I return a product?"))
params = {"vec": vector}
# Stage 9 creates this public-only copy with the same local embedding model/revision.
sql = """SELECT id,VEC_COSINE_DISTANCE(embedding,:vec) AS distance
         FROM ann_public_chunks ORDER BY distance LIMIT 5"""
with get_engine().connect() as connection:
    plan = connection.execute(text("EXPLAIN " + sql), params).all()
    plan_text = "\n".join(str(row) for row in plan)
    print(plan_text)
    if "annIndex:" not in plan_text:
        raise RuntimeError("No ANN plan found; do not report an ANN recall result")
    approximate = {row[0] for row in connection.execute(text(sql), params)}
    # Non-null-distance pre-filter forces the documented exact-scan pattern.
    exact_sql = """SELECT id,VEC_COSINE_DISTANCE(embedding,:vec) AS distance
        FROM ann_public_chunks WHERE VEC_COSINE_DISTANCE(embedding,:vec) IS NOT NULL
        ORDER BY distance LIMIT 5"""
    exact = {row[0] for row in connection.execute(text(exact_sql), params)}
print(
    {
        "ann_recall_at_5": len(approximate & exact) / len(exact) if exact else None,
        "scope": "same frozen public synthetic corpus; ties at the boundary need manual review",
    }
)

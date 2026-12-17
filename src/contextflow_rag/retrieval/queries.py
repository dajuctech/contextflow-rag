import re
from datetime import datetime
from decimal import Decimal
from time import perf_counter

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import text

from contextflow_rag.core.config import get_settings
from contextflow_rag.core.telemetry import record_retrieval
from contextflow_rag.core.types import Principal
from contextflow_rag.database.connection import get_engine
from contextflow_rag.embeddings.local import embed_query, to_vector_literal


class Filters(BaseModel):
    model_config = ConfigDict(extra="forbid")
    knowledge_base_id: str | None = Field(default=None, max_length=64)
    category: str | None = Field(default=None, max_length=64)
    file_type: str | None = Field(default=None, pattern=r"^(pdf|txt|md|csv|json)$")
    language: str | None = Field(default=None, max_length=16)
    created_after: datetime | None = None


COLUMNS = """c.id AS chunk_id, c.document_id, c.document_version, c.content,
             c.page_number, c.section, c.source_record_id, d.title,
             d.knowledge_base_id, d.file_type, d.category, d.language"""
FROM = """FROM document_chunks c JOIN documents d ON d.id=c.document_id
          JOIN document_permissions p ON p.knowledge_base_id=d.knowledge_base_id"""


def eligible(principal: Principal, filters: Filters) -> tuple[str, dict]:
    # These predicates run BEFORE ranking and LIMIT in every candidate query.
    parts = ["p.role=:role", "p.can_read=TRUE", "d.status='ready'", "c.document_version=d.version"]
    params: dict = {"role": principal.role}
    for name in ("knowledge_base_id", "category", "file_type", "language"):
        value = getattr(filters, name)
        if value is not None:
            parts.append(f"d.{name}=:{name}")  # names are fixed in this loop
            params[name] = value
    if filters.created_after is not None:
        parts.append("d.created_at>=:created_after")
        params["created_after"] = filters.created_after
    return " AND ".join(parts), params


def check_query(query: str, limit: int) -> str:
    query = query.strip()
    if not query or len(query) > get_settings().max_query_chars or not 1 <= limit <= 100:
        raise ValueError("Query or result limit is outside the supported range")
    return query


def keyword_search(
    query: str, principal: Principal, *, filters: Filters | None = None, limit: int = 5
) -> list[dict]:
    query = check_query(query, limit)
    terms = list(dict.fromkeys(re.findall(r"\w+", query.lower())))[:12]
    if not terms:
        return []
    where, params = eligible(principal, filters or Filters())
    # Escape LIKE wildcards even though terms currently contain word characters only.
    matches = []
    for i, term in enumerate(terms):
        params[f"t{i}"] = "%" + term.replace("!", "!!").replace("%", "!%").replace("_", "!_") + "%"
        matches.append(f"LOWER(c.content) LIKE :t{i} ESCAPE '!' ")
    params["limit"] = limit
    score = " + ".join(f"CASE WHEN {match} THEN 1 ELSE 0 END" for match in matches)
    sql = f"""SELECT {COLUMNS}, ({score}) AS score {FROM}
              WHERE {where} AND ({" OR ".join(matches)})
              ORDER BY score DESC, c.id LIMIT :limit"""
    return fetch(sql, params)


def full_text_search(
    query: str, principal: Principal, *, filters: Filters | None = None, limit: int = 5
) -> list[dict]:
    query = check_query(query, limit)
    where, params = eligible(principal, filters or Filters())
    params.update(query=query, limit=limit)
    return fetch(
        f"""SELECT {COLUMNS}, FTS_MATCH_WORD(:query,c.content) AS score {FROM}
                     WHERE {where} AND FTS_MATCH_WORD(:query,c.content)
                     ORDER BY score DESC LIMIT :limit""",
        params,
    )


def vector_search(
    query: str, principal: Principal, *, filters: Filters | None = None, limit: int = 5
) -> list[dict]:
    query = check_query(query, limit)
    settings = get_settings()
    where, params = eligible(principal, filters or Filters())
    params.update(
        qvec=to_vector_literal(embed_query(query)),
        limit=limit,
        model=settings.embedding_model,
        revision=settings.embedding_revision,
    )
    # Current TiDB uses an exact scan for this pre-filtered form. Do not call it ANN.
    return fetch(
        f"""SELECT {COLUMNS}, VEC_COSINE_DISTANCE(c.embedding,:qvec) AS distance {FROM}
        WHERE {where} AND c.embedding_model=:model AND c.embedding_revision=:revision
          AND VEC_COSINE_DISTANCE(c.embedding,:qvec) IS NOT NULL
        ORDER BY distance LIMIT :limit""",
        params,
    )


def fetch(sql: str, params: dict) -> list[dict]:
    with get_engine().connect() as connection:
        return [dict(row) for row in connection.execute(text(sql), params).mappings()]


def product_search(
    *,
    category: str | None = None,
    max_price: Decimal | None = None,
    min_ram: int | None = None,
    in_stock: bool = False,
    limit: int = 20,
) -> list[dict]:
    if (
        not 1 <= limit <= 100
        or (max_price is not None and (not max_price.is_finite() or max_price < 0))
        or (min_ram is not None and min_ram < 0)
    ):
        raise ValueError("Invalid product filters")
    clauses = ["1=1"]
    params: dict = {"limit": limit}
    for name, operator, value in (
        ("category", "=", category),
        ("price_gbp", "<", max_price),
        ("ram_gb", ">=", min_ram),
    ):
        if value is not None:
            clauses.append(f"{name}{operator}:{name}")
            params[name] = value
    if in_stock:
        clauses.append("stock_quantity>0")
    return fetch(
        f"SELECT * FROM products WHERE {' AND '.join(clauses)} ORDER BY price_gbp,id LIMIT :limit",
        params,
    )


def retrieve(
    method: str, query: str, principal: Principal, *, filters: Filters | None = None, top_k: int = 5
) -> list[dict]:
    if not 1 <= top_k <= 20:
        raise ValueError("top_k must be between 1 and 20")
    start = perf_counter()
    if method == "hybrid":
        from contextflow_rag.retrieval.rrf import hybrid_search

        hits = hybrid_search(query, principal, filters=filters, top_k=top_k)
    else:
        functions = {
            "keyword": keyword_search,
            "full-text": full_text_search,
            "vector": vector_search,
        }
        if method not in functions:
            raise ValueError("Unknown retrieval method")
        hits = functions[method](query, principal, filters=filters, limit=top_k)
    record_retrieval(
        principal.user_id, method, len(query), len(hits), (perf_counter() - start) * 1000
    )
    return hits

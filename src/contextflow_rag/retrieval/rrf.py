from contextflow_rag.core.config import get_settings
from contextflow_rag.core.types import Principal
from contextflow_rag.retrieval.queries import Filters, full_text_search, vector_search


def fuse(ranked_lists: list[list[dict]], *, k: int = 60, limit: int = 5) -> list[dict]:
    if k < 1 or limit < 1:
        raise ValueError("Positive RRF k and result limit required")
    scores: dict[str, float] = {}
    hits: dict[str, dict] = {}
    for ranked in ranked_lists:
        seen = set()
        for rank, hit in enumerate(ranked, 1):
            chunk_id = hit["chunk_id"]
            if chunk_id in seen:
                continue  # a duplicate in one list never receives an extra vote
            seen.add(chunk_id)
            scores[chunk_id] = scores.get(chunk_id, 0.0) + 1 / (k + rank)
            hits.setdefault(chunk_id, dict(hit))
    order = sorted(scores, key=lambda cid: (-scores[cid], cid))[:limit]
    return [{**hits[cid], "rrf_score": scores[cid]} for cid in order]


def hybrid_search(
    query: str,
    principal: Principal,
    *,
    filters: Filters | None = None,
    top_k: int = 5,
    candidates: int = 20,
) -> list[dict]:
    if not 1 <= top_k <= 20 or not top_k <= candidates <= 100:
        raise ValueError("Require 1 <= top_k <= candidates <= 100, top_k <= 20")
    lexical = full_text_search(query, principal, filters=filters, limit=candidates)
    semantic = vector_search(query, principal, filters=filters, limit=candidates)
    return fuse([lexical, semantic], k=get_settings().rrf_k, limit=top_k)

import json
from time import perf_counter

from contextflow_rag.context.assembler import assemble
from contextflow_rag.core.config import get_settings
from contextflow_rag.core.telemetry import record_generation
from contextflow_rag.core.types import Principal
from contextflow_rag.generation.bedrock_client import generate
from contextflow_rag.generation.citations import ABSTENTION, validate_output
from contextflow_rag.generation.prompts import SYSTEM_PROMPT
from contextflow_rag.retrieval.queries import (
    Filters,
    check_query,
    product_search,
    retrieve,
)


def answer_question(
    question: str,
    principal: Principal,
    *,
    top_k: int | None = None,
    filters: Filters | None = None,
    history: list[dict] | None = None,
    product_filters: dict | None = None,
) -> dict:
    settings = get_settings()
    top_k = settings.top_k if top_k is None else top_k
    question = check_query(question, top_k)
    # Earlier user questions help a follow-up retrieve context. Old answers are never evidence.
    recent = [item["question"][:500] for item in (history or [])[-2:]]
    retrieval_query = (" ".join(recent) + " " + question).strip()[-settings.max_query_chars :]
    hits = retrieve("hybrid", retrieval_query, principal, filters=filters, top_k=top_k)
    if product_filters is not None:
        products = product_search(**product_filters, limit=top_k)
        product_hits = [
            {
                "chunk_id": "PRODUCT:" + p["id"],
                "document_id": "PRODUCT:" + p["id"],
                "document_version": 0,
                "title": "Product catalogue: " + p["name"],
                "content": json.dumps(p, default=str, ensure_ascii=False),
            }
            for p in products
        ]
        hits = product_hits + hits
    base = {
        "retrieval_method": "hybrid",
        "retrieved_chunk_ids": [h["chunk_id"] for h in hits],
        "usage": {},
    }
    payload = {"question": question, "history": recent, "data": []}
    # Conservative UTF-8 byte estimate, not a universal 4-characters-per-token claim.
    fixed_size = len((SYSTEM_PROMPT + json.dumps(payload, ensure_ascii=False)).encode("utf-8"))
    remaining = settings.model_context_tokens - settings.max_output_tokens - fixed_size - 1024
    assembled = assemble(hits, max_bytes=max(0, min(settings.context_byte_budget, remaining)))
    base["context_chunk_ids"] = list(assembled["sources"])
    if not assembled["sources"]:
        return {**base, "answer": ABSTENTION, "citations": [], "status": "no_evidence"}
    payload["data"] = json.loads(assembled["context"])
    started = perf_counter()
    result = generate(json.dumps(payload, ensure_ascii=False), SYSTEM_PROMPT)
    if result["stop_reason"] != "end_turn":
        checked: dict = {"answer": ABSTENTION, "citations": [], "status": "incomplete_output"}
    else:
        checked = validate_output(result["answer"], assembled["sources"])
    elapsed = (perf_counter() - started) * 1000
    record_generation(
        principal.user_id,
        checked["status"],
        settings.bedrock_text_model_id,
        result["usage"],
        elapsed,
    )
    return {**base, **checked, "usage": result["usage"], "generation_ms": elapsed}

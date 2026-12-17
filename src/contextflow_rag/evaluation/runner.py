import json
import uuid
from time import perf_counter

from sqlalchemy import text

from contextflow_rag.core.access import principal_for, require_kb, require_manager
from contextflow_rag.core.config import ROOT, get_settings
from contextflow_rag.database.connection import get_engine
from contextflow_rag.evaluation.metrics import mean_available, retrieval_metrics
from contextflow_rag.generation.prompts import PROMPT_VERSION
from contextflow_rag.ingestion.chunker import CHUNKING_REVISION
from contextflow_rag.rag.orchestrator import answer_question
from contextflow_rag.retrieval.queries import Filters, product_search, retrieve


def run_evaluation(principal, *, generate_answers=False, top_k=5):
    require_manager(principal)
    if not 1 <= top_k <= 20:
        raise ValueError("top_k outside bounds")
    with get_engine().connect() as connection:
        require_kb(connection, principal, "techmart-public")
    cases = [
        json.loads(line)
        for line in (ROOT / "data/evaluation/cases.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if not cases or len(cases) > 10:
        raise ValueError("The local synchronous evaluator supports 1 to 10 fixed cases")
    rows = []
    for case in cases:
        caller = principal_for(case["user_id"])
        if "product_filters" in case:
            from decimal import Decimal

            filters = dict(case["product_filters"])
            if filters.get("max_price") is not None:
                filters["max_price"] = Decimal(filters["max_price"])
            products = product_search(**filters)
            rows.append(
                {
                    "id": case["id"],
                    "product_exact_match": [p["id"] for p in products]
                    == case["expected_product_ids"],
                }
            )
            continue
        start = perf_counter()
        result = None
        if generate_answers:
            result = answer_question(
                case["question"],
                caller,
                top_k=top_k,
                filters=Filters(knowledge_base_id="techmart-public"),
            )
            retrieved = result["retrieved_chunk_ids"]
        else:
            retrieved = [
                h["chunk_id"]
                for h in retrieve(
                    "hybrid",
                    case["question"],
                    caller,
                    top_k=top_k,
                    filters=Filters(knowledge_base_id="techmart-public"),
                )
            ]
        row = {
            "id": case["id"],
            **retrieval_metrics(retrieved, set(case["relevant_chunk_ids"]), top_k),
            "latency_ms": (perf_counter() - start) * 1000,
            "answer": result["answer"] if result else None,
            "abstain_ok": (
                (result["status"] != "success") == case["should_abstain"]
                if result["status"] in {"success", "abstained", "no_evidence"}
                else False
            )
            if result
            else None,
            "citation_membership": None,
            "expected_fact_substring_rate": None,
            "groundedness_human": None,
            "answer_correct_human": None,
            "citation_support_human": None,
        }
        if result and result["status"] == "success":
            cited = {c["chunk_id"] for c in result["citations"]}
            row["citation_membership"] = float(
                bool(cited) and cited <= set(result["context_chunk_ids"])
            )
            facts = case["expected_facts"]
            row["expected_fact_substring_rate"] = (
                sum(f.lower() in result["answer"].lower() for f in facts) / len(facts)
                if facts
                else None
            )
        rows.append(row)
    settings = get_settings()
    configuration = {
        name: getattr(settings, name)
        for name in (
            "embedding_model",
            "embedding_revision",
            "embedding_dim",
            "rrf_k",
            "bedrock_text_model_id",
            "context_byte_budget",
            "max_output_tokens",
            "model_context_tokens",
        )
    }
    configuration.update(
        top_k=top_k,
        prompt_version=PROMPT_VERSION,
        chunking_revision=CHUNKING_REVISION,
        generate_answers=generate_answers,
    )
    summary = {
        metric: mean_available(rows, metric)
        for metric in (
            "precision_at_k",
            "recall_at_k",
            "hit_rate_at_k",
            "rr",
            "abstain_ok",
            "citation_membership",
            "groundedness_human",
            "citation_support_human",
            "answer_correct_human",
        )
    }
    summary["mrr"] = summary.pop("rr")
    run_id = str(uuid.uuid4())
    with get_engine().begin() as connection:
        connection.execute(
            text("""
            INSERT INTO evaluation_runs (id,user_id,configuration,summary)
            VALUES (:id,:user,:config,:summary)
        """),
            {
                "id": run_id,
                "user": principal.user_id,
                "config": json.dumps(configuration),
                "summary": json.dumps(summary),
            },
        )
        for row in rows:
            connection.execute(
                text("""
                INSERT INTO evaluation_results (run_id,case_id,result) VALUES (:run,:case,:result)
            """),
                {"run": run_id, "case": row["id"], "result": json.dumps(row)},
            )
    return {"id": run_id, "configuration": configuration, "summary": summary, "cases": rows}

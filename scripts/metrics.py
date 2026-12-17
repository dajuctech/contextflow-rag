import argparse
import math
from decimal import Decimal

from sqlalchemy import text

from contextflow_rag.core.config import get_settings
from contextflow_rag.database.connection import get_engine

parser = argparse.ArgumentParser()
parser.add_argument("--input-usd-per-million", type=Decimal, required=True)
parser.add_argument("--output-usd-per-million", type=Decimal, required=True)
args = parser.parse_args()
for rate in (args.input_usd_per_million, args.output_usd_per_million):
    if not rate.is_finite() or rate < 0:
        raise ValueError("Non-negative finite pricing required")
with get_engine().connect() as connection:
    times = sorted(
        connection.execute(
            text("SELECT latency_ms FROM retrieval_logs ORDER BY created_at DESC LIMIT 1000")
        ).scalars()
    )
    tokens = (
        connection.execute(
            text("""
        SELECT SUM(input_tokens) AS input_count,SUM(output_tokens) AS output_count
        FROM generation_logs WHERE model_id=:model
    """),
            {"model": get_settings().bedrock_text_model_id},
        )
        .mappings()
        .one()
    )
estimate = (
    (tokens["input_count"] or 0) * args.input_usd_per_million
    + (tokens["output_count"] or 0) * args.output_usd_per_million
) / Decimal(1_000_000)
print(
    {
        "retrieval_samples": len(times),
        "p95_ms": times[math.ceil(0.95 * len(times)) - 1] if times else None,
        "estimated_text_model_usd": str(estimate),
        "excludes": "retries not returned in usage, embedding/storage/network charges",
    }
)

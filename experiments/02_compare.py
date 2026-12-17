"""Compare methods on the same scope; latency is not a quality score."""

import json
from time import perf_counter

from contextflow_rag.core.access import principal_for
from contextflow_rag.retrieval.queries import Filters, retrieve

principal = principal_for("customer-demo")
for question in ("return policy", "how much time to send back an item?", "STAFF-ORCHID"):
    for method in ("keyword", "full-text", "vector", "hybrid"):
        start = perf_counter()
        hits = retrieve(
            method, question, principal, filters=Filters(knowledge_base_id="techmart-public")
        )
        print(
            json.dumps(
                {
                    "question": question,
                    "method": method,
                    "ids": [h["chunk_id"] for h in hits],
                    "ms": round((perf_counter() - start) * 1000, 1),
                }
            )
        )

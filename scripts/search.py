import argparse
import json
from decimal import Decimal

from contextflow_rag.core.access import principal_for
from contextflow_rag.retrieval.queries import Filters, product_search, retrieve

parser = argparse.ArgumentParser()
parser.add_argument("method", choices=["keyword", "full-text", "vector", "hybrid", "relational"])
parser.add_argument("query")
parser.add_argument("--user-id", default="customer-demo")
parser.add_argument("--knowledge-base-id", default="techmart-public")
args = parser.parse_args()
if args.method == "relational":
    hits = product_search(category=args.query, max_price=Decimal("1000"), min_ram=16)
else:
    hits = retrieve(
        args.method,
        args.query,
        principal_for(args.user_id),
        filters=Filters(knowledge_base_id=args.knowledge_base_id),
    )
print(json.dumps(hits, indent=2, ensure_ascii=False, default=str))

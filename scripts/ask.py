import argparse
import json

from contextflow_rag.core.access import principal_for
from contextflow_rag.rag.orchestrator import answer_question
from contextflow_rag.retrieval.queries import Filters

parser = argparse.ArgumentParser()
parser.add_argument("question")
parser.add_argument("--user-id", default="customer-demo")
parser.add_argument("--knowledge-base-id", default="techmart-public")
args = parser.parse_args()
print(
    json.dumps(
        answer_question(
            args.question,
            principal_for(args.user_id),
            filters=Filters(knowledge_base_id=args.knowledge_base_id),
        ),
        indent=2,
        ensure_ascii=False,
    )
)

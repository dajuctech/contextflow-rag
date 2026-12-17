import argparse
import json

from contextflow_rag.core.access import principal_for
from contextflow_rag.evaluation.runner import run_evaluation

parser = argparse.ArgumentParser()
parser.add_argument("--generate-answers", action="store_true", help="Makes paid Bedrock calls")
parser.add_argument("--top-k", type=int, default=5)
args = parser.parse_args()
print(
    json.dumps(
        run_evaluation(
            principal_for("admin-demo"), generate_answers=args.generate_answers, top_k=args.top_k
        ),
        indent=2,
        ensure_ascii=False,
    )
)

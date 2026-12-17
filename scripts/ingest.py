import argparse
import json
from pathlib import Path

from contextflow_rag.core.access import principal_for
from contextflow_rag.ingestion.pipeline import stage_document

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--parse-only", action="store_true")
    parser.add_argument(
        "--force", action="store_true", help="Re-embed unchanged files as new versions"
    )
    parser.add_argument("--user-id", default="admin-demo")
    args = parser.parse_args()
    principal = principal_for(args.user_id)
    manifest = json.loads((ROOT / "data/samples/documents.json").read_text(encoding="utf-8"))
    for item in manifest:
        path = ROOT / "data/knowledge" / item["filename"]
        result = stage_document(
            path.read_bytes(),
            path.name,
            principal,
            document_id=item["id"],
            title=item["title"],
            knowledge_base_id=item["knowledge_base_id"],
            force=args.force,
        )
        if result["job_id"] and not args.parse_only:
            from contextflow_rag.embeddings.persist import finish_job

            result = finish_job(result["job_id"], principal)
        print(result)


if __name__ == "__main__":
    main()

# ContextFlow RAG

A local TechMart learning application: TiDB stores products, documents and vectors;
Bedrock writes answers from the retrieved evidence. Follow step-by-step-process.md
in order. This README is a restart checklist after the first successful build.

1. Python 3.12 and uv: `uv sync --locked`.
2. Fill ignored `.env` from `.env.example`, including the model commit SHA.
3. AWS SSO login for the named profile; check account and region.
4. `uv run python scripts/check_database.py`.
5. `uv run alembic upgrade head` (inspect existing migration state first).
6. `uv run python scripts/make_samples.py` then `uv run python scripts/seed.py`.
7. `uv run python scripts/ingest.py` for new/changed fixture files.
8. Inspect known full-text matches; index creation alone does not establish readiness.
9. On first setup, `uv run python scripts/create_demo_tokens.py`.
10. Terminal A: `uv run uvicorn contextflow_rag.main:app --host 127.0.0.1 --port 8000`.
11. Terminal B: `uv run streamlit run frontend/app.py --server.port 8501`.
12. Paste your own role's token from ignored `.local-tokens.json` into the UI.

Use `uv run pytest tests/unit -q`, `uv run ruff check .`,
`uv run ruff format --check .`, and `uv run mypy src` for offline checks.
Run `uv run python scripts/evaluate.py` for retrieval evaluation;
`--generate-answers` additionally makes paid Bedrock calls.

Local token authentication and role-wide grants are for this single-machine lab.
Hosted multi-user authentication, per-person collection assignments, distributed
workers, operational recovery and advanced experiments have separate acceptance
work in the guide. A copied guide is not evidence that cloud checkpoints passed.

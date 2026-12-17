# 0002 — Local MiniLM embeddings (384-dim) pinned to a real model revision

## Status
Accepted. Amazon Titan v2 (1024-dim) is recorded as a separate, optional
experiment, not a replacement.

## Context
Embeddings must be reproducible across a teaching cohort, cheap, and runnable
without a paid API during most of the build. They must also never be silently
swapped: a vector written by one model is meaningless to another, and mixing
dimensions corrupts a column.

## Decision
Use `sentence-transformers/all-MiniLM-L6-v2` locally, producing 384-dimension
vectors, and pin the exact model revision in settings. `embedding_revision` is
validated against `^[a-f0-9]{40}$` — a real Hugging Face commit SHA, not an
invented label such as `local-minilm-v1`. The vector column is fixed at
`VECTOR(384)` and `embedding_dim` is a `Literal[384]`. Every stored embedding
records the model and revision that produced it.

## Consequences
- First run downloads weights (network required once); later runs are local and
  offline-capable.
- A revision change is a deliberate re-embedding event
  (`uv run python scripts/ingest.py --force`), not a config tweak; all active
  vectors must then carry the new revision.
- Titan v2 at 1024 dimensions is a separate column with its own model/revision
  metadata and its own index — never a relabelling of the 384 column.
- The regex rejects placeholder revisions at start-up. This is why the offline
  tests inject a 40-character dummy revision and the live `.env` needs the real
  SHA before any live run.

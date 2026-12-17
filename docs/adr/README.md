# Architecture decision records

Each record states a decision already embodied in the ContextFlow RAG code, the
context that forced it, and what it costs. They are lightweight (MADR-style):
Status, Context, Decision, Consequences. When a decision changes, add a new
record that supersedes the old one rather than editing the old decision in place.

| ADR | Decision | Status |
| --- | --- | --- |
| [0001](0001-unified-storage-on-tidb.md) | Keep relational columns, a vector and full-text on one TiDB row | Accepted |
| [0002](0002-local-pinned-minilm-embeddings.md) | Local MiniLM embeddings (384-dim) pinned to a real model revision | Accepted |
| [0003](0003-hybrid-retrieval-rrf.md) | Fuse independent retrieval methods with Reciprocal Rank Fusion | Accepted |
| [0004](0004-versioned-atomic-activation.md) | Version documents and activate a version atomically | Accepted |
| [0005](0005-grounded-generation-citations.md) | Ground generation, validate citations, abstain without support | Accepted |
| [0006](0006-local-token-file-auth.md) | Local token-file identities, no hardcoded tokens | Accepted |
| [0007](0007-least-privilege-access.md) | Per-knowledge-base permissions and a restricted agent identity | Accepted |
| [0008](0008-explicit-bounded-recovery.md) | Explicit, bounded job recovery instead of hidden retries | Accepted |

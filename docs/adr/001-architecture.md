# ADR 001 — One TiDB database, local-first embeddings

## Status
Accepted.

## Context
A traditional retrieval stack splits structured data (MySQL), embeddings (a vector database)
and full-text search (a search engine), kept in step by ETL jobs. That creates staleness and
several failure modes. The project also needs to be learnable offline, without a cloud AI bill.

## Decisions
1. **One TiDB Cloud database** holds relational columns, a `VECTOR` embedding column, and a
   full-text index on the same row. One write updates everything; no copy to fall out of sync.
   - *Consequence:* needs a TiDB tier/region that supports vector + full-text (Frankfurt or Singapore).
2. **Local 384-dimension embeddings** (`all-MiniLM-L6-v2`) are the built path; Amazon Titan v2
   (1024-dim) is the documented switch, in its **own** column and index — dimensions are never mixed.
   - *Consequence:* `sentence-transformers` (torch) is an optional `local` extra to keep the base install slim.
3. **Permission is enforced in the retrieval query**, from the caller's role — never in the prompt.
   - *Consequence:* every candidate query carries the knowledge-base filter; the model cannot widen it.
4. **A `src/` package** installed by uv, so imports resolve from anywhere.
   - *Consequence:* run scripts with `uv run`; never rely on the current directory.

## Alternatives considered
Three separate stores with ETL (rejected: staleness, more ops); cloud embeddings from the start
(rejected: cost and a slower learning loop).

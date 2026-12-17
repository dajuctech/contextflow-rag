# 0001 — Keep relational columns, a vector and full-text on one TiDB row

## Status
Accepted.

## Context
Retrieval for TechMart needs three kinds of lookup over the same records:
structured filters (price, category, stock), semantic similarity, and
keyword/full-text matching. The common pattern is three separate systems — a
relational database, a vector store and a search engine — kept in step by a
pipeline. That pipeline is where staleness, partial failure and permission drift
live: a document can be searchable but not yet filterable, or deleted
relationally but still returned by the vector store.

## Decision
Keep every chunk on a single TiDB row that carries its relational columns, a
`VECTOR(384)` column and a full-text index together. Retrieval reads relational
filters, `VEC_COSINE_DISTANCE` and `FTS_MATCH_WORD` against the same rows, so all
three views share one version, one permission set and one transaction.

TiDB Cloud Starter is MySQL-compatible, so the schema, migrations and driver are
ordinary MySQL. Full-text with `WITH PARSER MULTILINGUAL` is only available in
specific regions, so the cluster must be created in Frankfurt (`eu-central-1`)
or Singapore (`ap-southeast-1`).

## Consequences
- No cross-store ETL, so no ETL lag and no three-way consistency problem: a row
  is either visible to all three lookups or none of them.
- Permissions and versioning are enforced once, in SQL, not re-implemented per
  store.
- The region constraint is load-bearing: a cluster created elsewhere silently
  loses full-text search.
- This record does not claim a three-database benchmark. A genuine comparison
  would need the same authorised content and workload in all stacks;
  single-method TiDB timings are not that proof.

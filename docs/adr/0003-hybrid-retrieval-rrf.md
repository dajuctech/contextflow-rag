# 0003 — Fuse independent retrieval methods with Reciprocal Rank Fusion

## Status
Accepted.

## Context
Vector similarity and full-text matching return scores on incomparable scales: a
cosine distance and a full-text relevance score cannot be added. Calibrating them
into one comparable score is fragile and corpus-specific. The system also offers
relational product search and a keyword path that must combine cleanly.

## Decision
Run each retrieval method independently, then fuse the ranked lists with
Reciprocal Rank Fusion. Each result contributes `1 / (k + rank)` summed across
the lists it appears in, with `k = 60` (`rrf_k`). Fusion uses rank position only,
never the raw scores, so methods with unrelated score scales combine without
calibration.

## Consequences
- Adding or removing a retrieval method changes only which lists feed the
  fusion, not a scoring formula.
- `k = 60` damps the influence of any single list's top rank; it is a tunable
  constant, not a magic value, and a change should be re-measured on the
  labelled evaluation set.
- Because fusion is rank-based, a method that returns nothing contributes
  nothing, rather than skewing a combined score.

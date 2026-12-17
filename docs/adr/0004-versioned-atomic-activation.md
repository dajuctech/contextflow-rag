# 0004 — Version documents and activate a version atomically

## Status
Accepted.

## Context
Re-ingesting or re-embedding a document must never leave it half-updated and
searchable. If embedding fails midway, the previous good answer must keep
serving.

## Decision
Ingestion stages a new document version and its chunks, embeds them, and only
then atomically marks that version active (`status='ready'`). Retrieval always
joins chunks to the document's active version, so an in-progress version is
invisible. A failed embedding job leaves the previous active version untouched;
the job is marked failed rather than retried invisibly.

## Consequences
- Readers never see a partially embedded version; activation is all-or-nothing.
- Recovery is explicit and bounded — see
  [0008](0008-explicit-bounded-recovery.md): stop the worker, mark the one job
  failed, re-upload.
- Forced re-embedding creates new versions even for unchanged bytes, which is the
  intended audit trail, not waste.

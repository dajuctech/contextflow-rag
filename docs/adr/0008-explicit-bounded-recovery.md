# 0008 — Explicit, bounded job recovery instead of hidden retries

## Status
Accepted.

## Context
An ingestion worker can die mid-job. A hidden automatic retry can race a worker
that is actually still running and corrupt the active version.

## Decision
Recovery is a deliberate operator action
(`scripts/recover_job.py --worker-stopped`): confirm the worker is stopped,
inspect the job, verify no other process is completing it, mark only that job
failed (`fail_job`), and re-upload the source to create a fresh bounded attempt.
The step is audited.

## Consequences
- No infinite hidden retry loop; each recovery is one reasoned, logged action.
- The required `--worker-stopped` flag forces the operator to assert the
  precondition before anything changes.
- Re-upload (not in-place resurrection) reuses the normal versioned, atomic
  ingestion path — see [0004](0004-versioned-atomic-activation.md).

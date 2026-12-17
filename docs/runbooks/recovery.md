# Runbook — backup, restore and recovery

> **This is a template.** Every field below needs an *observed* answer from your
> own environment. Do not fill it in from examples — a restore you have not
> rehearsed is not a restore, and a backup you have not restored is not a backup.
> Record real results, including failures and durations. Remove this note once
> the fields are complete.

## Environment under record
- TiDB Cloud tier and region: _record_
- Cluster / database name: _record_
- Date of this rehearsal: _record_
- Operator: _record_

## Capability and targets

| Item | What to record | Your observed answer |
| --- | --- | --- |
| Backup capability | Actual TiDB tier feature, schedule, retention and responsible owner | _record_ |
| RPO / RTO | Maximum acceptable data loss / recovery time, explicitly chosen | _record_ |
| Raw files | Local volume or managed storage location, encryption/access/backup policy | _record_ |
| Restore destination | A fresh isolated database; never the live database for a rehearsal | _record_ |
| Validation | Table counts, active versions, model revisions, sample hashes, grant checks and a known retrieval result | _record_ |
| Outcome | Restore duration, missing data, corrective actions and rehearsal date | _record_ |
| Deletion | Online search/raw cleanup result; backups, old clones and prior client displays may retain data until expiry | _record_ |
| Credential expiry | Login/refresh process; affected services; how to verify recovery | _record_ |

## Restore rehearsal procedure
1. Create a **fresh, isolated** TiDB database as the restore destination. Never
   rehearse into the live database.
2. Restore the most recent backup into it.
3. Run the validation checks and record the real numbers:
   - Row counts per table (`documents`, `document_chunks`,
     `document_permissions`, `users`, …).
   - Active document versions match expectation; every active chunk carries the
     expected model revision.
   - A known retrieval probe returns the expected result — for example the
     readiness probe: a `refund` full-text match on `DOC001` at its active
     version with `status='ready'` (see `GET /api/v1/ready`).
   - Grant checks: a customer principal cannot read an internal knowledge base.
4. Record restore **duration**, any **missing rows** (a restore with missing rows
   has *failed* its acceptance check), and corrective actions.

## What a backup here is not
- `scripts/seed.py` recreates fictional fixtures; it is **not** a backup of
  uploaded documents, conversations or operational data.
- A completed `CREATE TABLE` is **not** an index-readiness check.
- A document deleted from the app can still exist in a backup, a clone, or an
  already-displayed browser answer. Record those retention limits under
  *Deletion* above.

## Operator checklist before retrying a partial upload
- Confirm the ingestion worker that owned the job is stopped.
- Inspect the job (`GET /api/v1/ingestion/jobs/{job_id}`) and confirm no other
  process is completing it.
- Mark only that job failed and re-upload the source:
  `uv run python scripts/recover_job.py YOUR_JOB_ID --worker-stopped`.
- Verify the document's previous active version still serves while you retry.

Reference: [TiDB Cloud documentation](https://docs.pingcap.com/tidbcloud/) for
the backup and restore capabilities available to your tier.

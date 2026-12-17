"""Explicit recovery for an abandoned job, after stopping the worker that owns it."""

import argparse

from sqlalchemy import text

from contextflow_rag.core.access import principal_for, require_document, require_manager
from contextflow_rag.core.telemetry import audit
from contextflow_rag.database.connection import get_engine
from contextflow_rag.ingestion.pipeline import fail_job

parser = argparse.ArgumentParser()
parser.add_argument("job_id")
parser.add_argument("--worker-stopped", action="store_true", required=True)
args = parser.parse_args()
principal = principal_for("admin-demo")
require_manager(principal)
with get_engine().begin() as connection:
    document_id = connection.execute(
        text("SELECT document_id FROM ingestion_jobs WHERE id=:id"), {"id": args.job_id}
    ).scalar_one()
    require_document(connection, principal, document_id, write=True)
    audit(connection, principal.user_id, "abandoned_job_recovered", args.job_id)
fail_job(args.job_id, "operator_cancelled")
print("Job marked failed. Re-upload the source to create a new bounded attempt.")

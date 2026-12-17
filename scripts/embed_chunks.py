from sqlalchemy import text

from contextflow_rag.core.access import principal_for
from contextflow_rag.database.connection import get_engine
from contextflow_rag.embeddings.persist import finish_job

with get_engine().connect() as connection:
    jobs = (
        connection.execute(
            text("SELECT id FROM ingestion_jobs WHERE status='embedding' ORDER BY started_at")
        )
        .scalars()
        .all()
    )
for job_id in jobs:
    print(finish_job(job_id, principal_for("admin-demo")))
print("completed jobs:", len(jobs))

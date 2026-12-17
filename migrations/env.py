from alembic import context

from contextflow_rag.database.connection import get_engine

if context.is_offline_mode():
    raise RuntimeError("Use online migrations; omit --sql")
with get_engine().connect() as connection:
    context.configure(connection=connection, target_metadata=None)
    with context.begin_transaction():
        context.run_migrations()

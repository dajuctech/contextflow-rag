from sqlalchemy import text

from contextflow_rag.database.connection import get_engine

with get_engine().connect() as connection:
    print("version:", connection.execute(text("SELECT VERSION()")).scalar_one())
    print("database:", connection.execute(text("SELECT DATABASE()")).scalar_one())
    row = connection.execute(text("SHOW SESSION STATUS LIKE 'Ssl_cipher'")).first()
    if row is None or not row[1]:
        raise RuntimeError("A TLS session is required")
    print("TLS cipher:", row[1])

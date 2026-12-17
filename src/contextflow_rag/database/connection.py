from functools import lru_cache

import certifi
from sqlalchemy import URL, Engine, create_engine

from contextflow_rag.core.config import get_settings


@lru_cache
def get_engine() -> Engine:
    settings = get_settings()
    url = URL.create(
        "mysql+mysqlconnector",
        username=settings.tidb_user,
        password=settings.tidb_password.get_secret_value(),
        host=settings.tidb_host,
        port=settings.tidb_port,
        database=settings.tidb_database,
    )
    return create_engine(
        url,
        pool_pre_ping=True,
        pool_recycle=300,
        pool_size=5,
        max_overflow=5,
        pool_timeout=10,
        connect_args={
            "ssl_ca": certifi.where(),
            "ssl_verify_cert": True,
            "ssl_verify_identity": True,
            "connection_timeout": 10,
            "read_timeout": 30,
            "write_timeout": 30,
        },
    )

"""Local single-machine lab only. Rotating invalidates every old demo token."""

import argparse
import hashlib
import json
import os
import secrets
from pathlib import Path

from sqlalchemy import text

from contextflow_rag.core.config import get_settings
from contextflow_rag.core.types import ROLES
from contextflow_rag.database.connection import get_engine


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rotate", action="store_true")
    args = parser.parse_args()
    if get_settings().app_env != "local":
        raise RuntimeError("Demo credentials are permitted only in APP_ENV=local")
    destination = Path(".local-tokens.json")
    if destination.exists() and not args.rotate:
        raise RuntimeError("Token file exists. Use it, or explicitly pass --rotate")
    tokens = {role + "-demo": secrets.token_urlsafe(32) for role in ROLES}
    with get_engine().begin() as connection:
        for user_id, token in tokens.items():
            connection.execute(
                text("UPDATE users SET token_hash=:hash WHERE id=:id"),
                {
                    "id": user_id,
                    "hash": hashlib.sha256(token.encode()).hexdigest(),
                },
            )
    fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as handle:
        json.dump(tokens, handle, indent=2)
    os.chmod(destination, 0o600)
    print("Tokens saved in ignored .local-tokens.json; do not commit or screenshot them")


if __name__ == "__main__":
    main()

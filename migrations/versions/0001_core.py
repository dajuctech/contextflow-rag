from pathlib import Path

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Controlled DDL: no semicolons in comments or string literals.
    root = Path(__file__).resolve().parents[2]
    for statement in (root / "sql/01_schema.sql").read_text(encoding="utf-8").split(";"):
        if statement.strip():
            op.execute(statement.strip())


def downgrade():
    raise RuntimeError("Destructive downgrade disabled; restore into a fresh database")

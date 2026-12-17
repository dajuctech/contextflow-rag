from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("ALTER TABLE document_chunks SET TIFLASH REPLICA 1")
    op.execute("""ALTER TABLE document_chunks
        ADD VECTOR INDEX idx_chunks_vec ((VEC_COSINE_DISTANCE(embedding)))""")
    op.execute("""ALTER TABLE document_chunks
        ADD FULLTEXT INDEX idx_chunks_fts (content) WITH PARSER MULTILINGUAL""")


def downgrade():
    raise RuntimeError("Use a reviewed forward migration or restore procedure")

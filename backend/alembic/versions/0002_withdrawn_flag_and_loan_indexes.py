"""Признак «снята с выдачи» у книги и два индекса для выдач.

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-19
"""
from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0002"
down_revision: str | Sequence[str] | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Книги, которые уже есть в базе, остаются доступными для выдачи.
    op.add_column("books", sa.Column("is_withdrawn", sa.Boolean(), server_default=sa.text("false"), nullable=False))
    op.create_index("idx_loans_user_issued", "loans", ["user_id", sa.literal_column("issued_at DESC")])
    op.create_index("idx_loans_book_issued", "loans", ["book_id", "issued_at"])


def downgrade() -> None:
    op.drop_index("idx_loans_book_issued", table_name="loans")
    op.drop_index("idx_loans_user_issued", table_name="loans")
    op.drop_column("books", "is_withdrawn")

"""Начальная схема (db/schema.sql из лабораторной 8A).

Revision ID: 0001
Revises:
Create Date: 2026-12-19
"""
from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = '0001'
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table('authors',
    sa.Column('id', sa.Integer(), sa.Identity(always=True), nullable=False),
    sa.Column('name', sa.String(length=100), nullable=False),
    sa.CheckConstraint('char_length(btrim(name)) >= 2', name='ck_authors_name_len'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('name', name='uq_authors_name')
    )
    op.create_table('genres',
    sa.Column('id', sa.Integer(), sa.Identity(always=True), nullable=False),
    sa.Column('name', sa.String(length=60), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('name', name='uq_genres_name')
    )
    op.create_table('users',
    sa.Column('id', sa.Integer(), sa.Identity(always=True), nullable=False),
    sa.Column('email', sa.String(length=120), nullable=False),
    sa.Column('password_hash', sa.String(length=255), nullable=False),
    sa.Column('role', sa.String(length=20), server_default='reader', nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint("email ~ '^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$'", name='ck_users_email_format'),
    sa.CheckConstraint("role IN ('reader', 'librarian', 'admin')", name='ck_users_role'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('email', name='uq_users_email')
    )
    op.create_table('books',
    sa.Column('id', sa.Integer(), sa.Identity(always=True), nullable=False),
    sa.Column('title', sa.String(length=200), nullable=False),
    sa.Column('author_id', sa.Integer(), nullable=False),
    sa.Column('year', sa.SmallInteger(), nullable=False),
    sa.Column('isbn', sa.String(length=17), nullable=False),
    sa.Column('copies_total', sa.Integer(), server_default='1', nullable=False),
    sa.CheckConstraint("isbn ~ '^([0-9]{9}[0-9X]|[0-9]{13})$'", name='ck_books_isbn_format'),
    sa.CheckConstraint('char_length(btrim(title)) >= 1', name='ck_books_title_len'),
    sa.CheckConstraint('copies_total >= 1', name='ck_books_copies'),
    sa.CheckConstraint('year BETWEEN 1450 AND 2100', name='ck_books_year'),
    sa.ForeignKeyConstraint(['author_id'], ['authors.id'], name='fk_books_author', ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('isbn', name='uq_books_isbn')
    )
    op.create_table('profiles',
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('full_name', sa.String(length=100), nullable=False),
    sa.Column('phone', sa.String(length=20), nullable=True),
    sa.Column('birth_date', sa.Date(), nullable=True),
    sa.CheckConstraint('birth_date IS NULL OR birth_date <= CURRENT_DATE', name='ck_profiles_birth'),
    sa.CheckConstraint('char_length(btrim(full_name)) >= 2', name='ck_profiles_name_len'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name='fk_profiles_user', ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('user_id'),
    sa.UniqueConstraint('phone', name='uq_profiles_phone')
    )
    op.create_table('book_genres',
    sa.Column('book_id', sa.Integer(), nullable=False),
    sa.Column('genre_id', sa.Integer(), nullable=False),
    sa.ForeignKeyConstraint(['book_id'], ['books.id'], name='fk_bg_book', ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['genre_id'], ['genres.id'], name='fk_bg_genre', ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('book_id', 'genre_id')
    )
    op.create_table('loans',
    sa.Column('id', sa.Integer(), sa.Identity(always=True), nullable=False),
    sa.Column('book_id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('issued_at', sa.Date(), server_default=sa.text('CURRENT_DATE'), nullable=False),
    sa.Column('due_at', sa.Date(), nullable=False),
    sa.Column('returned_at', sa.Date(), nullable=True),
    sa.Column('note', sa.String(length=300), nullable=True),
    sa.CheckConstraint('due_at > issued_at', name='ck_loans_due'),
    sa.CheckConstraint('returned_at IS NULL OR returned_at >= issued_at', name='ck_loans_returned'),
    sa.ForeignKeyConstraint(['book_id'], ['books.id'], name='fk_loans_book', ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name='fk_loans_user', ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index('uq_loans_active', 'loans', ['book_id', 'user_id'], unique=True, postgresql_where=sa.text('returned_at IS NULL'))


def downgrade() -> None:
    op.drop_index('uq_loans_active', table_name='loans', postgresql_where=sa.text('returned_at IS NULL'))
    op.drop_table('loans')
    op.drop_table('book_genres')
    op.drop_table('profiles')
    op.drop_table('books')
    op.drop_table('users')
    op.drop_table('genres')
    op.drop_table('authors')

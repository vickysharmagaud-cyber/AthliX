"""add phone auth support

Revision ID: a1c9f0d4b7e2
Revises: b06f67684c92
Create Date: 2026-09-30 00:00:00.000000

Adds users.phone (nullable, unique) and makes users.email nullable, so an
account can be registered/logged into with either an email or a mobile
number (see app/schemas/auth.py — RegisterRequest/LoginRequest).
"""
from alembic import op
import sqlalchemy as sa

revision = 'a1c9f0d4b7e2'
down_revision = 'b06f67684c92'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('users', sa.Column('phone', sa.String(length=20), nullable=True))
    op.create_index(op.f('ix_users_phone'), 'users', ['phone'], unique=True)
    op.alter_column('users', 'email', existing_type=sa.String(length=255), nullable=True)


def downgrade() -> None:
    op.alter_column('users', 'email', existing_type=sa.String(length=255), nullable=False)
    op.drop_index(op.f('ix_users_phone'), table_name='users')
    op.drop_column('users', 'phone')

"""add analysis_feedback (AI coaching feedback)

Revision ID: c3e5a7b9d1f4
Revises: a1c9f0d4b7e2
Create Date: 2026-10-09 00:00:00.000000

Backward compatible and non-destructive: creates ONE new table. No existing table or column is
altered, so existing analyses, scores and reports are untouched. Rollback drops only this table.
"""
from alembic import op
import sqlalchemy as sa

revision = 'c3e5a7b9d1f4'
down_revision = 'a1c9f0d4b7e2'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'analysis_feedback',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('analysis_id', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('source', sa.String(length=30), nullable=True),
        sa.Column('feedback_json', sa.Text(), nullable=True),
        sa.Column('llm_model', sa.String(length=100), nullable=True),
        sa.Column('prompt_version', sa.String(length=20), nullable=True),
        sa.Column('input_hash', sa.String(length=64), nullable=True),
        sa.Column('error_code', sa.String(length=50), nullable=True),
        sa.Column('error_message', sa.String(length=300), nullable=True),
        sa.Column('attempts', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('generated_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['analysis_id'], ['analyses.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('analysis_id', name='uq_analysis_feedback_analysis'),
    )


def downgrade() -> None:
    op.drop_table('analysis_feedback')

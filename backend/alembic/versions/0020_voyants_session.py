"""Voyants touchés sur l'accueil, gardés avec la session de diagnostic (rejoués aux questions et à l'affinage).

Revision ID: 0020
Revises: 0019
"""
from alembic import op
import sqlalchemy as sa

revision = "0020"
down_revision = "0019"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("diagnosis_sessions", sa.Column("warning_lights", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("diagnosis_sessions", "warning_lights")

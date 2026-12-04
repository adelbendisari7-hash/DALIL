"""Codes de secours de la double authentification (04/12/2026).

Revision ID: 0028
Revises: 0027
"""
from alembic import op
import sqlalchemy as sa

revision = "0028"
down_revision = "0027"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("totp_backup_codes", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("users", "totp_backup_codes")

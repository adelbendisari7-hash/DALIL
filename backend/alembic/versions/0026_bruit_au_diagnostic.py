"""Bruit du moteur enregistré sur l'accueil, gardé avec la session de diagnostic.

Revision ID: 0026
Revises: 0025
"""
from alembic import op
import sqlalchemy as sa

revision = "0026"
down_revision = "0025"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("diagnosis_sessions", sa.Column("engine_sound", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("diagnosis_sessions", "engine_sound")

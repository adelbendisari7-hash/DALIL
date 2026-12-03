"""Pleins des voitures du client : consommation réelle entre deux pleins complets.

Revision ID: 0021
Revises: 0020
"""
from alembic import op
import sqlalchemy as sa

revision = "0021"
down_revision = "0020"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "fuel_fills",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_vehicle_id", sa.Integer(), sa.ForeignKey("user_vehicles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("done_on", sa.Date(), nullable=False),
        sa.Column("km", sa.Integer(), nullable=False),
        sa.Column("liters", sa.Float(), nullable=False),
        sa.Column("price", sa.Float(), nullable=True),
        sa.Column("full", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("station", sa.String(120), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_fuel_fills_user_vehicle_id", "fuel_fills", ["user_vehicle_id"])


def downgrade() -> None:
    op.drop_index("ix_fuel_fills_user_vehicle_id", table_name="fuel_fills")
    op.drop_table("fuel_fills")

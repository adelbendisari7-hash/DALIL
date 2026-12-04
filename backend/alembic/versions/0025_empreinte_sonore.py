"""Empreinte sonore des voitures du client (« votre moteur sonne-t-il comme d'habitude ? »).

Revision ID: 0025
Revises: 0024
"""
from alembic import op
import sqlalchemy as sa

revision = "0025"
down_revision = "0024"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "vehicle_sound_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_vehicle_id", sa.Integer(), sa.ForeignKey("user_vehicles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("state", sa.String(12), nullable=False),
        sa.Column("takes", sa.JSON(), nullable=True),
        sa.Column("profile", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("user_vehicle_id", "state", name="uq_sound_profile_vehicle_state"),
    )
    op.create_index("ix_vehicle_sound_profiles_user_vehicle_id", "vehicle_sound_profiles", ["user_vehicle_id"])
    op.create_table(
        "vehicle_sound_checks",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_vehicle_id", sa.Integer(), sa.ForeignKey("user_vehicles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("state", sa.String(12), nullable=False),
        sa.Column("score", sa.Float(), nullable=False),
        sa.Column("verdict", sa.String(16), nullable=False),
        sa.Column("details", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_vehicle_sound_checks_user_vehicle_id", "vehicle_sound_checks", ["user_vehicle_id"])


def downgrade() -> None:
    op.drop_index("ix_vehicle_sound_checks_user_vehicle_id", table_name="vehicle_sound_checks")
    op.drop_table("vehicle_sound_checks")
    op.drop_index("ix_vehicle_sound_profiles_user_vehicle_id", table_name="vehicle_sound_profiles")
    op.drop_table("vehicle_sound_profiles")

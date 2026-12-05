"""Deuxième avis d'un mécanicien sur un diagnostic (05/12/2026).

Revision ID: 0032
Revises: 0031
"""
from alembic import op
import sqlalchemy as sa

revision = "0032"
down_revision = "0031"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "second_opinions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("session_id", sa.Integer(), sa.ForeignKey("diagnosis_sessions.id", ondelete="CASCADE"), nullable=False,
                  unique=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("wilaya_code", sa.String(4), sa.ForeignKey("wilayas.code"), nullable=True),
        sa.Column("question", sa.String(300), nullable=True),
        sa.Column("status", sa.String(10), nullable=False, server_default="open"),
        sa.Column("mechanic_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("verdict", sa.String(10), nullable=True),
        sa.Column("fault_id", sa.Integer(), sa.ForeignKey("faults.id"), nullable=True),
        sa.Column("category_id", sa.Integer(), sa.ForeignKey("part_categories.id"), nullable=True),
        sa.Column("note", sa.String(500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("answered_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("seen_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_second_opinions_user_id", "second_opinions", ["user_id"])
    op.create_index("ix_second_opinions_wilaya_code", "second_opinions", ["wilaya_code"])
    op.create_index("ix_second_opinions_status", "second_opinions", ["status"])
    op.create_index("ix_second_opinions_mechanic_user_id", "second_opinions", ["mechanic_user_id"])


def downgrade() -> None:
    for ix in ("mechanic_user_id", "status", "wilaya_code", "user_id"):
        op.drop_index(f"ix_second_opinions_{ix}", table_name="second_opinions")
    op.drop_table("second_opinions")

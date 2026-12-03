"""Pièces mises de côté : un client demande à un magasin de lui garder un produit jusqu'à une heure donnée.

Revision ID: 0022
Revises: 0021
"""
from alembic import op
import sqlalchemy as sa

revision = "0022"
down_revision = "0021"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "part_holds",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("shop_id", sa.Integer(), sa.ForeignKey("shops.id", ondelete="CASCADE"), nullable=False),
        sa.Column("product_id", sa.Integer(), sa.ForeignKey("products.id", ondelete="SET NULL"), nullable=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("price", sa.Float(), nullable=True),
        sa.Column("code", sa.String(4), nullable=False),
        sa.Column("until", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="pending"),
        sa.Column("answered_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_part_holds_shop_id", "part_holds", ["shop_id"])
    op.create_index("ix_part_holds_user_id", "part_holds", ["user_id"])
    op.create_index("ix_part_holds_status", "part_holds", ["status"])


def downgrade() -> None:
    for ix in ("ix_part_holds_status", "ix_part_holds_user_id", "ix_part_holds_shop_id"):
        op.drop_index(ix, table_name="part_holds")
    op.drop_table("part_holds")

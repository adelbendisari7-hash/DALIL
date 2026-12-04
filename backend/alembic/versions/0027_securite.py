"""Sécurité (04/12/2026) : numéro prouvé, jetons révocables, double authentification, jeton d'accès aux diagnostics,
journal des événements de sécurité.

Revision ID: 0027
Revises: 0026
"""
from alembic import op
import sqlalchemy as sa

revision = "0027"
down_revision = "0026"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("phone_verified_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("users", sa.Column("token_version", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("users", sa.Column("totp_secret", sa.String(300), nullable=True))
    op.add_column("users", sa.Column("totp_enabled_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("users", sa.Column("totp_last_step", sa.Integer(), nullable=True))
    op.add_column("diagnosis_sessions", sa.Column("access_token", sa.String(40), nullable=True))
    op.create_table(
        "revoked_tokens",
        sa.Column("jti", sa.String(40), primary_key=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False, index=True),
    )
    op.create_table(
        "security_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("kind", sa.String(40), nullable=False, index=True),
        sa.Column("client_hash", sa.String(16), nullable=True),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("detail", sa.String(300), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, index=True),
    )


def downgrade() -> None:
    op.drop_table("security_events")
    op.drop_table("revoked_tokens")
    op.drop_column("diagnosis_sessions", "access_token")
    for c in ("totp_last_step", "totp_enabled_at", "totp_secret", "token_version", "phone_verified_at"):
        op.drop_column("users", c)

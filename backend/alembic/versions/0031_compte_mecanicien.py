"""Compte mécanicien : voitures des clients, rattachées aux diagnostics et aux demandes de pièces (05/12/2026).

Revision ID: 0031
Revises: 0030
"""
from alembic import op
import sqlalchemy as sa

revision = "0031"
down_revision = "0030"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "mechanic_jobs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("mechanic_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("plate", sa.String(20), nullable=True),
        sa.Column("variant_id", sa.Integer(), sa.ForeignKey("vehicle_variants.id"), nullable=True),
        sa.Column("label", sa.String(120), nullable=True),
        sa.Column("client_first_name", sa.String(60), nullable=True),
        sa.Column("problem", sa.String(500), nullable=True),
        sa.Column("mileage_km", sa.Integer(), nullable=True),
        sa.Column("status", sa.String(10), nullable=False, server_default="open"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("done_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_mechanic_jobs_mechanic_user_id", "mechanic_jobs", ["mechanic_user_id"])
    op.create_index("ix_mechanic_jobs_status", "mechanic_jobs", ["status"])
    with op.batch_alter_table("diagnosis_sessions") as b:
        b.add_column(sa.Column("mechanic_job_id", sa.Integer(), nullable=True))
        b.create_foreign_key("fk_diagnosis_sessions_mechanic_job", "mechanic_jobs", ["mechanic_job_id"], ["id"], ondelete="SET NULL")
        b.create_index("ix_diagnosis_sessions_mechanic_job_id", ["mechanic_job_id"])
    with op.batch_alter_table("part_requests") as b:
        b.add_column(sa.Column("mechanic_job_id", sa.Integer(), nullable=True))
        b.create_foreign_key("fk_part_requests_mechanic_job", "mechanic_jobs", ["mechanic_job_id"], ["id"], ondelete="SET NULL")
        b.create_index("ix_part_requests_mechanic_job_id", ["mechanic_job_id"])


def downgrade() -> None:
    with op.batch_alter_table("part_requests") as b:
        b.drop_index("ix_part_requests_mechanic_job_id")
        b.drop_constraint("fk_part_requests_mechanic_job", type_="foreignkey")
        b.drop_column("mechanic_job_id")
    with op.batch_alter_table("diagnosis_sessions") as b:
        b.drop_index("ix_diagnosis_sessions_mechanic_job_id")
        b.drop_constraint("fk_diagnosis_sessions_mechanic_job", type_="foreignkey")
        b.drop_column("mechanic_job_id")
    op.drop_index("ix_mechanic_jobs_status", table_name="mechanic_jobs")
    op.drop_index("ix_mechanic_jobs_mechanic_user_id", table_name="mechanic_jobs")
    op.drop_table("mechanic_jobs")

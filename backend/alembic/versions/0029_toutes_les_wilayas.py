"""Tout le territoire : centre et cadre de carte de chaque wilaya (05/12/2026).

Les 69 wilayas et leurs communes sont chargées par `python -m app.seed` (data/seed/geo_algerie.json) ; les communes
d'Oran déjà en base gardent leur identifiant (comptes et magasins inchangés) et prennent leur code officiel ONS.

Revision ID: 0029
Revises: 0028
"""
from alembic import op
import sqlalchemy as sa

revision = "0029"
down_revision = "0028"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("wilayas", sa.Column("lat", sa.Float(), nullable=True))
    op.add_column("wilayas", sa.Column("lng", sa.Float(), nullable=True))
    op.add_column("wilayas", sa.Column("bbox", sa.JSON(), nullable=True))
    op.create_index("ix_communes_wilaya_code", "communes", ["wilaya_code"])


def downgrade() -> None:
    op.drop_index("ix_communes_wilaya_code", table_name="communes")
    op.drop_column("wilayas", "bbox")
    op.drop_column("wilayas", "lng")
    op.drop_column("wilayas", "lat")

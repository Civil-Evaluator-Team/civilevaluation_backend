"""Add engineering measurement records."""
from alembic import op
import sqlalchemy as sa

revision = "0004_measurements"
down_revision = "0003_property_building"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "measurements",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("organization_id", sa.Integer(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("property_id", sa.Integer(), sa.ForeignKey("properties.id", ondelete="CASCADE"), nullable=False),
        sa.Column("building_id", sa.Integer(), sa.ForeignKey("buildings.id", ondelete="SET NULL"), nullable=True),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("calculation_type", sa.String(length=60), nullable=False),
        sa.Column("dimensions", sa.JSON(), nullable=False),
        sa.Column("result", sa.Numeric(18, 6), nullable=False),
        sa.Column("unit", sa.String(length=30), nullable=False),
        sa.Column("formula_version", sa.String(length=20), server_default="1.0", nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("measured_by", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("measured_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_measurements_id", "measurements", ["id"])
    op.create_index("ix_measurements_organization_id", "measurements", ["organization_id"])
    op.create_index("ix_measurements_project_id", "measurements", ["project_id"])
    op.create_index("ix_measurements_property_id", "measurements", ["property_id"])
    op.create_index("ix_measurements_building_id", "measurements", ["building_id"])


def downgrade():
    op.drop_index("ix_measurements_building_id", table_name="measurements")
    op.drop_index("ix_measurements_property_id", table_name="measurements")
    op.drop_index("ix_measurements_project_id", table_name="measurements")
    op.drop_index("ix_measurements_organization_id", table_name="measurements")
    op.drop_index("ix_measurements_id", table_name="measurements")
    op.drop_table("measurements")
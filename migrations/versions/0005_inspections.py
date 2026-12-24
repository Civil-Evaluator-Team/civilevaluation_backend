"""Add building inspections and condition observations."""
from alembic import op
import sqlalchemy as sa

revision = "0005_inspections"
down_revision = "0004_measurements"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "inspections",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("organization_id", sa.Integer(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("property_id", sa.Integer(), sa.ForeignKey("properties.id", ondelete="CASCADE"), nullable=False),
        sa.Column("building_id", sa.Integer(), sa.ForeignKey("buildings.id", ondelete="SET NULL"), nullable=True),
        sa.Column("inspector_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("inspection_date", sa.Date(), nullable=False),
        sa.Column("status", sa.String(length=30), server_default="draft", nullable=False),
        sa.Column("overall_condition", sa.String(length=30), nullable=True),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=True),
    )
    op.create_index("ix_inspections_id", "inspections", ["id"])
    op.create_index("ix_inspections_organization_id", "inspections", ["organization_id"])
    op.create_index("ix_inspections_property_id", "inspections", ["property_id"])
    op.create_index("ix_inspections_building_id", "inspections", ["building_id"])

    op.create_table(
        "observations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("inspection_id", sa.Integer(), sa.ForeignKey("inspections.id", ondelete="CASCADE"), nullable=False),
        sa.Column("component", sa.String(length=100), nullable=False),
        sa.Column("defect_type", sa.String(length=100), nullable=False),
        sa.Column("severity", sa.String(length=30), server_default="moderate", nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("recommendation", sa.Text(), nullable=True),
        sa.Column("location_reference", sa.String(length=180), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_observations_id", "observations", ["id"])
    op.create_index("ix_observations_inspection_id", "observations", ["inspection_id"])


def downgrade():
    op.drop_index("ix_observations_inspection_id", table_name="observations")
    op.drop_index("ix_observations_id", table_name="observations")
    op.drop_table("observations")
    op.drop_index("ix_inspections_building_id", table_name="inspections")
    op.drop_index("ix_inspections_property_id", table_name="inspections")
    op.drop_index("ix_inspections_organization_id", table_name="inspections")
    op.drop_index("ix_inspections_id", table_name="inspections")
    op.drop_table("inspections")
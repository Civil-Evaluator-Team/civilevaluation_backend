"""Add standalone saved calculations that do not require a project.

Revision ID: 0010_standalone_calculations
Revises: 0009_measurement_units
"""
from alembic import op
import sqlalchemy as sa

revision = "0010_standalone_calculations"
down_revision = "0009_measurement_units"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "calculations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("organization_id", sa.Integer(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="SET NULL"), nullable=True),
        sa.Column("property_id", sa.Integer(), sa.ForeignKey("properties.id", ondelete="SET NULL"), nullable=True),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("category", sa.String(length=40), server_default="quantity", nullable=False),
        sa.Column("calculation_type", sa.String(length=60), nullable=False),
        sa.Column("dimensions", sa.JSON(), nullable=False),
        sa.Column("dimension_unit", sa.String(length=12), server_default="m", nullable=False),
        sa.Column("result", sa.Numeric(18, 6), nullable=False),
        sa.Column("result_unit", sa.String(length=30), nullable=False),
        sa.Column("formula_version", sa.String(length=20), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_by", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_calculations_organization_id", "calculations", ["organization_id"])
    op.create_index("ix_calculations_project_id", "calculations", ["project_id"])
    op.create_index("ix_calculations_property_id", "calculations", ["property_id"])
    op.create_index("ix_calculations_created_by", "calculations", ["created_by"])


def downgrade():
    op.drop_index("ix_calculations_created_by", table_name="calculations")
    op.drop_index("ix_calculations_property_id", table_name="calculations")
    op.drop_index("ix_calculations_project_id", table_name="calculations")
    op.drop_index("ix_calculations_organization_id", table_name="calculations")
    op.drop_table("calculations")
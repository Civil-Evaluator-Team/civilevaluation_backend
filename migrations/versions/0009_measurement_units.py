"""Persist the source unit for each measurement calculation.

Revision ID: 0009_measurement_units
Revises: 0008_reports
"""
from alembic import op
import sqlalchemy as sa

revision = "0009_measurement_units"
down_revision = "0008_reports"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "measurements",
        sa.Column("dimension_unit", sa.String(length=12), server_default="m", nullable=False),
    )


def downgrade():
    op.drop_column("measurements", "dimension_unit")

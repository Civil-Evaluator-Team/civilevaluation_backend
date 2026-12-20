"""Add valuation, cost and sale records."""
from alembic import op
import sqlalchemy as sa

revision = "0007_valuation_finance"
down_revision = "0006_documents"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "valuation_records",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("organization_id", sa.Integer(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("property_id", sa.Integer(), sa.ForeignKey("properties.id", ondelete="CASCADE"), nullable=False),
        sa.Column("valuation_date", sa.Date(), nullable=False),
        sa.Column("method", sa.String(length=100), nullable=False),
        sa.Column("status", sa.String(length=30), server_default="draft", nullable=False),
        sa.Column("land_value", sa.Numeric(18, 2), nullable=False),
        sa.Column("building_value", sa.Numeric(18, 2), nullable=False),
        sa.Column("total_value", sa.Numeric(18, 2), nullable=False),
        sa.Column("currency", sa.String(length=8), server_default="NPR", nullable=False),
        sa.Column("annual_depreciation_percent", sa.Numeric(7, 3), nullable=False),
        sa.Column("max_depreciation_percent", sa.Numeric(7, 3), nullable=False),
        sa.Column("prepared_by", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_valuation_records_id", "valuation_records", ["id"])
    op.create_index("ix_valuation_records_organization_id", "valuation_records", ["organization_id"])
    op.create_index("ix_valuation_records_property_id", "valuation_records", ["property_id"])

    op.create_table(
        "valuation_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("valuation_record_id", sa.Integer(), sa.ForeignKey("valuation_records.id", ondelete="CASCADE"), nullable=False),
        sa.Column("component", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("quantity", sa.Numeric(18, 4), nullable=False),
        sa.Column("unit", sa.String(length=30), nullable=False),
        sa.Column("rate", sa.Numeric(18, 4), nullable=False),
        sa.Column("gross_value", sa.Numeric(18, 2), nullable=False),
        sa.Column("depreciation_percent", sa.Numeric(7, 3), server_default="0", nullable=False),
        sa.Column("net_value", sa.Numeric(18, 2), nullable=False),
    )
    op.create_index("ix_valuation_items_id", "valuation_items", ["id"])
    op.create_index("ix_valuation_items_valuation_record_id", "valuation_items", ["valuation_record_id"])

    op.create_table(
        "cost_records",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("organization_id", sa.Integer(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="SET NULL"), nullable=True),
        sa.Column("property_id", sa.Integer(), sa.ForeignKey("properties.id", ondelete="SET NULL"), nullable=True),
        sa.Column("category", sa.String(length=80), nullable=False),
        sa.Column("amount", sa.Numeric(18, 2), nullable=False),
        sa.Column("currency", sa.String(length=8), server_default="NPR", nullable=False),
        sa.Column("cost_date", sa.Date(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("recorded_by", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_cost_records_id", "cost_records", ["id"])
    op.create_index("ix_cost_records_organization_id", "cost_records", ["organization_id"])
    op.create_index("ix_cost_records_project_id", "cost_records", ["project_id"])
    op.create_index("ix_cost_records_property_id", "cost_records", ["property_id"])

    op.create_table(
        "sales",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("organization_id", sa.Integer(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("property_id", sa.Integer(), sa.ForeignKey("properties.id", ondelete="CASCADE"), nullable=False),
        sa.Column("sale_date", sa.Date(), nullable=False),
        sa.Column("asking_price", sa.Numeric(18, 2), nullable=True),
        sa.Column("sale_price", sa.Numeric(18, 2), nullable=False),
        sa.Column("acquisition_cost", sa.Numeric(18, 2), server_default="0", nullable=False),
        sa.Column("transaction_cost", sa.Numeric(18, 2), server_default="0", nullable=False),
        sa.Column("currency", sa.String(length=8), server_default="NPR", nullable=False),
        sa.Column("status", sa.String(length=30), server_default="completed", nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("recorded_by", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_sales_id", "sales", ["id"])
    op.create_index("ix_sales_organization_id", "sales", ["organization_id"])
    op.create_index("ix_sales_property_id", "sales", ["property_id"])


def downgrade():
    op.drop_index("ix_sales_property_id", table_name="sales")
    op.drop_index("ix_sales_organization_id", table_name="sales")
    op.drop_index("ix_sales_id", table_name="sales")
    op.drop_table("sales")
    op.drop_index("ix_cost_records_property_id", table_name="cost_records")
    op.drop_index("ix_cost_records_project_id", table_name="cost_records")
    op.drop_index("ix_cost_records_organization_id", table_name="cost_records")
    op.drop_index("ix_cost_records_id", table_name="cost_records")
    op.drop_table("cost_records")
    op.drop_index("ix_valuation_items_valuation_record_id", table_name="valuation_items")
    op.drop_index("ix_valuation_items_id", table_name="valuation_items")
    op.drop_table("valuation_items")
    op.drop_index("ix_valuation_records_property_id", table_name="valuation_records")
    op.drop_index("ix_valuation_records_organization_id", table_name="valuation_records")
    op.drop_index("ix_valuation_records_id", table_name="valuation_records")
    op.drop_table("valuation_records")
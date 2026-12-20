"""Add separately stored resource-based unit rate analyses."""
from alembic import op
import sqlalchemy as sa


revision = "0011_rate_analyses"
down_revision = "0010_standalone_calculations"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "rate_analyses",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("organization_id", sa.Integer(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="SET NULL"), nullable=True),
        sa.Column("title", sa.String(180), nullable=False),
        sa.Column("item_description", sa.Text(), nullable=False),
        sa.Column("unit", sa.String(30), nullable=False),
        sa.Column("currency", sa.String(8), server_default="NPR", nullable=False),
        sa.Column("resources", sa.JSON(), nullable=False),
        sa.Column("overhead_percent", sa.Numeric(7, 3), nullable=False, server_default="0"),
        sa.Column("overhead_amount", sa.Numeric(18, 2), nullable=False),
        sa.Column("profit_percent", sa.Numeric(7, 3), nullable=False, server_default="0"),
        sa.Column("profit_amount", sa.Numeric(18, 2), nullable=False),
        sa.Column("tax_percent", sa.Numeric(7, 3), nullable=False, server_default="0"),
        sa.Column("tax_amount", sa.Numeric(18, 2), nullable=False),
        sa.Column("direct_cost", sa.Numeric(18, 2), nullable=False),
        sa.Column("total_rate", sa.Numeric(18, 2), nullable=False),
        sa.Column("formula_version", sa.String(20), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_by", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_rate_analyses_organization_id", "rate_analyses", ["organization_id"])
    op.create_index("ix_rate_analyses_project_id", "rate_analyses", ["project_id"])
    op.create_index("ix_rate_analyses_created_by", "rate_analyses", ["created_by"])


def downgrade():
    op.drop_index("ix_rate_analyses_created_by", table_name="rate_analyses")
    op.drop_index("ix_rate_analyses_project_id", table_name="rate_analyses")
    op.drop_index("ix_rate_analyses_organization_id", table_name="rate_analyses")
    op.drop_table("rate_analyses")
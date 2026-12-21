"""Add report templates and generated report records."""
from alembic import op
import sqlalchemy as sa

revision = "0008_reports"
down_revision = "0007_valuation_finance"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "report_templates",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("organization_id", sa.Integer(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=True),
        sa.Column("name", sa.String(length=180), nullable=False),
        sa.Column("template_version", sa.String(length=20), server_default="1.0", nullable=False),
        # Keep the default portable: PostgreSQL's ::json cast is invalid in SQLite.
        sa.Column("configuration", sa.JSON(), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_report_templates_id", "report_templates", ["id"])
    op.create_index("ix_report_templates_organization_id", "report_templates", ["organization_id"])

    op.create_table(
        "reports",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("organization_id", sa.Integer(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="SET NULL"), nullable=True),
        sa.Column("property_id", sa.Integer(), sa.ForeignKey("properties.id", ondelete="SET NULL"), nullable=True),
        sa.Column("valuation_record_id", sa.Integer(), sa.ForeignKey("valuation_records.id", ondelete="SET NULL"), nullable=True),
        sa.Column("report_number", sa.String(length=80), nullable=False),
        sa.Column("template_id", sa.Integer(), sa.ForeignKey("report_templates.id", ondelete="SET NULL"), nullable=True),
        sa.Column("status", sa.String(length=30), server_default="draft", nullable=False),
        sa.Column("version", sa.Integer(), server_default="1", nullable=False),
        sa.Column("storage_key", sa.String(length=500), nullable=True, unique=True),
        sa.Column("generated_by", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("issued_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("organization_id", "report_number", name="uq_report_org_number"),
    )
    op.create_index("ix_reports_id", "reports", ["id"])
    op.create_index("ix_reports_organization_id", "reports", ["organization_id"])
    op.create_index("ix_reports_project_id", "reports", ["project_id"])
    op.create_index("ix_reports_property_id", "reports", ["property_id"])


def downgrade():
    op.drop_index("ix_reports_property_id", table_name="reports")
    op.drop_index("ix_reports_project_id", table_name="reports")
    op.drop_index("ix_reports_organization_id", table_name="reports")
    op.drop_index("ix_reports_id", table_name="reports")
    op.drop_table("reports")
    op.drop_index("ix_report_templates_organization_id", table_name="report_templates")
    op.drop_index("ix_report_templates_id", table_name="report_templates")
    op.drop_table("report_templates")
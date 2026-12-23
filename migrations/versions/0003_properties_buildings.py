"""Add land/property, location, building and floor records."""
from alembic import op
import sqlalchemy as sa

revision = "0003_property_building"
down_revision = "0002_projects"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "properties",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("organization_id", sa.Integer(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("property_code", sa.String(length=60), nullable=True),
        sa.Column("name", sa.String(length=180), nullable=False),
        sa.Column("property_type", sa.String(length=40), server_default="land", nullable=False),
        sa.Column("ownership_status", sa.String(length=40), nullable=True),
        sa.Column("land_use", sa.String(length=80), nullable=True),
        sa.Column("area", sa.Numeric(14, 2), nullable=True),
        sa.Column("area_unit", sa.String(length=30), nullable=True),
        sa.Column("address", sa.String(length=500), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=30), server_default="active", nullable=False),
        sa.Column("created_by", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=True),
        sa.UniqueConstraint("organization_id", "property_code", name="uq_property_org_code"),
    )
    op.create_index("ix_properties_id", "properties", ["id"])
    op.create_index("ix_properties_organization_id", "properties", ["organization_id"])
    op.create_index("ix_properties_project_id", "properties", ["project_id"])

    op.create_table(
        "property_locations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("property_id", sa.Integer(), sa.ForeignKey("properties.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("country", sa.String(length=100), server_default="Nepal", nullable=True),
        sa.Column("province", sa.String(length=120), nullable=True),
        sa.Column("district", sa.String(length=120), nullable=True),
        sa.Column("municipality", sa.String(length=160), nullable=True),
        sa.Column("ward", sa.String(length=30), nullable=True),
        sa.Column("tole", sa.String(length=160), nullable=True),
        sa.Column("latitude", sa.Numeric(10, 7), nullable=True),
        sa.Column("longitude", sa.Numeric(10, 7), nullable=True),
        sa.Column("parcel_number", sa.String(length=100), nullable=True),
        sa.Column("map_sheet_number", sa.String(length=100), nullable=True),
    )
    op.create_index("ix_property_locations_id", "property_locations", ["id"])
    op.create_index("ix_property_locations_property_id", "property_locations", ["property_id"], unique=True)

    op.create_table(
        "buildings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("organization_id", sa.Integer(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("property_id", sa.Integer(), sa.ForeignKey("properties.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(length=180), nullable=False),
        sa.Column("building_type", sa.String(length=60), nullable=True),
        sa.Column("usage", sa.String(length=80), nullable=True),
        sa.Column("construction_year", sa.Integer(), nullable=True),
        sa.Column("structure_type", sa.String(length=80), nullable=True),
        sa.Column("foundation_material", sa.String(length=100), nullable=True),
        sa.Column("roof_material", sa.String(length=100), nullable=True),
        sa.Column("wall_material", sa.String(length=100), nullable=True),
        sa.Column("condition", sa.String(length=40), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=True),
    )
    op.create_index("ix_buildings_id", "buildings", ["id"])
    op.create_index("ix_buildings_organization_id", "buildings", ["organization_id"])
    op.create_index("ix_buildings_property_id", "buildings", ["property_id"])

    op.create_table(
        "building_floors",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("building_id", sa.Integer(), sa.ForeignKey("buildings.id", ondelete="CASCADE"), nullable=False),
        sa.Column("floor_label", sa.String(length=60), nullable=False),
        sa.Column("floor_number", sa.Integer(), nullable=False),
        sa.Column("floor_area", sa.Numeric(14, 2), nullable=True),
        sa.Column("area_unit", sa.String(length=30), server_default="sqft", nullable=True),
        sa.Column("use_type", sa.String(length=80), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
    )
    op.create_index("ix_building_floors_id", "building_floors", ["id"])
    op.create_index("ix_building_floors_building_id", "building_floors", ["building_id"])


def downgrade():
    op.drop_index("ix_building_floors_building_id", table_name="building_floors")
    op.drop_index("ix_building_floors_id", table_name="building_floors")
    op.drop_table("building_floors")
    op.drop_index("ix_buildings_property_id", table_name="buildings")
    op.drop_index("ix_buildings_organization_id", table_name="buildings")
    op.drop_index("ix_buildings_id", table_name="buildings")
    op.drop_table("buildings")
    op.drop_index("ix_property_locations_property_id", table_name="property_locations")
    op.drop_index("ix_property_locations_id", table_name="property_locations")
    op.drop_table("property_locations")
    op.drop_index("ix_properties_project_id", table_name="properties")
    op.drop_index("ix_properties_organization_id", table_name="properties")
    op.drop_index("ix_properties_id", table_name="properties")
    op.drop_table("properties")
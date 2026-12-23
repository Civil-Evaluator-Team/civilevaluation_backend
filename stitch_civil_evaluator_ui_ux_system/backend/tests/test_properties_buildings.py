import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from models import Building, Organization, OrganizationMember, Project, User
from routes.properties import create_building, create_building_floor, create_property, list_building_floors, list_buildings
from schemas.building import BuildingCreate, BuildingFloorCreate
from schemas.property import PropertyCreate, PropertyLocationCreate


@pytest.fixture
def property_context():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    user = User(firebase_uid="property-test-uid", full_name="Property Owner", email="property@example.com")
    session.add(user)
    session.flush()
    organization = Organization(name="Property Test Organization")
    session.add(organization)
    session.flush()
    session.add(OrganizationMember(organization_id=organization.id, user_id=user.id, role="owner", status="active"))
    project = Project(organization_id=organization.id, name="Land Survey Project", created_by=user.id)
    session.add(project)
    session.commit()
    try:
        yield session, user, organization, project
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_create_property_with_location(property_context):
    db, user, organization, project = property_context
    payload = PropertyCreate(
        project_id=project.id,
        name="Parcel 18 Residential Land",
        property_code="LAND-018",
        area="1250.50",
        area_unit="sqft",
        location=PropertyLocationCreate(district="Kathmandu", municipality="Kathmandu Metropolitan City", ward="10", latitude="27.7000", longitude="85.3330"),
    )

    property_record = create_property(organization.id, payload, db, user)

    assert property_record.organization_id == organization.id
    assert property_record.location.district == "Kathmandu"
    assert str(property_record.area) == "1250.50"


def test_create_building_and_floor(property_context):
    db, user, organization, project = property_context
    property_record = create_property(
        organization.id,
        PropertyCreate(project_id=project.id, name="Main Property"),
        db,
        user,
    )
    building = create_building(
        property_record.id,
        BuildingCreate(name="Main Residential Building", building_type="residential", construction_year=2018, structure_type="RCC"),
        db,
        user,
    )
    floor = create_building_floor(
        building.id,
        BuildingFloorCreate(floor_label="Ground Floor", floor_number=0, floor_area="950.00", area_unit="sqft"),
        db,
        user,
    )

    assert building.organization_id == organization.id
    assert floor.building_id == building.id
    assert len(list_buildings(property_record.id, db, user)) == 1
    assert len(list_building_floors(building.id, db, user)) == 1


def test_property_cannot_reference_project_from_another_organization(property_context):
    db, user, organization, _ = property_context
    foreign_org = Organization(name="Foreign Organization")
    db.add(foreign_org)
    db.flush()
    foreign_project = Project(organization_id=foreign_org.id, name="Foreign Project", created_by=user.id)
    db.add(foreign_project)
    db.commit()

    with pytest.raises(HTTPException) as error:
        create_property(organization.id, PropertyCreate(project_id=foreign_project.id, name="Invalid Property"), db, user)

    assert error.value.status_code == 404
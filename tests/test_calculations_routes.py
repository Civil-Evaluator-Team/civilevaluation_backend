from decimal import Decimal

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from models import Organization, OrganizationMember, Project, Property, User
from routes.calculations import delete_calculation, list_calculations, save_calculation
from schemas.calculation import CalculationCreate


@pytest.fixture
def calculation_context():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    user = User(firebase_uid="standalone-calc-user", full_name="Calculation User", email="calc@example.com")
    session.add(user)
    session.flush()
    organization = Organization(name="Standalone Calculation Organization")
    session.add(organization)
    session.flush()
    session.add(OrganizationMember(organization_id=organization.id, user_id=user.id, role="evaluator", status="active"))
    session.commit()
    try:
        yield session, user, organization
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_save_and_list_calculation_without_project_or_property(calculation_context):
    db, user, organization = calculation_context
    record = save_calculation(
        organization.id,
        CalculationCreate(
            title="Quick slab volume", category="quantity", calculation_type="concrete_volume",
            dimensions={"length": 8, "width": 6, "depth": Decimal("0.15")}, dimension_unit="m",
        ),
        db,
        user,
    )
    assert record.project_id is None
    assert record.property_id is None
    assert record.result == Decimal("7.200000")
    assert record.result_unit == "m3"
    rows = list_calculations(organization.id, db, user)
    assert len(rows) == 1
    assert rows[0].title == "Quick slab volume"


def test_delete_saved_calculation_is_scoped_to_creator(calculation_context):
    db, user, organization = calculation_context
    record = save_calculation(
        organization.id,
        CalculationCreate(title="Room area", calculation_type="rectangle_area", dimensions={"length": 4, "width": 5}),
        db,
        user,
    )
    delete_calculation(organization.id, record.id, db, user)
    assert list_calculations(organization.id, db, user) == []


def test_viewer_cannot_save_or_delete_calculations(calculation_context):
    db, _, organization = calculation_context
    viewer = User(firebase_uid="calculation-viewer", full_name="Viewer", email="viewer-calc@example.com")
    db.add(viewer)
    db.flush()
    db.add(OrganizationMember(organization_id=organization.id, user_id=viewer.id, role="viewer", status="active"))
    db.commit()
    payload = CalculationCreate(
        title="Viewer calculation", calculation_type="rectangle_area", dimensions={"length": 4, "width": 5}
    )
    with pytest.raises(HTTPException) as error:
        save_calculation(organization.id, payload, db, viewer)
    assert error.value.status_code == 403


def test_property_linked_calculation_infers_its_project(calculation_context):
    db, user, organization = calculation_context
    project = Project(organization_id=organization.id, name="Linked project", created_by=user.id)
    db.add(project)
    db.flush()
    property_record = Property(
        organization_id=organization.id, project_id=project.id, name="Linked property", created_by=user.id
    )
    db.add(property_record)
    db.commit()
    record = save_calculation(
        organization.id,
        CalculationCreate(
            title="Property area", calculation_type="rectangle_area", dimensions={"length": 4, "width": 5},
            property_id=property_record.id,
        ), db, user,
    )
    assert record.project_id == project.id
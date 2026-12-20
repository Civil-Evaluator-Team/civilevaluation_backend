from datetime import date

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from models import Building, Organization, OrganizationMember, Project, Property, User
from routes.inspections import create_inspection, create_observation, list_inspections, list_observations
from schemas.inspection import InspectionCreate, ObservationCreate


@pytest.fixture
def inspection_context():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    user = User(firebase_uid="inspection-test-uid", full_name="Site Engineer", email="inspector@example.com")
    session.add(user)
    session.flush()
    organization = Organization(name="Inspection Organization")
    session.add(organization)
    session.flush()
    session.add(OrganizationMember(organization_id=organization.id, user_id=user.id, role="engineer", status="active"))
    project = Project(organization_id=organization.id, name="Inspection Project", created_by=user.id)
    session.add(project)
    session.flush()
    property_record = Property(organization_id=organization.id, project_id=project.id, name="Inspection Property", created_by=user.id)
    session.add(property_record)
    session.commit()
    try:
        yield session, user, organization, property_record
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_create_inspection_and_observation(inspection_context):
    db, user, organization, property_record = inspection_context
    inspection = create_inspection(
        organization.id,
        InspectionCreate(property_id=property_record.id, inspection_date=date(2026, 12, 16), overall_condition="fair"),
        db,
        user,
    )
    observation = create_observation(
        inspection.id,
        ObservationCreate(component="External wall", defect_type="Crack", severity="moderate", description="Hairline crack near window", recommendation="Monitor and seal after assessment"),
        db,
        user,
    )

    assert inspection.inspector_id == user.id
    assert observation.inspection_id == inspection.id
    assert len(list_inspections(organization.id, None, db, user)) == 1
    assert len(list_observations(inspection.id, db, user)) == 1


def test_inspection_cannot_use_property_from_another_organization(inspection_context):
    db, user, organization, _ = inspection_context
    other_org = Organization(name="Other Inspection Organization")
    db.add(other_org)
    db.flush()
    other_project = Project(organization_id=other_org.id, name="Other Project", created_by=user.id)
    db.add(other_project)
    db.flush()
    other_property = Property(organization_id=other_org.id, project_id=other_project.id, name="Other Property", created_by=user.id)
    db.add(other_property)
    db.commit()

    with pytest.raises(HTTPException) as error:
        create_inspection(
            organization.id,
            InspectionCreate(property_id=other_property.id, inspection_date=date(2026, 12, 16)),
            db,
            user,
        )

    assert error.value.status_code == 404
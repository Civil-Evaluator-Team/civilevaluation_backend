from decimal import Decimal

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from models import Organization, OrganizationMember, User
from models.calculation import Calculation
from routes.calculations import delete_calculation, list_calculations, save_calculation
from schemas.calculation import CalculationCreate


@pytest.fixture
def calculation_context():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    user = User(firebase_uid="saved-calculation-user", full_name="Calculation User", email="calc@example.com")
    session.add(user)
    session.flush()
    organization = Organization(name="Saved Calculation Organization")
    session.add(organization)
    session.flush()
    session.add(OrganizationMember(
        organization_id=organization.id, user_id=user.id, role="evaluator", status="active"
    ))
    session.commit()
    try:
        yield session, user, organization
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_prismoidal_calculation_is_saved_and_listed(calculation_context):
    db, user, organization = calculation_context
    payload = CalculationCreate(
        title="Foundation earthwork section",
        category="earthwork",
        calculation_type="prismoidal_volume",
        dimension_unit="m",
        dimensions={"length": 5, "area_start": 10, "area_mid": 12, "area_end": 14},
    )

    saved = save_calculation(organization.id, payload, db, user)
    rows = list_calculations(organization.id, db, user)

    assert saved.result == Decimal("60.000000")
    assert saved.result_unit == "m3"
    assert saved.formula_version == "2.1"
    assert len(rows) == 1
    assert rows[0].title == "Foundation earthwork section"


def test_saved_calculation_can_be_deleted(calculation_context):
    db, user, organization = calculation_context
    record = Calculation(
        organization_id=organization.id, title="Temporary", category="geometry",
        calculation_type="rectangle_area", dimensions={"length": "2", "width": "3"},
        dimension_unit="m", result=Decimal("6"), result_unit="m2",
        formula_version="2.1", created_by=user.id,
    )
    db.add(record)
    db.commit()
    record_id = record.id

    delete_calculation(organization.id, record_id, db, user)

    assert db.query(Calculation).filter_by(id=record_id).first() is None


def test_saved_calculation_is_private_to_its_creator(calculation_context):
    db, user, organization = calculation_context
    other_user = User(firebase_uid="other-calculation-user", full_name="Other", email="other@example.com")
    db.add(other_user)
    db.commit()
    db.add(OrganizationMember(
        organization_id=organization.id, user_id=other_user.id, role="evaluator", status="active"
    ))
    db.commit()
    record = Calculation(
        organization_id=organization.id, title="Private", category="geometry",
        calculation_type="rectangle_area", dimensions={"length": "2", "width": "3"},
        dimension_unit="m", result=Decimal("6"), result_unit="m2",
        formula_version="2.1", created_by=user.id,
    )
    db.add(record)
    db.commit()

    with pytest.raises(HTTPException) as error:
        delete_calculation(organization.id, record.id, db, other_user)

    assert error.value.status_code == 404
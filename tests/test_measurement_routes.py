from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from models import Organization, OrganizationMember, Project, Property, User
from routes.measurements import calculate_measurement_preview, convert_measurement_unit, create_measurement
from schemas.measurement import MeasurementCalculateRequest, MeasurementConvertRequest, MeasurementCreate, MeasurementCalculationResponse


@pytest.fixture
def measurement_context():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    user = User(firebase_uid="measurement-api-user", full_name="Measurement User", email="measure@example.com")
    session.add(user)
    session.flush()
    organization = Organization(name="Measurement API Organization")
    session.add(organization)
    session.flush()
    session.add(OrganizationMember(organization_id=organization.id, user_id=user.id, role="evaluator", status="active"))
    project = Project(organization_id=organization.id, name="Measurement API Project", created_by=user.id)
    session.add(project)
    session.flush()
    property_record = Property(organization_id=organization.id, project_id=project.id, name="Measurement Property", area=Decimal("1000"), area_unit="sqft", created_by=user.id)
    session.add(property_record)
    session.commit()
    try:
        yield session, user, organization, project, property_record
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_preview_returns_formula_and_units(measurement_context):
    _, user, _, _, _ = measurement_context
    response = calculate_measurement_preview(
        MeasurementCalculateRequest(
            calculation_type="concrete_volume",
            dimension_unit="m",
            dimensions={"length": 8, "width": 6, "depth": 0.15},
        ),
        user,
    )
    assert response.result == Decimal("7.200000")
    assert response.result_unit == "m3"
    assert "depth" in response.formula
    assert response.formula_version == "2.1"
    assert response.assumptions


def test_prismoidal_preview_exposes_volume_formula_and_unit(measurement_context):
    _, user, _, _, _ = measurement_context
    response = calculate_measurement_preview(
        MeasurementCalculateRequest(
            calculation_type="prismoidal_volume",
            dimension_unit="m",
            dimensions={"length": 5, "area_start": 10, "area_mid": 12, "area_end": 14},
        ),
        user,
    )
    assert response.result == Decimal("60.000000")
    assert response.result_unit == "m3"
    assert "4" in response.formula
    assert response.formula_version == "2.1"


def test_unit_conversion_endpoint_supports_nepal_land_units(measurement_context):
    _, user, _, _, _ = measurement_context
    response = convert_measurement_unit(
        MeasurementConvertRequest(value=1, from_unit="ropani", to_unit="sqft", dimension="area"),
        user,
    )
    assert response.result == Decimal("5476.000000")


def test_saved_measurement_converts_output_and_persists_input_unit(measurement_context):
    db, user, organization, project, property_record = measurement_context
    record = create_measurement(
        organization.id,
        MeasurementCreate(
            project_id=project.id,
            property_id=property_record.id,
            title="Ground floor area",
            calculation_type="rectangle_area",
            dimensions={"length": 10, "width": 20},
            dimension_unit="m",
            unit="sqft",
        ),
        db,
        user,
    )
    assert record.result == Decimal("2152.782083")
    assert record.unit == "sqft"
    assert record.dimension_unit == "m"
    response = MeasurementCalculationResponse(
        calculation_type=record.calculation_type,
        dimensions={},
        dimension_unit=record.dimension_unit,
        result=record.result,
        result_unit=record.unit,
        formula=record.formula,
        assumptions=record.assumptions,
    )
    assert response.formula
    assert response.assumptions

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
    assert saved.formula_version == "2.2"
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


def test_beam_udl_moment_preview_uses_simply_supported_full_span_udl():
    from services.measurement_service import calculate_measurement, result_unit_for

    result = calculate_measurement("beam_udl_moment", {
        "span_m": Decimal("6"), "udl_kn_per_m": Decimal("12")
    }, "m")

    assert result == Decimal("54.000000")
    assert result_unit_for("beam_udl_moment", "m") == "kN·m"


def test_structural_design_calculation_can_be_saved(calculation_context):
    db, user, organization = calculation_context
    saved = save_calculation(
        organization.id,
        CalculationCreate(
            title="Preliminary beam moment",
            category="design",
            calculation_type="beam_udl_moment",
            dimension_unit="m",
            dimensions={"span_m": 6, "udl_kn_per_m": 12},
        ),
        db,
        user,
    )
    assert saved.category == "design"
    assert saved.result == Decimal("54.000000")
    assert saved.result_unit == "kN·m"


def test_column_axial_stress_returns_mpa():
    from services.measurement_service import calculate_measurement, result_unit_for

    result = calculate_measurement("column_axial_stress", {
        "axial_load_kn": Decimal("1000"), "area_mm2": Decimal("250000")
    }, "m")

    assert result == Decimal("4.000000")
    assert result_unit_for("column_axial_stress", "m") == "MPa"


def test_structural_calculations_reject_zero_or_missing_inputs():
    from services.measurement_service import calculate_measurement

    with pytest.raises(ValueError, match="greater than zero"):
        calculate_measurement("beam_udl_moment", {"span_m": Decimal("0"), "udl_kn_per_m": Decimal("5")}, "m")


def test_beam_udl_shear_and_column_reinforcement_ratio():
    from services.measurement_service import calculate_measurement, result_unit_for

    shear = calculate_measurement("beam_udl_shear", {
        "span_m": Decimal("6"), "udl_kn_per_m": Decimal("12")
    }, "m")
    ratio = calculate_measurement("column_reinforcement_ratio", {
        "steel_area_mm2": Decimal("2000"), "gross_area_mm2": Decimal("400000")
    }, "m")

    assert shear == Decimal("36.000000")
    assert result_unit_for("beam_udl_shear", "m") == "kN"
    assert ratio == Decimal("0.500000")
    assert result_unit_for("column_reinforcement_ratio", "m") == "%"
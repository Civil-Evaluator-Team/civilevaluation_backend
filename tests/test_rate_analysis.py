from decimal import Decimal

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from models import Organization, OrganizationMember, User
from routes.rate_analysis import create_rate_analysis, delete_rate_analysis, list_rate_analyses, preview_rate_analysis
from schemas.rate_analysis import RateAnalysisCreate
from services.rate_analysis_service import calculate_unit_rate


@pytest.fixture
def rate_context():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    user = User(firebase_uid="rate-analysis-user", full_name="Rate User", email="rates@example.com")
    session.add(user)
    session.flush()
    organization = Organization(name="Rate Analysis Organization")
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


def sample_resources():
    return [
        {"resource_type": "material", "description": "Cement", "unit": "bag", "consumption": 8, "rate": 500},
        {"resource_type": "material", "description": "Sand", "unit": "m3", "consumption": 0.4, "rate": 2500},
        {"resource_type": "labour", "description": "Skilled mason", "unit": "day", "consumption": 1, "rate": 1500},
    ]


def test_unit_rate_calculation_breaks_down_costs_and_percentages():
    result = calculate_unit_rate(sample_resources(), overhead_percent=10, profit_percent=5, tax_percent=13)

    assert result["direct_cost"] == Decimal("6500.00")
    assert result["overhead_amount"] == Decimal("650.00")
    assert result["profit_amount"] == Decimal("357.50")
    assert result["tax_amount"] == Decimal("975.98")
    assert result["total_rate"] == Decimal("8483.48")


def test_resource_wastage_is_applied_to_consumption_only():
    resources = [{
        "resource_type": "material", "description": "Cement", "unit": "bag",
        "consumption": 8, "rate": 500, "wastage_percent": 5,
    }]
    result = calculate_unit_rate(resources)

    assert result["resources"][0]["effective_consumption"] == "8.40"
    assert result["resources"][0]["amount"] == "4200.00"
    assert result["direct_cost"] == Decimal("4200.00")


@pytest.mark.parametrize("resources,overhead,profit,tax", [
    ([], 0, 0, 0),
    ([{"consumption": 0, "rate": 10}], 0, 0, 0),
    ([{"consumption": 1, "rate": -1}], 0, 0, 0),
    ([{"consumption": 1, "rate": 10, "wastage_percent": 101}], 0, 0, 0),
    ([{"consumption": 1, "rate": 10}], 101, 0, 0),
])
def test_invalid_rate_inputs_are_rejected(resources, overhead, profit, tax):
    with pytest.raises(ValueError):
        calculate_unit_rate(resources, overhead, profit, tax)


def test_rate_analysis_is_saved_and_listed(rate_context):
    db, user, organization = rate_context
    payload = RateAnalysisCreate(
        title="RCC concrete 1:1.5:3", item_description="One cubic metre of RCC concrete",
        unit="m3", resources=sample_resources(), overhead_percent=10,
        profit_percent=5, tax_percent=13,
    )

    saved = create_rate_analysis(organization.id, payload, db, user)
    rows = list_rate_analyses(organization.id, db, user)

    assert saved.total_rate == Decimal("8483.48")
    assert saved.currency == "NPR"
    assert len(rows) == 1
    assert rows[0].resources[0]["description"] == "Cement"


def test_rate_analysis_preview_does_not_persist_a_record(rate_context):
    db, user, organization = rate_context
    payload = RateAnalysisCreate(
        title="Preview only", item_description="Test unit rate", unit="m3",
        resources=sample_resources(), overhead_percent=10,
    )

    result = preview_rate_analysis(payload, user)

    assert result["direct_cost"] == Decimal("6500.00")
    assert result["total_rate"] == Decimal("7150.00")
    assert list_rate_analyses(organization.id, db, user) == []


def test_rate_analysis_delete_is_scoped_to_creator(rate_context):
    db, user, organization = rate_context
    payload = RateAnalysisCreate(
        title="Test rate", item_description="Test item", unit="m2", resources=sample_resources()
    )
    saved = create_rate_analysis(organization.id, payload, db, user)
    other = User(firebase_uid="other-rate-user", full_name="Other", email="other-rates@example.com")
    db.add(other)
    db.flush()
    db.add(OrganizationMember(organization_id=organization.id, user_id=other.id, role="evaluator", status="active"))
    db.commit()

    with pytest.raises(HTTPException) as error:
        delete_rate_analysis(organization.id, saved.id, db, other)
    assert error.value.status_code == 404

    delete_rate_analysis(organization.id, saved.id, db, user)
    assert list_rate_analyses(organization.id, db, user) == []


def test_viewer_cannot_create_rate_analysis(rate_context):
    db, _user, organization = rate_context
    viewer = User(firebase_uid="rate-viewer", full_name="Viewer", email="viewer-rate@example.com")
    db.add(viewer)
    db.flush()
    db.add(OrganizationMember(organization_id=organization.id, user_id=viewer.id, role="viewer", status="active"))
    db.commit()
    payload = RateAnalysisCreate(
        title="Viewer rate", item_description="Viewer must not save this", unit="m2", resources=sample_resources()
    )
    with pytest.raises(HTTPException) as error:
        create_rate_analysis(organization.id, payload, db, viewer)
    assert error.value.status_code == 403
from datetime import date
from decimal import Decimal

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from models import Building, BuildingFloor, Organization, OrganizationMember, Project, Property, Sale, User
from routes.valuations import create_cost, create_sale, create_valuation
from schemas.valuation import CostCreate, SaleCreate, ValuationCreate


@pytest.fixture
def valuation_context():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    user = User(firebase_uid="valuation-test-uid", full_name="Valuation Engineer", email="valuer@example.com")
    session.add(user)
    session.flush()
    organization = Organization(name="Valuation Organization")
    session.add(organization)
    session.flush()
    session.add(OrganizationMember(organization_id=organization.id, user_id=user.id, role="evaluator", status="active"))
    project = Project(organization_id=organization.id, name="Valuation Project", created_by=user.id)
    session.add(project)
    session.flush()
    property_record = Property(organization_id=organization.id, project_id=project.id, name="Valuation Property", area=Decimal("1000.00"), area_unit="sqft", created_by=user.id)
    session.add(property_record)
    session.flush()
    building = Building(organization_id=organization.id, property_id=property_record.id, name="Main Building", construction_year=2016)
    session.add(building)
    session.flush()
    session.add(BuildingFloor(building_id=building.id, floor_label="Ground", floor_number=0, floor_area=Decimal("800.00"), area_unit="sqft"))
    session.commit()
    try:
        yield session, user, organization, property_record
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_valuation_uses_user_configured_rates_and_depreciation(valuation_context):
    db, user, organization, property_record = valuation_context
    valuation = create_valuation(
        organization.id,
        property_record.id,
        ValuationCreate(
            valuation_date=date(2026, 12, 16), method="User configured area-rate method",
            land_rate=Decimal("1000"), land_rate_unit="sqft",
            building_rate=Decimal("3000"), building_rate_unit="sqft",
            annual_depreciation_percent=Decimal("1.5"), max_depreciation_percent=Decimal("80"),
        ),
        db,
        user,
    )

    assert valuation.land_value == Decimal("1000000.00")
    assert valuation.building_value == Decimal("2040000.00")
    assert valuation.total_value == Decimal("3040000.00")


def test_valuation_rejects_mismatched_land_rate_unit(valuation_context):
    db, user, organization, property_record = valuation_context
    with pytest.raises(HTTPException) as error:
        create_valuation(
            organization.id,
            property_record.id,
            ValuationCreate(
                valuation_date=date(2026, 12, 16), method="Rate method",
                land_rate=Decimal("1000"), land_rate_unit="sqm",
                building_rate=Decimal("3000"), building_rate_unit="sqft",
                annual_depreciation_percent=Decimal("1"), max_depreciation_percent=Decimal("80"),
            ),
            db,
            user,
        )
    assert error.value.status_code == 422


def test_sale_profit_loss_is_calculated(valuation_context):
    db, user, organization, property_record = valuation_context
    sale = create_sale(
        organization.id,
        SaleCreate(
            property_id=property_record.id, sale_date=date(2026, 12, 16), sale_price=Decimal("5000000"),
            acquisition_cost=Decimal("3500000"), transaction_cost=Decimal("100000"),
        ),
        db,
        user,
    )
    assert sale.profit_loss == Decimal("1400000.00")


def test_cost_linked_to_property_infers_project(valuation_context):
    db, user, organization, property_record = valuation_context
    cost = create_cost(
        organization.id,
        CostCreate(property_id=property_record.id, category="Materials", amount=Decimal("2500"), cost_date=date(2026, 12, 16)),
        db, user,
    )
    assert cost.project_id == property_record.project_id


def test_cost_rejects_property_and_project_mismatch(valuation_context):
    db, user, organization, property_record = valuation_context
    other_project = Project(organization_id=organization.id, name="Other project", created_by=user.id)
    db.add(other_project)
    db.commit()
    with pytest.raises(HTTPException) as error:
        create_cost(
            organization.id,
            CostCreate(project_id=other_project.id, property_id=property_record.id, category="Materials", amount=Decimal("2500"), cost_date=date(2026, 12, 16)),
            db, user,
        )
    assert error.value.status_code == 422
"""Full FastAPI workflow tests against an isolated in-memory SQLite database."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from database.database import get_db
import main as main_module
app = main_module.app
from models import (  # noqa: F401 - register all application models with SQLAlchemy metadata
    User, Organization, OrganizationMember, Project, ProjectMember, Property,
    PropertyLocation, Building, BuildingFloor, Measurement, Calculation,
    RateAnalysis, Inspection, Observation, Document, ValuationRecord,
    ValuationItem, CostRecord, Sale, Report, ReportTemplate,
)
from services import local_storage


@pytest.fixture
def api_client(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    # The application lifespan runs Alembic; use metadata only for this
    # isolated in-memory test database instead of touching the developer DB.
    monkeypatch.setattr(main_module, "initialize_database", lambda: Base.metadata.create_all(bind=engine))
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db():
        session = session_factory()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.pop(get_db, None)
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_signup_authenticate_create_project_and_reload_from_sqlite(api_client):
    signup = api_client.post("/api/v1/auth/signup", json={
        "full_name": "Workflow Test Engineer",
        "email": "workflow-test@example.com",
        "password": "workflow-safe-password-123",
        "organization_name": "Workflow Test Engineering",
    })
    assert signup.status_code == 201
    auth = signup.json()
    headers = {"Authorization": f"Bearer {auth['access_token']}"}

    profile = api_client.get("/api/v1/auth/me", headers=headers)
    assert profile.status_code == 200
    assert profile.json()["email"] == "workflow-test@example.com"

    organizations = api_client.get("/api/v1/organizations", headers=headers)
    assert organizations.status_code == 200
    organization_id = organizations.json()[0]["id"]

    created = api_client.post(
        f"/api/v1/organizations/{organization_id}/projects",
        headers=headers,
        json={"name": "Workflow Persistence Check", "status": "planning"},
    )
    assert created.status_code == 201
    project_id = created.json()["id"]

    reloaded = api_client.get(
        f"/api/v1/organizations/{organization_id}/projects",
        headers=headers,
    )
    assert reloaded.status_code == 200
    assert any(row["id"] == project_id and row["name"] == "Workflow Persistence Check" for row in reloaded.json())

    calculation = api_client.post(
        "/api/v1/measurements/calculate",
        headers=headers,
        json={
            "calculation_type": "rectangle_area",
            "dimension_unit": "m",
            "dimensions": {"length": 10, "width": 5},
        },
    )
    assert calculation.status_code == 200
    assert calculation.json()["result"] == "50.000000"
    assert calculation.json()["result_unit"] == "m2"


def test_authenticated_organization_workflow_persists_related_records(api_client, tmp_path, monkeypatch):
    monkeypatch.setattr(local_storage, "STORAGE_ROOT", tmp_path)
    auth_response = api_client.post("/api/v1/auth/signup", json={
        "full_name": "Workflow Engineer",
        "email": "complete-workflow@example.com",
        "password": "workflow-safe-password-123",
        "organization_name": "Complete Workflow Engineering",
    })
    assert auth_response.status_code == 201
    headers = {"Authorization": f"Bearer {auth_response.json()['access_token']}"}
    organization_id = auth_response.json()["organization"]["id"]

    project_response = api_client.post(
        f"/api/v1/organizations/{organization_id}/projects",
        headers=headers,
        json={"name": "Integrated Property Project", "status": "planning"},
    )
    assert project_response.status_code == 201, project_response.text
    project_id = project_response.json()["id"]

    property_response = api_client.post(
        f"/api/v1/organizations/{organization_id}/properties",
        headers=headers,
        json={
            "project_id": project_id,
            "name": "Test Valuation Property",
            "property_type": "residential",
            "area": 100,
            "area_unit": "sqft",
            "location": {"district": "Kathmandu", "municipality": "Kathmandu Metropolitan City", "ward": "10"},
        },
    )
    assert property_response.status_code == 201, property_response.text
    property_id = property_response.json()["id"]

    building_response = api_client.post(
        f"/api/v1/properties/{property_id}/buildings",
        headers=headers,
        json={"name": "Main Building", "construction_year": 2015, "structure_type": "RCC", "condition": "good"},
    )
    assert building_response.status_code == 201, building_response.text
    building_id = building_response.json()["id"]
    floor_response = api_client.post(
        f"/api/v1/buildings/{building_id}/floors",
        headers=headers,
        json={"floor_label": "Ground Floor", "floor_number": 0, "floor_area": 500, "area_unit": "sqft"},
    )
    assert floor_response.status_code == 201, floor_response.text

    measurement_response = api_client.post(
        f"/api/v1/organizations/{organization_id}/measurements",
        headers=headers,
        json={
            "project_id": project_id,
            "property_id": property_id,
            "building_id": building_id,
            "title": "Ground floor area check",
            "calculation_type": "rectangle_area",
            "dimensions": {"length": 10, "width": 5},
            "dimension_unit": "m",
            "unit": "m2",
        },
    )
    assert measurement_response.status_code == 201, measurement_response.text
    assert measurement_response.json()["result"] == "50.000000"

    saved_calculation = api_client.post(
        f"/api/v1/organizations/{organization_id}/calculations",
        headers=headers,
        json={
            "title": "Property floor area",
            "category": "geometry",
            "calculation_type": "rectangle_area",
            "dimensions": {"length": 10, "width": 5},
            "dimension_unit": "m",
            "property_id": property_id,
        },
    )
    assert saved_calculation.status_code == 201, saved_calculation.text
    assert saved_calculation.json()["project_id"] == project_id

    rate_analysis = api_client.post(
        f"/api/v1/organizations/{organization_id}/rate-analyses",
        headers=headers,
        json={
            "title": "Concrete rate",
            "item_description": "Providing and placing concrete",
            "unit": "m3",
            "resources": [{"resource_type": "material", "description": "Cement", "unit": "bag", "consumption": 8, "rate": 900}],
            "overhead_percent": 10,
            "profit_percent": 10,
            "tax_percent": 13,
            "project_id": project_id,
        },
    )
    assert rate_analysis.status_code == 201, rate_analysis.text

    inspection = api_client.post(
        f"/api/v1/organizations/{organization_id}/inspections",
        headers=headers,
        json={"property_id": property_id, "building_id": building_id, "inspection_date": "2026-12-21", "status": "completed", "overall_condition": "good"},
    )
    assert inspection.status_code == 201, inspection.text
    observation = api_client.post(
        f"/api/v1/inspections/{inspection.json()['id']}/observations",
        headers=headers,
        json={"component": "Beam", "defect_type": "Surface crack", "severity": "low", "description": "Minor non-structural surface crack"},
    )
    assert observation.status_code == 201, observation.text

    document = api_client.post(
        f"/api/v1/organizations/{organization_id}/documents",
        headers=headers,
        data={"project_id": str(project_id), "property_id": str(property_id), "document_type": "survey"},
        files={"file": ("survey.pdf", b"%PDF-1.4\nCivil Evaluator test document", "application/pdf")},
    )
    assert document.status_code == 201, document.text
    downloaded_document = api_client.get(
        f"/api/v1/documents/{document.json()['id']}/download-url", headers=headers
    )
    assert downloaded_document.status_code == 200
    assert downloaded_document.content.startswith(b"%PDF-")

    valuation = api_client.post(
        f"/api/v1/organizations/{organization_id}/properties/{property_id}/valuations",
        headers=headers,
        json={
            "valuation_date": "2026-12-21",
            "method": "Land and depreciated replacement cost",
            "land_rate": 5000,
            "land_rate_unit": "sqft",
            "building_rate": 2500,
            "building_rate_unit": "sqft",
            "annual_depreciation_percent": 1,
            "max_depreciation_percent": 50,
        },
    )
    assert valuation.status_code == 201, valuation.text

    report = api_client.post(
        f"/api/v1/organizations/{organization_id}/reports",
        headers=headers,
        json={"property_id": property_id, "valuation_record_id": valuation.json()["id"]},
    )
    assert report.status_code == 201, report.text
    generated_report = api_client.post(
        f"/api/v1/reports/{report.json()['id']}/generate", headers=headers
    )
    assert generated_report.status_code == 200, generated_report.text
    assert generated_report.json()["status"] == "generated"
    report_pdf = api_client.get(
        f"/api/v1/reports/{report.json()['id']}/download-url", headers=headers
    )
    assert report_pdf.status_code == 200
    assert report_pdf.content.startswith(b"%PDF-")

    issued = api_client.post(f"/api/v1/reports/{report.json()['id']}/issue", headers=headers)
    assert issued.status_code == 200, issued.text
    assert issued.json()["status"] == "issued"

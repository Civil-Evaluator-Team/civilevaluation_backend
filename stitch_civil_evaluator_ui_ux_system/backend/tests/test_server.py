from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "Welcome to Civil Evaluator Backend"


def test_firebase_auth_routes_are_exposed_without_manual_registration():
    paths = app.openapi()["paths"]
    assert "/api/v1/auth/me" in paths
    assert "/api/v1/auth/register" not in paths


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["message"] == "Server is running"


def test_test_api():
    response = client.get("/test")
    assert response.status_code == 200
    assert response.json()["message"] == "API is working successfully"


def test_calculation_and_rate_analysis_routes_are_registered():
    paths = app.openapi()["paths"]
    assert "/api/v1/measurements/calculate" in paths
    assert "/api/v1/organizations/{organization_id}/calculations" in paths
    assert "/api/v1/organizations/{organization_id}/rate-analyses" in paths

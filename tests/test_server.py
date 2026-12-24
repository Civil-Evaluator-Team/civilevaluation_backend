from fastapi.testclient import TestClient
from main import app

# Create a test client for our FastAPI application
client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    # Production serves the built React app at /; without a frontend build,
    # local backend-only tests retain the JSON health-style root response.
    if response.headers.get("content-type", "").startswith("text/html"):
        assert "<div id=\"root\"></div>" in response.text
    else:
        assert response.json()["status"] == "success"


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
    assert response.json()["status"] == "success"
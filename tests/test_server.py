from fastapi.testclient import TestClient
from main import app

# Create a test client for our FastAPI application
client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["message"] == "Server is running"


def test_test_api():
    response = client.get("/test")

    assert response.status_code == 200
    assert response.json()["status"] == "success"
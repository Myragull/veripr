from fastapi.testclient import TestClient

from app.main import app

# TestClient calls the app directly in memory, so no server has to be running.
client = TestClient(app)


def test_root_returns_name_and_status():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"name": "VeriPR API", "status": "running"}


def test_health_returns_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

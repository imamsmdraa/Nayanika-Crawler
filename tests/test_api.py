from fastapi.testclient import TestClient

from api.main import app


def test_health_endpoint() -> None:
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}


def test_dashboard_page_is_served() -> None:
    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "IndoWeb Hunter" in response.text


def test_dashboard_stats_endpoint() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/dashboard/stats")

    assert response.status_code == 200
    assert "total_urls" in response.json()

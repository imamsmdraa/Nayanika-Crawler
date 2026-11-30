from fastapi.testclient import TestClient

from api.main import app


def test_api_validation_rejects_empty_submission() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/urls",
            headers={"X-API-Key": "dev-crawler-key"},
            json={"crawler_id": "crawler-test", "urls": []},
        )
    assert response.status_code == 422


def test_api_authentication_is_required() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/urls",
            json={"crawler_id": "crawler-test", "urls": [{"url": "https://example.com"}]},
        )
    assert response.status_code == 401

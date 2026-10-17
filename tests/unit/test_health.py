from app.main import create_app
from fastapi.testclient import TestClient


def test_liveness_returns_ok() -> None:
    client = TestClient(create_app())
    response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers["X-Request-ID"]
    assert response.headers["X-Content-Type-Options"] == "nosniff"


def test_client_request_id_is_preserved_when_safe() -> None:
    client = TestClient(create_app())
    response = client.get("/health/live", headers={"X-Request-ID": "req-123"})
    assert response.headers["X-Request-ID"] == "req-123"
    assert response.json()["status"] == "ok"


def test_unsafe_request_id_is_replaced() -> None:
    client = TestClient(create_app())
    response = client.get("/health/live", headers={"X-Request-ID": "bad id\ninjected"})
    request_id = response.headers["X-Request-ID"]
    assert request_id != "bad id\ninjected"
    assert "\n" not in request_id

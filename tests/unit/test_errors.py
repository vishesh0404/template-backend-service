from app.core.config import Settings
from app.core.errors import register_exception_handlers
from app.core.middleware import RequestContextMiddleware
from app.main import create_app
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel


def test_validation_error_matches_contract_shape() -> None:
    app = FastAPI()
    app.add_middleware(RequestContextMiddleware)
    register_exception_handlers(app)

    class Payload(BaseModel):
        name: str

    @app.post("/probe")
    def probe(payload: Payload) -> dict[str, str]:
        return {"name": payload.name}

    response = TestClient(app).post("/probe", json={}, headers={"X-Request-ID": "corr-1"})
    body = response.json()
    assert response.status_code == 422
    assert body["error"]["code"] == "validation_error"
    assert body["error"]["message"]
    assert body["error"]["request_id"] == "corr-1"
    assert body["error"]["field_errors"][0]["field"] == "name"
    assert "traceback" not in response.text.lower()


def test_unexpected_error_hides_internal_details() -> None:
    app = FastAPI()
    app.add_middleware(RequestContextMiddleware)
    register_exception_handlers(app)

    @app.get("/boom")
    def boom() -> dict[str, str]:
        raise RuntimeError("password=super-secret syntax error near SELECT")

    response = TestClient(app, raise_server_exceptions=False).get("/boom")
    assert response.status_code == 500
    text = response.text
    assert "super-secret" not in text
    assert "SELECT" not in text
    assert response.json()["error"]["code"] == "internal_error"


def test_readiness_does_not_leak_database_url() -> None:
    settings = Settings(
        app_env="test",
        database_url="postgresql+psycopg://template:template@127.0.0.1:9/template",
        _env_file=None,
    )
    client = TestClient(create_app(settings))
    response = client.get("/health/ready")
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "dependency_unavailable"
    assert "postgresql" not in response.text.lower()
    assert "template:template" not in response.text

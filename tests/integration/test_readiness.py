import pytest
from app.core.config import get_settings
from app.main import create_app
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text


def test_readiness_succeeds_when_postgres_is_reachable() -> None:
    settings = get_settings()
    try:
        engine = create_engine(settings.database_url, connect_args={"connect_timeout": 2})
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception:
        pytest.skip("PostgreSQL is not reachable with DATABASE_URL")

    response = TestClient(create_app()).get("/health/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

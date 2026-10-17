import pytest
from app.core.config import Settings
from pydantic import ValidationError


def test_missing_database_url_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)  # type: ignore[call-arg]


def test_non_postgres_url_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(database_url="sqlite:///tmp.db", _env_file=None)


def test_production_rejects_wildcard_cors() -> None:
    settings = Settings(
        app_env="production",
        database_url="postgresql+psycopg://user:pass@localhost:5432/app",
        cors_origins="*",
        log_level="INFO",
        identity_provider="oidc",
        oidc_issuer="https://login.norden.example/realms/products",
        oidc_audience="template-backend-service",
        _env_file=None,
    )
    with pytest.raises(ValueError, match="CORS_ORIGINS"):
        settings.validate_runtime()


def test_production_rejects_unconfigured_identity() -> None:
    settings = Settings(
        app_env="production",
        database_url="postgresql+psycopg://user:pass@localhost:5432/app",
        cors_origins="https://app.example",
        log_level="INFO",
        identity_provider="unconfigured",
        _env_file=None,
    )
    with pytest.raises(ValueError, match="IDENTITY_PROVIDER"):
        settings.validate_runtime()

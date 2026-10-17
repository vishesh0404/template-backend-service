"""Validated runtime settings.

Required configuration is read from the environment. Missing or unsafe
production settings prevent the process from starting.
"""

from functools import lru_cache
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

AppEnv = Literal["local", "test", "staging", "production"]

_PLACEHOLDER_MARKERS = ("changeme", "placeholder", "example.invalid", "your-")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "template-backend-service"
    app_env: AppEnv = "local"
    log_level: str = "INFO"
    database_url: str
    cors_origins: str = ""
    api_v1_prefix: str = "/api/v1"
    expose_openapi: bool | None = None
    identity_provider: Literal["unconfigured", "oidc"] = "unconfigured"
    oidc_issuer: str = ""
    oidc_audience: str = ""

    @field_validator("database_url")
    @classmethod
    def database_url_must_be_postgres(cls, value: str) -> str:
        if not value.startswith("postgresql"):
            raise ValueError("DATABASE_URL must be a PostgreSQL URL")
        return value

    @field_validator("log_level")
    @classmethod
    def normalize_log_level(cls, value: str) -> str:
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        normalized = value.upper()
        if normalized not in allowed:
            raise ValueError(f"LOG_LEVEL must be one of {sorted(allowed)}")
        return normalized

    @field_validator("api_v1_prefix")
    @classmethod
    def prefix_must_be_versioned(cls, value: str) -> str:
        if not value.startswith("/api/v"):
            raise ValueError("API_V1_PREFIX must be a versioned path such as /api/v1")
        return value.rstrip("/") or "/api/v1"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def openapi_enabled(self) -> bool:
        if self.expose_openapi is not None:
            return self.expose_openapi
        return self.app_env != "production"

    def validate_runtime(self) -> None:
        """Fail closed before serving production traffic with unsafe settings."""
        if self.app_env != "production":
            return
        if self.log_level == "DEBUG":
            raise ValueError("LOG_LEVEL=DEBUG is not allowed when APP_ENV=production")
        origins = self.cors_origin_list
        if not origins or "*" in origins:
            raise ValueError("CORS_ORIGINS must be an explicit allowlist when APP_ENV=production")
        if self.identity_provider != "oidc" or not self.oidc_issuer or not self.oidc_audience:
            raise ValueError(
                "Production startup requires IDENTITY_PROVIDER=oidc plus "
                "OIDC_ISSUER and OIDC_AUDIENCE. Protected routes still fail closed "
                "until a product registers a real token validator."
            )
        combined = f"{self.oidc_issuer} {self.oidc_audience}".lower()
        if any(marker in combined for marker in _PLACEHOLDER_MARKERS):
            raise ValueError("OIDC settings still contain placeholder values")


@lru_cache
def get_settings() -> Settings:
    settings = Settings()  # type: ignore[call-arg]
    settings.validate_runtime()
    return settings


def reset_settings_cache() -> None:
    get_settings.cache_clear()

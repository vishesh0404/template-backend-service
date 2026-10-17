"""Application factory."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import build_api_router
from app.core.auth import reset_token_validator
from app.core.config import Settings, get_settings
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging
from app.core.middleware import RequestContextMiddleware
from app.db.session import build_session_factory


def create_app(settings: Settings | None = None) -> FastAPI:
    resolved = settings or get_settings()
    resolved.validate_runtime()
    reset_token_validator()
    configure_logging(resolved.log_level)

    app = FastAPI(
        title=resolved.app_name,
        version="0.1.0",
        openapi_url="/openapi.json" if resolved.openapi_enabled else None,
        docs_url="/docs" if resolved.openapi_enabled else None,
        redoc_url=None,
    )
    if resolved.cors_origin_list:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=resolved.cors_origin_list,
            allow_credentials=False,
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
            allow_headers=["Authorization", "Content-Type", "X-Request-ID", "X-Tenant-ID"],
        )
    app.add_middleware(RequestContextMiddleware)
    register_exception_handlers(app)
    factory = build_session_factory(resolved)
    app.include_router(build_api_router(resolved, factory))
    app.state.settings = resolved
    return app


app = create_app()

"""Process and dependency probes. These routes are intentionally unversioned."""

from fastapi import Response
from pydantic import BaseModel
from sqlalchemy.orm import Session, sessionmaker

from app.core.errors import AppError
from app.services.readiness import database_ready


class LiveResponse(BaseModel):
    status: str


class ReadyResponse(BaseModel):
    status: str


def live() -> LiveResponse:
    return LiveResponse(status="ok")


def ready(response: Response, session_factory: sessionmaker[Session]) -> ReadyResponse:
    if not database_ready(session_factory):
        response.status_code = 503
        raise AppError(
            code="dependency_unavailable",
            message="A required dependency is unavailable",
            status_code=503,
        )
    return ReadyResponse(status="ok")

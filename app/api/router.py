"""HTTP routes shipped with the template. No business resources."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel
from sqlalchemy.orm import Session, sessionmaker

from app.api.health import live, ready
from app.core.auth import Principal, require_principal, require_tenant
from app.core.config import Settings


class ServiceInfo(BaseModel):
    name: str
    api_version: str


class SessionView(BaseModel):
    subject: str
    tenant_count: int


PrincipalDep = Annotated[Principal, Depends(require_principal)]


def build_api_router(settings: Settings, session_factory: sessionmaker[Session]) -> APIRouter:
    router = APIRouter()

    @router.get("/health/live")
    def liveness() -> dict[str, str]:
        return live().model_dump()

    @router.get("/health/ready")
    def readiness(response: Response) -> dict[str, str]:
        return ready(response, session_factory).model_dump()

    api = APIRouter(prefix=settings.api_v1_prefix)

    @api.get("/info", response_model=ServiceInfo)
    def info() -> ServiceInfo:
        return ServiceInfo(name=settings.app_name, api_version="v1")

    @api.get("/session", response_model=SessionView)
    def session_view(principal: PrincipalDep) -> SessionView:
        return SessionView(subject=principal.subject, tenant_count=len(principal.tenant_ids))

    @api.get("/tenant")
    def tenant_view(request: Request, principal: PrincipalDep) -> dict[str, str]:
        return {"tenant_id": require_tenant(request, principal)}

    router.include_router(api)
    return router

"""Identity integration boundary.

This module does not authenticate users. Products must register a validator
that checks an OIDC access token and then loads tenant membership from the
product's own authorization data. Until that exists, every protected
dependency fails closed.
"""

from dataclasses import dataclass

from fastapi import Request

from app.core.errors import AppError


@dataclass(frozen=True)
class Principal:
    subject: str
    tenant_ids: frozenset[str]


class TokenValidator:
    """Replace this class in a product repository. Do not trust client claims here."""

    def validate(self, authorization_header: str | None) -> Principal:
        del authorization_header
        raise AppError(
            code="authentication_not_configured",
            message="Authentication is not configured for this service",
            status_code=401,
        )


_validator = TokenValidator()


def set_token_validator(validator: TokenValidator) -> None:
    global _validator
    _validator = validator


def reset_token_validator() -> None:
    global _validator
    _validator = TokenValidator()


def require_principal(request: Request) -> Principal:
    """Authenticate the caller.

    ``X-Tenant-ID`` is intentionally unread. Tenant selection happens only in
    ``require_tenant`` after a validator has produced a principal.
    """
    authorization = request.headers.get("authorization")
    return _validator.validate(authorization)


def require_tenant(request: Request, principal: Principal) -> str:
    """Return the tenant id only when the authenticated principal is a member."""
    requested = request.headers.get("x-tenant-id")
    if not requested or requested not in principal.tenant_ids:
        raise AppError(
            code="tenant_access_denied",
            message="Tenant access was denied",
            status_code=403,
        )
    return requested

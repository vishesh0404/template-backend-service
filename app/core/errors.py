"""Error responses aligned with platform-contracts error-response.schema.json."""

from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as StarletteHTTPException


class FieldError(BaseModel):
    field: str
    code: str
    message: str


class ErrorBody(BaseModel):
    code: str
    message: str
    request_id: str
    field_errors: list[FieldError] | None = None
    details: dict[str, str] | None = None


class ErrorResponse(BaseModel):
    error: ErrorBody = Field(description="Stable client-facing error envelope")


class AppError(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        status_code: int,
        field_errors: list[FieldError] | None = None,
        details: dict[str, str] | None = None,
    ) -> None:
        self.code = code
        self.message = message
        self.status_code = status_code
        self.field_errors = field_errors
        self.details = details
        super().__init__(message)


def request_id_from(request: Request) -> str:
    request_id = getattr(request.state, "request_id", None)
    if isinstance(request_id, str) and request_id:
        return request_id
    return "unknown"


def error_payload(request: Request, error: AppError) -> dict[str, Any]:
    body = ErrorBody(
        code=error.code,
        message=error.message,
        request_id=request_id_from(request),
        field_errors=error.field_errors,
        details=error.details,
    )
    return ErrorResponse(error=body).model_dump(exclude_none=True)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=error_payload(request, exc),
            headers={"X-Request-ID": request_id_from(request)},
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation(request: Request, exc: RequestValidationError) -> JSONResponse:
        field_errors: list[FieldError] = []
        for item in exc.errors():
            location = [str(part) for part in item.get("loc", []) if part != "body"]
            field_errors.append(
                FieldError(
                    field=".".join(location) or "body",
                    code=str(item.get("type", "invalid")),
                    message=str(item.get("msg", "Invalid value")),
                )
            )
        error = AppError(
            code="validation_error",
            message="Request validation failed",
            status_code=422,
            field_errors=field_errors,
        )
        return JSONResponse(
            status_code=422,
            content=error_payload(request, error),
            headers={"X-Request-ID": request_id_from(request)},
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        code = "not_found" if exc.status_code == 404 else "http_error"
        error = AppError(code=code, message=str(exc.detail), status_code=exc.status_code)
        return JSONResponse(
            status_code=exc.status_code,
            content=error_payload(request, error),
            headers={"X-Request-ID": request_id_from(request)},
        )

    @app.exception_handler(Exception)
    async def handle_unexpected(request: Request, exc: Exception) -> JSONResponse:
        del exc
        error = AppError(
            code="internal_error",
            message="The request could not be completed",
            status_code=500,
        )
        return JSONResponse(
            status_code=500,
            content=error_payload(request, error),
            headers={"X-Request-ID": request_id_from(request)},
        )

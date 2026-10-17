"""JSON logs for local development and deployed services."""

import json
import logging
import sys
from datetime import UTC, datetime
from typing import Any

_REDACTED = "***"
_SENSITIVE_KEYS = {
    "authorization",
    "cookie",
    "database_url",
    "password",
    "secret",
    "token",
}


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        request_id = getattr(record, "request_id", None)
        if request_id:
            payload["request_id"] = request_id
        for key, value in getattr(record, "fields", {}).items():
            payload[key] = _REDACTED if key.lower() in _SENSITIVE_KEYS else value
        if record.exc_info:
            payload["error_type"] = record.exc_info[0].__name__ if record.exc_info[0] else "error"
        return json.dumps(payload, default=str)


def configure_logging(level: str) -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level)
    # Avoid access logs that may echo query strings containing sensitive data.
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)


def audit_log(event: str, **fields: object) -> None:
    """Record a sensitive operation without secrets or raw credentials."""
    logging.getLogger("audit").info(event, extra={"fields": fields})

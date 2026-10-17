import json
import logging

from app.core.logging import JsonFormatter, audit_log


def test_audit_log_redacts_sensitive_fields(caplog: object) -> None:
    del caplog
    logger = logging.getLogger("audit")
    logger.handlers.clear()
    logger.setLevel(logging.INFO)
    stream: list[str] = []

    class ListHandler(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            stream.append(JsonFormatter().format(record))

    logger.addHandler(ListHandler())
    audit_log("invite.created", actor="user-1", token="raw-token", password="hunter2")
    payload = json.loads(stream[0])
    assert payload["message"] == "invite.created"
    assert payload["token"] == "***"
    assert payload["password"] == "***"
    assert payload["actor"] == "user-1"

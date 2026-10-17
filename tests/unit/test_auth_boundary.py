from app.core.auth import Principal, TokenValidator, set_token_validator
from app.main import create_app
from fastapi.testclient import TestClient


def test_session_fails_closed_without_a_validator() -> None:
    client = TestClient(create_app())
    response = client.get(
        "/api/v1/session",
        headers={"X-Tenant-ID": "tenant-from-client", "Authorization": "Bearer forged"},
    )
    assert response.status_code == 401
    body = response.json()["error"]
    assert body["code"] == "authentication_not_configured"
    assert "tenant-from-client" not in response.text


def test_cross_tenant_header_is_denied() -> None:
    class MemberOfA(TokenValidator):
        def validate(self, authorization_header: str | None) -> Principal:
            del authorization_header
            return Principal(subject="user-1", tenant_ids=frozenset({"tenant-a"}))

    app_client = TestClient(create_app())
    set_token_validator(MemberOfA())
    denied = app_client.get("/api/v1/tenant", headers={"X-Tenant-ID": "tenant-b"})
    assert denied.status_code == 403
    assert denied.json()["error"]["code"] == "tenant_access_denied"
    assert "tenant-b" not in denied.text

    allowed = app_client.get("/api/v1/tenant", headers={"X-Tenant-ID": "tenant-a"})
    assert allowed.status_code == 200
    assert allowed.json() == {"tenant_id": "tenant-a"}


def test_service_info_is_public() -> None:
    client = TestClient(create_app())
    response = client.get("/api/v1/info")
    assert response.status_code == 200
    assert response.json()["api_version"] == "v1"

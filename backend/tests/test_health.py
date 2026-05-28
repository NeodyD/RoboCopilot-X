"""Smoke test for the health endpoint."""

from fastapi.testclient import TestClient

from robocopilot.main import create_app


def test_health_ok() -> None:
    client = TestClient(create_app())
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200  # noqa: PLR2004
    body = resp.json()
    assert body["status"] == "ok"
    assert body["version"]
    assert body["llm_provider"]

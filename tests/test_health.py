"""API 健康檢查煙霧測試。"""

from fastapi.testclient import TestClient

from disaster_signal_kit.api.main import app


def test_health_returns_ok() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "version" in body

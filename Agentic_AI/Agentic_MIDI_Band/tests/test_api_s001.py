from fastapi.testclient import TestClient

from app.main import app


def test_r001_root_serves_tracker_page() -> None:
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    assert "PLAY" in response.text
    assert "STOP" in response.text
    assert "step-grid" in response.text


def test_r008_config_exposes_auto_jam_cap_without_secrets() -> None:
    client = TestClient(app)
    response = client.get("/api/config")
    assert response.status_code == 200
    body = response.json()
    assert isinstance(body["auto_jam_cap"], int)
    assert body["auto_jam_cap"] >= 1
    assert "GEMINI_API_KEY" not in response.text

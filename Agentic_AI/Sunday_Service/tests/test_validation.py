from fastapi.testclient import TestClient
import pytest

from app.main import app, get_agent_adapter
from tests.conftest import FakeGeminiAdapter

client = TestClient(app)


def test_r001_valid_subject_starts_service_stream() -> None:
    app.dependency_overrides[get_agent_adapter] = FakeGeminiAdapter
    try:
        response = client.get(
            "/api/service/stream",
            params={"subject": "  Walking by faith in hard seasons  ", "mock_tts": "true"},
        )
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    events = [line.removeprefix("event: ") for line in response.text.splitlines() if line.startswith("event: ")]
    assert events.count("preacher_movement") == 7
    assert events.count("congregation_feedback") == 7
    assert events[0] == "service_started" and events[-1] == "service_ended"
    assert '"subject": "Walking by faith in hard seasons"' in response.text


@pytest.mark.parametrize("subject", ["", "   ", "x" * 101])
def test_r001_invalid_subject_returns_validation_error(subject: str) -> None:
    response = client.get("/api/service/stream", params={"subject": subject, "mock_tts": "true"})
    assert response.status_code == 422
    assert response.json()["detail"]


def test_r010_mock_tts_reports_zero_audio_tokens_and_serves_toggle() -> None:
    page = client.get("/")
    assert page.status_code == 200
    assert 'id="mock-tts-toggle"' in page.text
    assert "/static/images/sunday_service.jpg" in page.text
    assert client.get("/static/images/sunday_service.jpg").status_code == 200
    assert client.get("/static/audio/solemn_stab.mp3").status_code == 200
    app.dependency_overrides[get_agent_adapter] = FakeGeminiAdapter
    try:
        stream = client.get("/api/service/stream", params={"subject": "Faith", "mock_tts": "true"})
    finally:
        app.dependency_overrides.clear()
    assert stream.status_code == 200
    assert '"tts_audio_tokens": 0' in stream.text

from fastapi.testclient import TestClient
import pytest

from app.main import app, get_agent_adapter

client = TestClient(app)


class _StubGeminiAdapter:
    def generate_seed(self, subject: str) -> tuple[dict, int]:
        return {"mood": "expectant", "secret_reason": "Quiet week.", "starting_heat": 5}, 10

    def generate_preacher_movement(self, subject, movement, prior_movements, last_feedback, closing_mode):
        return {"vocal_direction": "Warm", "spoken_text": f"Movement {movement} on {subject}."}, 20, 0

    def evaluate_movement(self, subject, seed, movement, preacher_movement, current_heat):
        return {
            "implicit_cues": ["NODDING_SLOWLY"],
            "explicit_call": "Amen!",
            "callout_voice": "female",
            "substance_score": 3,
            "resonance_score": 3,
            "internal_thought": "Steady.",
        }, 15, 2

    def generate_closing_summary(self, subject, seed, outcome, turn_scores):
        return {"summary": "The room responded."}, 10


def test_r001_valid_subject_starts_service_stream() -> None:
    app.dependency_overrides[get_agent_adapter] = _StubGeminiAdapter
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
    assert client.get("/static/audio/solemn_bed.mp3").status_code == 200
    app.dependency_overrides[get_agent_adapter] = _StubGeminiAdapter
    try:
        stream = client.get("/api/service/stream", params={"subject": "Faith", "mock_tts": "true"})
    finally:
        app.dependency_overrides.clear()
    assert stream.status_code == 200
    assert '"tts_audio_tokens": 0' in stream.text

import base64
from types import SimpleNamespace

from fastapi.testclient import TestClient
import pytest

from app import gemini_agents
from app.gemini_agents import GeminiAgentAdapter
from app.main import app
from app.models import ServiceInput
from app.orchestrator import run_service
from tests.conftest import FAKE_WAV, FakeGeminiAdapter

TTS_CALLOUTS = {1: ("Amen!", "female"), 2: ("Preach!", "male")}


def test_r009_r011_live_tts_synthesizes_preacher_and_dual_voice_callouts_with_telemetry() -> None:
    adapter = FakeGeminiAdapter(cues=["solemn_stab"], callouts=TTS_CALLOUTS)
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=False), adapter))
    preacher = [p for name, p in events if name == "preacher_movement"]
    feedback = [p for name, p in events if name == "congregation_feedback"]
    assert [v for _, v, _ in adapter.tts_calls] == ["preacher", "female", "preacher", "male"] + ["preacher"] * 5
    assert all(d == "Warm" for _, v, d in adapter.tts_calls if v == "preacher")
    assert all(base64.b64decode(p["audio_wav_b64"]) == FAKE_WAV and "audio_error" not in p for p in preacher)
    assert all(base64.b64decode(p["audio_wav_b64"]) == FAKE_WAV for p in feedback[:2])
    assert all("audio_wav_b64" not in p for p in feedback[2:])
    telemetry = events[-3][1]
    assert telemetry == {"llm_tokens": 265, "tool_calls": 10, "tts_audio_tokens": 360}


@pytest.mark.parametrize("fail_voice", ["preacher", "male"])
def test_r009_tts_failure_emits_audio_error_and_preserves_text_fallback(fail_voice: str) -> None:
    adapter = FakeGeminiAdapter(cues=["solemn_stab"], callouts=TTS_CALLOUTS, fail_voice=fail_voice)
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=False), adapter))
    target_event = "preacher_movement" if fail_voice == "preacher" else "congregation_feedback"
    errored = [p for name, p in events if name == target_event and "audio_error" in p]
    assert errored and all("audio_wav_b64" not in p for p in errored)
    assert all(p.get("spoken_text") or p.get("explicit_call") for p in errored)
    assert events[-1] == ("service_ended", {"outcome": "completed"})


def test_r010_r011_mock_tts_keeps_zero_audio_tokens_and_renders_telemetry_panel() -> None:
    page = TestClient(app).get("/")
    assert page.status_code == 200
    for elem_id in ("telemetry-panel", "llm-tokens-value", "tool-calls-value", "tts-tokens-value"):
        assert f'id="{elem_id}"' in page.text
    adapter = FakeGeminiAdapter(cues=["solemn_stab"], callouts=TTS_CALLOUTS)
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=True), adapter))
    assert adapter.tts_calls == []
    assert all("audio_wav_b64" not in p for _, p in events)
    assert events[-3][1] == {"llm_tokens": 265, "tool_calls": 10, "tts_audio_tokens": 0}


def test_r009_stage_notes_and_vocal_direction_excluded_from_tts(monkeypatch: pytest.MonkeyPatch) -> None:
    gemini_agents._next_tts_slot_at = 0.0
    adapter = FakeGeminiAdapter(
        cues=["solemn_stab"],
        callouts=TTS_CALLOUTS,
        spoken_text="(Breathless) Church, walk by faith! *pauses* [organ] <whispers> Trust Him.",
    )
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=False), adapter))
    preacher = [p for name, p in events if name == "preacher_movement"]
    assert preacher[0]["spoken_text"] == "Church, walk by faith! Trust Him."
    assert adapter.tts_calls[0][0] == "Church, walk by faith! Trust Him."

    captured: list[str] = []

    def fake_generate_content(*, model, contents, config):
        captured.append(contents)
        part = SimpleNamespace(inline_data=SimpleNamespace(data=FAKE_WAV))
        usage = SimpleNamespace(candidates_tokens_details=[], candidates_token_count=40)
        return SimpleNamespace(candidates=[SimpleNamespace(content=SimpleNamespace(parts=[part]))], usage_metadata=usage)

    gemini = GeminiAgentAdapter()
    monkeypatch.setattr(gemini, "_get_client", lambda: SimpleNamespace(models=SimpleNamespace(generate_content=fake_generate_content)))
    wav, tokens = gemini.synthesize_speech("(Softly) Church, walk by faith! <pause> Trust Him.", "preacher", "Breathless, urgent")
    assert wav == FAKE_WAV and tokens == 40
    assert captured == ["Church, walk by faith! Trust Him."]


def test_r009_tts_retries_on_429_rate_limit_and_does_not_retry_other_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    gemini_agents._next_tts_slot_at = 0.0
    sleeps: list[float] = []
    monkeypatch.setattr(gemini_agents.time, "monotonic", lambda: 100.0)
    monkeypatch.setattr(gemini_agents.time, "sleep", sleeps.append)

    calls = 0

    def flaky_generate_content(*, model, contents, config):
        nonlocal calls
        calls += 1
        if calls <= 2:
            raise RuntimeError("429 RESOURCE_EXHAUSTED. Please retry in 243.96236ms.")
        part = SimpleNamespace(inline_data=SimpleNamespace(data=FAKE_WAV))
        usage = SimpleNamespace(candidates_tokens_details=[], candidates_token_count=40)
        return SimpleNamespace(candidates=[SimpleNamespace(content=SimpleNamespace(parts=[part]))], usage_metadata=usage)

    gemini = GeminiAgentAdapter()
    monkeypatch.setattr(gemini, "_get_client", lambda: SimpleNamespace(models=SimpleNamespace(generate_content=flaky_generate_content)))
    wav, tokens = gemini.synthesize_speech("Amen!", "female")
    assert wav == FAKE_WAV and tokens == 40 and calls == 3
    assert sleeps == [2.0, 6.5]

    sleeps.clear()
    wav2, _ = gemini.synthesize_speech("Preach!", "male")
    assert wav2 == FAKE_WAV
    assert sleeps == [pytest.approx(gemini_agents.TTS_MIN_INTERVAL_SECONDS)]

    sleeps.clear()
    gemini_agents._next_tts_slot_at = 0.0
    monkeypatch.setattr(
        gemini,
        "_get_client",
        lambda: SimpleNamespace(models=SimpleNamespace(generate_content=lambda **_: (_ for _ in ()).throw(RuntimeError("Blocked by safety filter")))),
    )
    with pytest.raises(RuntimeError, match="Blocked by safety filter"):
        gemini.synthesize_speech("Amen!", "female")
    assert sleeps == []

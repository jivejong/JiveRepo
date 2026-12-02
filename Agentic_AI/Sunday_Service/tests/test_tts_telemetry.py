import base64

from fastapi.testclient import TestClient
import pytest

from app.main import app
from app.models import ServiceInput
from app.orchestrator import run_service

FAKE_WAV = b"RIFFtestWAVE"


class _TtsAdapter:
    def __init__(self, fail_voice: str | None = None, spoken_text: str | None = None) -> None:
        self.fail_voice = fail_voice
        self.spoken_text = spoken_text
        self.tts_calls: list[tuple[str, str, str]] = []

    def generate_seed(self, subject: str) -> tuple[dict, int]:
        return {"mood": "expectant", "secret_reason": "Quiet week.", "starting_heat": 5}, 10

    def generate_preacher_movement(self, subject, movement, prior_movements, last_feedback, closing_mode):
        cue = "solemn_bed" if movement == 1 else "none"
        text = self.spoken_text or f"Movement {movement} on {subject}."
        return {"vocal_direction": "Warm", "spoken_text": text, "organ_cue": cue}, 20, int(cue != "none")

    def evaluate_movement(self, subject, seed, movement, preacher_movement, current_heat):
        callouts = {1: ("Amen!", "female"), 2: ("Preach!", "male")}
        if movement in callouts:
            call, voice = callouts[movement]
            return {"implicit_cues": ["HANDS_RAISED"], "explicit_call": call, "callout_voice": voice, "substance_score": 3, "resonance_score": 3, "internal_thought": "Moved."}, 15, 2
        return {"implicit_cues": ["NODDING_SLOWLY"], "substance_score": 3, "resonance_score": 3, "internal_thought": "Steady."}, 15, 1

    def generate_closing_summary(self, subject, seed, outcome, turn_scores):
        return {"summary": "Concluded warmly."}, 10

    def synthesize_speech(self, text: str, voice: str, vocal_direction: str = "") -> tuple[bytes, int]:
        self.tts_calls.append((text, voice, vocal_direction))
        if self.fail_voice == voice:
            raise RuntimeError("Blocked by safety filter")
        return FAKE_WAV, 40


def test_r009_r011_live_tts_synthesizes_preacher_and_dual_voice_callouts_with_telemetry() -> None:
    adapter = _TtsAdapter()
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
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=False), _TtsAdapter(fail_voice=fail_voice)))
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
    adapter = _TtsAdapter()
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=True), adapter))
    assert adapter.tts_calls == []
    assert all("audio_wav_b64" not in p for _, p in events)
    assert events[-3][1] == {"llm_tokens": 265, "tool_calls": 10, "tts_audio_tokens": 0}


def test_r009_stage_notes_stripped_from_spoken_output_and_tts() -> None:
    adapter = _TtsAdapter(spoken_text="(Breathless, speaking softly.) Church, walk by faith! *pauses* [organ] Trust Him.")
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=False), adapter))
    preacher = [p for name, p in events if name == "preacher_movement"]
    assert preacher[0]["spoken_text"] == "Church, walk by faith! Trust Him."
    assert adapter.tts_calls[0][0] == "Church, walk by faith! Trust Him."

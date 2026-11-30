"""Acceptance tests for S-006: R-007, R-008, R-011, R-015."""

import base64
import json
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app import main, orchestrator, tts
from app.models import (
    HeatIndexOutput,
    JudgeVerdictOutput,
    ModeratorIntroOutput,
    VerseOutput,
)


class _FakeGeminiClient:
    def __init__(self) -> None:
        self.models = self

    def generate_content(self, **kwargs):
        config = kwargs.get("config")
        schema = getattr(config, "response_schema", None) if config else None
        usage = SimpleNamespace(prompt_token_count=10, candidates_token_count=10)
        if schema is ModeratorIntroOutput:
            return SimpleNamespace(text=json.dumps({"text": "Welcome to live mic!", "first_mc": "East Coast"}), usage_metadata=usage)
        if schema is VerseOutput:
            bars = [f"Bar {i} about live mic" for i in range(1, 9)]
            return SimpleNamespace(text=json.dumps({"bars": bars}), usage_metadata=usage)
        if schema is HeatIndexOutput:
            return SimpleNamespace(text=json.dumps({"heat_index": 5}), usage_metadata=usage)
        if schema is JudgeVerdictOutput:
            return SimpleNamespace(text=json.dumps({"winner": "East Coast", "east_coast_score": 90, "west_coast_score": 84, "rationale": "Clean win."}), usage_metadata=usage)
        return SimpleNamespace(text="{}", usage_metadata=usage)


def _run_battle(monkeypatch, mock_tts: bool, empty_audio: bool = False, raise_err: bool = False):
    calls = []

    class _FakeTtsClient:
        def __init__(self):
            self.models = self

        def generate_content(self, **kwargs):
            calls.append(kwargs.get("model"))
            if raise_err:
                raise RuntimeError("upstream down")
            if empty_audio:
                return SimpleNamespace(candidates=[])
            part = SimpleNamespace(
                inline_data=SimpleNamespace(mime_type="audio/wav", data=b"RIFF_FAKE_WAV")
            )
            return SimpleNamespace(
                candidates=[SimpleNamespace(content=SimpleNamespace(parts=[part]))],
                usage_metadata=SimpleNamespace(candidates_token_count=120),
            )

    monkeypatch.setattr(tts, "_tts_client", _FakeTtsClient())
    monkeypatch.setattr(main, "_genai_client", _FakeGeminiClient())
    monkeypatch.setattr(orchestrator, "MOCK_BAR_DELAY_SECONDS", 0)
    client = TestClient(main.app)
    sid = client.post("/api/battle/start", json={"subject": "live mic", "mock_tts": mock_tts}).json()["session_id"]
    raw = client.get(f"/api/battle/{sid}/events").text
    events = [
        (b.splitlines()[0].removeprefix("event: "), json.loads(b.splitlines()[1].removeprefix("data: ")))
        for b in raw.strip().split("\n\n")
    ]
    return events, calls


def test_r007_r011_live_tts_delivers_base64_wav_and_counts_tokens(monkeypatch) -> None:
    events, calls = _run_battle(monkeypatch, mock_tts=False)
    assert len(calls) == 8  # 1 intro + 6 verses + 1 judge verdict
    verse_audio = [d for n, d in events if n == "verse_audio"]
    assert len(verse_audio) == 6
    assert verse_audio[0]["mime_type"] == "audio/wav"
    assert base64.b64decode(verse_audio[0]["audio_b64"]) == b"RIFF_FAKE_WAV"
    last_tel = [d for n, d in events if n == "telemetry_update"][-1]
    assert last_tel["tts_credits"] > 0


@pytest.mark.parametrize("empty_audio,raise_err", [(True, False), (False, True)])
def test_r007_tts_failure_emits_error_and_renders_text(monkeypatch, empty_audio: bool, raise_err: bool) -> None:
    events, _calls = _run_battle(monkeypatch, mock_tts=False, empty_audio=empty_audio, raise_err=raise_err)
    assert any(n == "tts_error" and "TTS" in d["message"] for n, d in events)
    assert len([d for n, d in events if n == "verse_complete"]) == 6


def test_r008_r011_mock_tts_skips_gemini_tts_and_keeps_zero_credits(monkeypatch) -> None:
    events, calls = _run_battle(monkeypatch, mock_tts=True)
    assert calls == []
    last_tel = [d for n, d in events if n == "telemetry_update"][-1]
    assert last_tel["tts_credits"] == 0

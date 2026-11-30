"""Acceptance tests for S-002: R-001, R-002, R-003, R-008."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app import main, orchestrator
from app.models import HeatIndexOutput, JudgeVerdictOutput, ModeratorIntroOutput


class _FakeGeminiClient:
    def __init__(self) -> None:
        self.models = self

    def generate_content(self, **kwargs):
        config = kwargs.get("config")
        schema = getattr(config, "response_schema", None) if config else None
        if schema is HeatIndexOutput:
            return SimpleNamespace(text=json.dumps({"heat_index": 5}))
        if schema is ModeratorIntroOutput:
            return SimpleNamespace(text=json.dumps({"text": "Welcome to East vs West pizza!", "first_mc": "East Coast"}))
        if schema is JudgeVerdictOutput:
            return SimpleNamespace(text=json.dumps({"winner": "East Coast", "east_coast_score": 88, "west_coast_score": 82, "rationale": "Sharp delivery."}))
        bars = [f"Bar {i} about East vs West pizza on the mic" for i in range(1, 9)]
        return SimpleNamespace(text=json.dumps({"bars": bars}))


def _parse_sse(raw_text: str) -> list[tuple[str, dict]]:
    events = []
    for block in raw_text.strip().split("\n\n"):
        lines = block.splitlines()
        event_name = lines[0].removeprefix("event: ")
        payload = json.loads(lines[1].removeprefix("data: "))
        events.append((event_name, payload))
    return events


def test_r001_valid_subject_starts_battle() -> None:
    client = TestClient(main.app)
    res = client.post("/api/battle/start", json={"subject": "  East vs West pizza  ", "mock_tts": True})
    assert res.status_code == 200
    body = res.json()
    assert body["subject"] == "East vs West pizza"
    assert body["session_id"]


@pytest.mark.parametrize("subject", ["", "   ", "a" * 101])
def test_r001_invalid_subject_rejected(subject: str) -> None:
    client = TestClient(main.app)
    res = client.post("/api/battle/start", json={"subject": subject, "mock_tts": True})
    assert res.status_code == 422
    assert res.json()["error"]


def test_r002_r003_r008_mock_battle_streams_six_alternating_verses(monkeypatch) -> None:
    monkeypatch.setattr(main, "_genai_client", _FakeGeminiClient())
    monkeypatch.setattr(orchestrator, "MOCK_BAR_DELAY_SECONDS", 0)
    client = TestClient(main.app)

    start = client.post("/api/battle/start", json={"subject": "East vs West pizza", "mock_tts": True})
    session_id = start.json()["session_id"]

    stream = client.get(f"/api/battle/{session_id}/events")
    assert stream.status_code == 200
    events = _parse_sse(stream.text)

    verses = [data for name, data in events if name == "verse_complete"]
    assert len(verses) == 6
    assert [v["mc"] for v in verses] == ["East Coast", "West Coast"] * 3
    assert all(len(v["bars"]) == 8 and any("pizza" in b.lower() for b in v["bars"]) for v in verses)

    complete = [data for name, data in events if name == "battle_complete"][0]
    assert complete["tts_credits"] == 0


def test_r008_ui_locks_mock_tts_toggle_during_battle() -> None:
    js = (Path(__file__).resolve().parent.parent / "static" / "app.js").read_text(encoding="utf-8")
    assert "mockTtsToggle.disabled = locked" in js
    assert "setBattleLocked(true)" in js

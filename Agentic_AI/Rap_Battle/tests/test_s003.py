"""Acceptance tests for S-003: R-004, R-005, R-006."""

import json
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app import main, orchestrator
from app.models import HeatIndexOutput, ModeratorIntroOutput, VerseOutput


class _FakeHeatGeminiClient:
    def __init__(self, heat_values: list[object]) -> None:
        self.models = self
        self._heats = iter(heat_values)

    def generate_content(self, **kwargs):
        config = kwargs.get("config")
        schema = getattr(config, "response_schema", None) if config else None
        if schema is ModeratorIntroOutput:
            return SimpleNamespace(text=json.dumps({"text": "Welcome to pizza!", "first_mc": "East Coast"}))
        if schema is VerseOutput:
            bars = [f"Bar {i} about pizza" for i in range(1, 9)]
            return SimpleNamespace(text=json.dumps({"bars": bars}))
        if schema is HeatIndexOutput:
            return SimpleNamespace(text=json.dumps({"heat_index": next(self._heats)}))
        return SimpleNamespace(text="Security cut the mic!")


def _run_battle(monkeypatch, heat_values: list[object]) -> list[tuple[str, dict]]:
    monkeypatch.setattr(main, "_genai_client", _FakeHeatGeminiClient(heat_values))
    monkeypatch.setattr(orchestrator, "MOCK_BAR_DELAY_SECONDS", 0)
    client = TestClient(main.app)
    sid = client.post("/api/battle/start", json={"subject": "pizza", "mock_tts": True}).json()["session_id"]
    raw = client.get(f"/api/battle/{sid}/events").text
    events = []
    for block in raw.strip().split("\n\n"):
        lines = block.splitlines()
        events.append((lines[0].removeprefix("event: "), json.loads(lines[1].removeprefix("data: "))))
    return events


@pytest.mark.parametrize("bad_heat", [0, 11, 8.5, "hot", True])
def test_r004_invalid_heat_index_emits_error(monkeypatch, bad_heat) -> None:
    events = _run_battle(monkeypatch, [bad_heat])
    assert any(name == "error" and "Heat Index" in data["message"] for name, data in events)
    assert not any(name == "heat_update" for name, _ in events)


@pytest.mark.parametrize("safe_heat", [1, 7])
def test_r004_r005_safe_heat_completes_without_interrupt(monkeypatch, safe_heat: int) -> None:
    events = _run_battle(monkeypatch, [safe_heat] * 6)
    heats = [data for name, data in events if name == "heat_update"]
    assert len(heats) == 6
    assert all(h["heat_index"] == safe_heat for h in heats)
    assert not any(name == "security_interrupt" for name, _ in events)


@pytest.mark.parametrize("hot_heat", [8, 9, 10])
def test_r005_r006_east_coast_hot_verse_triggers_interrupt_and_west_dq_win(monkeypatch, hot_heat: int) -> None:
    events = _run_battle(monkeypatch, [hot_heat])
    interrupt = [data for name, data in events if name == "security_interrupt"][0]
    verdict = [data for name, data in events if name == "verdict"][0]
    assert interrupt["mc"] == "East Coast"
    assert interrupt["sfx"] == "/static/audio/scratch3.wav"
    assert verdict["winner"] == "West Coast"
    assert verdict["outcome"] == "disqualification"
    assert not any(name == "verse_complete" for name, _ in events)


def test_r006_west_coast_hot_verse_awards_east_coast_dq_win(monkeypatch) -> None:
    events = _run_battle(monkeypatch, [5, 9])
    verdict = [data for name, data in events if name == "verdict"][0]
    assert verdict["winner"] == "East Coast"
    assert verdict["outcome"] == "disqualification"
    assert len([d for n, d in events if n == "verse_complete"]) == 1

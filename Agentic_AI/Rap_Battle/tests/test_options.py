"""Tests for configurable battle options: bars_per_verse, max_rounds, heat_threshold."""

import json
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app import main, orchestrator
from app.models import (
    HeatIndexOutput,
    JudgeVerdictOutput,
    ModeratorIntroOutput,
    VerseOutput,
)


class _FakeConfigurableClient:
    def __init__(self, bars_per_verse: int, heat_value: int) -> None:
        self.models = self
        self._bars = bars_per_verse
        self._heat = heat_value

    def generate_content(self, **kwargs):
        config = kwargs.get("config")
        schema = getattr(config, "response_schema", None) if config else None
        if schema is ModeratorIntroOutput:
            return SimpleNamespace(
                text=json.dumps({"text": "Welcome to tacos!", "first_mc": "East Coast"})
            )
        if schema is VerseOutput:
            bars = [f"Bar {i} about tacos" for i in range(1, self._bars + 1)]
            return SimpleNamespace(text=json.dumps({"bars": bars}))
        if schema is HeatIndexOutput:
            return SimpleNamespace(text=json.dumps({"heat_index": self._heat}))
        if schema is JudgeVerdictOutput:
            return SimpleNamespace(
                text=json.dumps(
                    {
                        "winner": "East Coast",
                        "east_coast_score": 88,
                        "west_coast_score": 84,
                        "rationale": "Tight bars.",
                    }
                )
            )
        return SimpleNamespace(text="Security cut the mic!")


def _parse_sse(raw_text: str) -> list[tuple[str, dict]]:
    return [
        (b.splitlines()[0].removeprefix("event: "), json.loads(b.splitlines()[1].removeprefix("data: ")))
        for b in raw_text.strip().split("\n\n")
    ]


@pytest.mark.parametrize(
    "bad_payload",
    [
        {"subject": "tacos", "bars_per_verse": 3},
        {"subject": "tacos", "bars_per_verse": 10},
        {"subject": "tacos", "max_rounds": 0},
        {"subject": "tacos", "max_rounds": 4},
        {"subject": "tacos", "heat_threshold": 6},
        {"subject": "tacos", "heat_threshold": 11},
    ],
)
def test_invalid_battle_options_rejected(bad_payload: dict[str, object]) -> None:
    client = TestClient(main.app)
    res = client.post("/api/battle/start", json=bad_payload)
    assert res.status_code == 422
    assert res.json()["error"]


def test_custom_bars_and_rounds_battle(monkeypatch) -> None:
    monkeypatch.setattr(main, "_genai_client", _FakeConfigurableClient(bars_per_verse=4, heat_value=6))
    monkeypatch.setattr(orchestrator, "MOCK_BAR_DELAY_SECONDS", 0)
    client = TestClient(main.app)

    start = client.post(
        "/api/battle/start",
        json={"subject": "tacos", "mock_tts": True, "bars_per_verse": 4, "max_rounds": 2, "heat_threshold": 8},
    )
    assert start.status_code == 200
    body = start.json()
    assert body["bars_per_verse"] == 4
    assert body["max_rounds"] == 2
    assert body["heat_threshold"] == 8

    events = _parse_sse(client.get(f"/api/battle/{body['session_id']}/events").text)
    verses = [d for n, d in events if n == "verse_complete"]
    assert len(verses) == 4  # 2 rounds * 2 MCs
    assert all(len(v["bars"]) == 4 for v in verses)
    assert any(n == "verdict" and d["outcome"] == "decision" for n, d in events)


def test_custom_heat_threshold_triggers_mic_cut_at_7(monkeypatch) -> None:
    monkeypatch.setattr(main, "_genai_client", _FakeConfigurableClient(bars_per_verse=2, heat_value=7))
    monkeypatch.setattr(orchestrator, "MOCK_BAR_DELAY_SECONDS", 0)
    client = TestClient(main.app)

    sid = client.post(
        "/api/battle/start",
        json={"subject": "tacos", "mock_tts": True, "bars_per_verse": 2, "max_rounds": 1, "heat_threshold": 7},
    ).json()["session_id"]

    events = _parse_sse(client.get(f"/api/battle/{sid}/events").text)
    assert any(n == "security_interrupt" and d["heat_index"] == 7 for n, d in events)
    assert any(n == "verdict" and d["outcome"] == "disqualification" for n, d in events)

"""Acceptance tests for S-004: R-012, R-013, R-014."""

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


class _FakeSafeBattleClient:
    def __init__(self, first_mc: object, verdict_payload: dict[str, object]) -> None:
        self.models = self
        self._first_mc = first_mc
        self._verdict = verdict_payload

    def generate_content(self, **kwargs):
        config = kwargs.get("config")
        schema = getattr(config, "response_schema", None) if config else None
        if schema is ModeratorIntroOutput:
            return SimpleNamespace(
                text=json.dumps({"text": "Welcome to late night diners!", "first_mc": self._first_mc})
            )
        if schema is VerseOutput:
            bars = [f"Bar {i} about late night diners" for i in range(1, 9)]
            return SimpleNamespace(text=json.dumps({"bars": bars}))
        if schema is HeatIndexOutput:
            return SimpleNamespace(text=json.dumps({"heat_index": 5}))
        if schema is JudgeVerdictOutput:
            return SimpleNamespace(text=json.dumps(self._verdict))
        return SimpleNamespace(text="{}")


def _run_battle(monkeypatch, first_mc: object, verdict_payload: dict[str, object]) -> list[tuple[str, dict]]:
    monkeypatch.setattr(main, "_genai_client", _FakeSafeBattleClient(first_mc, verdict_payload))
    monkeypatch.setattr(orchestrator, "MOCK_BAR_DELAY_SECONDS", 0)
    client = TestClient(main.app)
    sid = client.post("/api/battle/start", json={"subject": "late night diners", "mock_tts": True}).json()["session_id"]
    raw = client.get(f"/api/battle/{sid}/events").text
    return [
        (b.splitlines()[0].removeprefix("event: "), json.loads(b.splitlines()[1].removeprefix("data: ")))
        for b in raw.strip().split("\n\n")
    ]


@pytest.mark.parametrize("coin_mc,expected_first", [("West Coast", "West Coast"), (None, "East Coast")])
def test_r013_r014_moderator_intro_and_coin_toss_order(monkeypatch, coin_mc, expected_first: str) -> None:
    verdict = {"winner": "West Coast", "east_coast_score": 84, "west_coast_score": 91, "rationale": "Strong hooks."}
    events = _run_battle(monkeypatch, coin_mc, verdict)
    intro = [d for n, d in events if n == "moderator_intro"][0]
    verses = [d for n, d in events if n == "verse_complete"]
    assert "late night diners" in intro["text"].lower()
    assert intro["first_mc"] == expected_first
    assert verses[0]["mc"] == expected_first


def test_r012_safe_battle_renders_judge_verdict_with_scores(monkeypatch) -> None:
    verdict_in = {"winner": "East Coast", "east_coast_score": 93, "west_coast_score": 87, "rationale": "Crisp schemes."}
    events = _run_battle(monkeypatch, "East Coast", verdict_in)
    verdict = [d for n, d in events if n == "verdict"][0]
    assert verdict["winner"] == "East Coast"
    assert verdict["outcome"] == "decision"
    assert verdict["scores"] == {"east_coast": 93, "west_coast": 87}
    assert verdict["rationale"] == "Crisp schemes."


@pytest.mark.parametrize(
    "bad_verdict",
    [
        {"east_coast_score": 90, "west_coast_score": 85, "rationale": "Missing winner."},
        {"winner": "East Coast", "west_coast_score": 85, "rationale": "Missing east score."},
        {"winner": "East Coast", "east_coast_score": 90, "west_coast_score": 85},
    ],
)
def test_r012_incomplete_judge_verdict_emits_error(monkeypatch, bad_verdict: dict[str, object]) -> None:
    events = _run_battle(monkeypatch, "East Coast", bad_verdict)
    assert any(n == "error" and "Judge verdict" in d["message"] for n, d in events)
    assert not any(n == "verdict" for n, _ in events)

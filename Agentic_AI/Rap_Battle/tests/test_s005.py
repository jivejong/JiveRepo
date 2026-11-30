"""Acceptance tests for S-005: R-009, R-010, R-011."""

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
    load_beats_catalog,
)


class _FakeStageClient:
    def __init__(self, first_verse_calls: list[SimpleNamespace]) -> None:
        self.models = self
        self._first_calls = first_verse_calls
        self._sent_calls = False

    def generate_content(self, **kwargs):
        config = kwargs.get("config")
        schema = getattr(config, "response_schema", None) if config else None
        usage = SimpleNamespace(prompt_token_count=30, candidates_token_count=20)
        if schema is ModeratorIntroOutput:
            return SimpleNamespace(
                text=json.dumps({"text": "Welcome to stage battle!", "first_mc": "East Coast"}),
                usage_metadata=usage,
            )
        if schema is VerseOutput:
            if self._first_calls and not self._sent_calls:
                self._sent_calls = True
                return SimpleNamespace(
                    text=None,
                    function_calls=self._first_calls,
                    candidates=[SimpleNamespace(content=SimpleNamespace(parts=[]))],
                    usage_metadata=usage,
                )
            bars = [f"Bar {i} about stage battle" for i in range(1, 9)]
            return SimpleNamespace(text=json.dumps({"bars": bars}), usage_metadata=usage)
        if schema is HeatIndexOutput:
            return SimpleNamespace(text=json.dumps({"heat_index": 5}), usage_metadata=usage)
        if schema is JudgeVerdictOutput:
            return SimpleNamespace(
                text=json.dumps({"winner": "East Coast", "east_coast_score": 90, "west_coast_score": 85, "rationale": "Great."}),
                usage_metadata=usage,
            )
        return SimpleNamespace(text="{}", usage_metadata=usage)


def _run_stage_battle(monkeypatch, calls: list[SimpleNamespace]) -> list[tuple[str, dict]]:
    monkeypatch.setattr(main, "_genai_client", _FakeStageClient(calls))
    monkeypatch.setattr(orchestrator, "MOCK_BAR_DELAY_SECONDS", 0)
    client = TestClient(main.app)
    sid = client.post("/api/battle/start", json={"subject": "stage battle", "mock_tts": True}).json()["session_id"]
    raw = client.get(f"/api/battle/{sid}/events").text
    return [
        (b.splitlines()[0].removeprefix("event: "), json.loads(b.splitlines()[1].removeprefix("data: ")))
        for b in raw.strip().split("\n\n")
    ]


def test_r009_beats_catalog_has_10_tracks_and_valid_switch(monkeypatch) -> None:
    assert len(load_beats_catalog()) == 10
    calls = [SimpleNamespace(name="change_beat", args={"beat_id": "beat_06"})]
    events = _run_stage_battle(monkeypatch, calls)
    beats = [d for n, d in events if n == "stage_beat"]
    assert beats[-1]["beat_id"] == "beat_06"
    assert beats[-1]["name"] == "G-Funk Whine"


def test_r010_valid_lighting_updates_stage_state(monkeypatch) -> None:
    calls = [SimpleNamespace(name="change_lighting", args={"theme": "west_coast", "strobe": "fast"})]
    events = _run_stage_battle(monkeypatch, calls)
    lights = [d for n, d in events if n == "stage_lighting"]
    assert {"theme": "west_coast", "strobe": "fast"} in lights


@pytest.mark.parametrize(
    "bad_call,control",
    [
        (SimpleNamespace(name="change_beat", args={"beat_id": "beat_99"}), "beat"),
        (SimpleNamespace(name="change_lighting", args={"theme": "neon", "strobe": "off"}), "lighting"),
        (SimpleNamespace(name="change_lighting", args={"theme": "hype", "strobe": "turbo"}), "lighting"),
    ],
)
def test_r009_r010_unknown_stage_control_rejected_and_preserves_state(monkeypatch, bad_call, control: str) -> None:
    events = _run_stage_battle(monkeypatch, [bad_call])
    errors = [d for n, d in events if n == "stage_error"]
    assert len(errors) == 1
    assert errors[0]["control"] == control
    assert [d["beat_id"] for n, d in events if n == "stage_beat"] == ["beat_01"]
    assert [d for n, d in events if n == "stage_lighting"] == [{"theme": "default", "strobe": "off"}]


def test_r011_telemetry_accumulates_tokens_and_tools_with_zero_tts_in_mock(monkeypatch) -> None:
    calls = [
        SimpleNamespace(name="change_beat", args={"beat_id": "beat_02"}),
        SimpleNamespace(name="change_lighting", args={"theme": "east_coast", "strobe": "slow"}),
    ]
    events = _run_stage_battle(monkeypatch, calls)
    last_tel = [d for n, d in events if n == "telemetry_update"][-1]
    assert last_tel["llm_tokens"] > 0
    assert last_tel["tool_calls"] == 2
    assert last_tel["tts_credits"] == 0

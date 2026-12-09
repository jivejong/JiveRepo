import asyncio
import json
import time
from types import SimpleNamespace
from typing import Any

from fastapi.testclient import TestClient

from app.main import app


def _sample_request(**overrides: Any) -> dict[str, Any]:
    drum_bar = {"kick": [0, 8], "snare": [4, 12], "hat": [0, 2, 4, 6, 8, 10, 12, 14], "perc": []}
    payload: dict[str, Any] = {
        "target_cycle": 2,
        "bpm": 120,
        "key": "A minor",
        "chords": ["Am7", "Fmaj7", "Dm7", "E7"],
        "user_request": "",
        "tracks": {
            "drums": {"bars": [dict(drum_bar) for _ in range(4)]},
            "bass": {"bars": [[{"step": 0, "note": "A2", "vel": 0.8, "dur": 4}] for _ in range(4)]},
            "keys": {"style": "stabs", "bars": [[{"step": 0, "notes": ["A3", "C4", "E4"], "vel": 0.7, "dur": 4}] for _ in range(4)]},
        },
    }
    payload.update(overrides)
    return payload


def _parse_sse(body: str) -> list[tuple[str, dict[str, Any]]]:
    events: list[tuple[str, dict[str, Any]]] = []
    for block in body.strip().split("\n\n"):
        if not block.strip():
            continue
        name, data = "", "{}"
        for line in block.splitlines():
            if line.startswith("event: "):
                name = line[7:].strip()
            elif line.startswith("data: "):
                data = line[6:]
        events.append((name, json.loads(data)))
    return events


def _install_fake_genai(monkeypatch: Any, handler: Any) -> None:
    class _FakeModels:
        async def generate_content(self, **kwargs: Any) -> Any:
            return await handler(**kwargs)

    class _FakeAio:
        def __init__(self) -> None:
            self.models = _FakeModels()

        async def aclose(self) -> None:
            return None

    class _FakeClient:
        def __init__(self, api_key: str) -> None:
            self.aio = _FakeAio()

        def close(self) -> None:
            return None

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr("google.genai.Client", _FakeClient)


def _keys_payload(bpm: int = 128, key: str = "A minor", chords: list[str] | None = None, bar4: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    c = chords or ["Am9", "Fmaj7", "Dm9", "E7"]
    b0 = [{"step": 0, "notes": ["C4", "Eb4", "G4"], "vel": 1.5, "dur": 4}]
    return {
        "bpm": bpm, "key": key, "chords": c,
        "keys": {"style": "pad", "bars": [b0, b0, b0, b0 if bar4 is None else bar4]},
        "band_note": "Shifting harmony and pad texture.",
    }


def _drums_payload(kicks: list[int] | None = None) -> dict[str, Any]:
    k = kicks or [0, 6, 10]
    return {
        "bars": [{"kick": k + [16], "snare": [4, 12], "hat": [0, 4, 8, 12], "perc": []} for _ in range(4)],
        "band_note": "Syncopated kick pocket locked.",
    }


def _bass_payload(note: str = "C2", kicks: list[int] | None = None) -> dict[str, Any]:
    steps = kicks or [0, 6, 10]
    return {
        "bars": [[{"step": s, "note": note, "vel": 0.9, "dur": 2} for s in steps] for _ in range(4)],
        "band_note": "Bass locked to new chords and kick.",
    }


def test_r002_r012_normal_cycle_streams_three_updates_then_cycle_ready(monkeypatch: Any) -> None:
    async def handler(**kwargs: Any) -> Any:
        schema = kwargs["config"].response_schema.__name__
        if schema == "KeysAgentSchema":
            return SimpleNamespace(text=json.dumps(_keys_payload(bpm=240)))
        if schema == "DrumsAgentSchema":
            return SimpleNamespace(text=json.dumps(_drums_payload()))
        return SimpleNamespace(text=json.dumps(_bass_payload()))

    _install_fake_genai(monkeypatch, handler)
    resp = TestClient(app).post("/api/cycle", json=_sample_request())
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/event-stream")
    events = _parse_sse(resp.text)
    assert [name for name, _ in events] == ["agent_update", "agent_update", "agent_update", "cycle_ready"]
    assert {e[1]["instrument"] for e in events[:2]} == {"keys", "drums"}
    assert events[2][1]["instrument"] == "bass"
    assert all(not e[1]["fallback"] for e in events[:3])
    ready = events[3][1]
    assert ready["bpm"] == 160
    assert ready["tracks"]["keys"]["bars"][0][0]["vel"] == 1.0
    assert ready["tracks"]["drums"]["bars"][0]["kick"] == [0, 6, 10]


def test_r005_single_agent_timeout_isolates_keys_and_keeps_siblings(monkeypatch: Any) -> None:
    async def handler(**kwargs: Any) -> Any:
        schema = kwargs["config"].response_schema.__name__
        if schema == "KeysAgentSchema":
            await asyncio.sleep(10.0)
        if schema == "DrumsAgentSchema":
            return SimpleNamespace(text=json.dumps(_drums_payload([0, 10])))
        return SimpleNamespace(text=json.dumps(_bass_payload("A2", [0, 10])))

    _install_fake_genai(monkeypatch, handler)
    req = _sample_request(bpm=160)
    events = _parse_sse(TestClient(app).post("/api/cycle", json=req).text)
    assert [name for name, _ in events] == ["agent_update", "agent_update", "agent_update", "cycle_ready"]
    assert events[0][1]["instrument"] == "drums" and not events[0][1]["fallback"]
    assert events[1][1]["instrument"] == "keys" and events[1][1]["fallback"]
    assert events[2][1]["instrument"] == "bass" and not events[2][1]["fallback"]
    ready = events[3][1]
    assert ready["bpm"] == 160 and ready["key"] == "A minor" and ready["chords"] == req["chords"]
    assert ready["tracks"]["keys"] == req["tracks"]["keys"]
    assert ready["tracks"]["drums"]["bars"][0]["kick"] == [0, 10]
    assert [e["step"] for e in ready["tracks"]["bass"]["bars"][0]] == [0, 10]


def test_r004_full_timeout_emits_fallbacks_and_cycle_error_within_budget(monkeypatch: Any) -> None:
    async def handler(**kwargs: Any) -> Any:
        await asyncio.sleep(10.0)

    _install_fake_genai(monkeypatch, handler)
    t0 = time.monotonic()
    events = _parse_sse(TestClient(app).post("/api/cycle", json=_sample_request(bpm=160)).text)
    elapsed = time.monotonic() - t0
    assert elapsed < 6.0
    assert [name for name, _ in events] == ["agent_update", "agent_update", "agent_update", "cycle_error"]
    assert all(e[1]["fallback"] for e in events[:3])


def test_r006_c_minor_bar4_dropout_coordinates_chords_kicks_and_empty_bar4(monkeypatch: Any) -> None:
    seen_bass_prompt: list[str] = []

    async def handler(**kwargs: Any) -> Any:
        schema = kwargs["config"].response_schema.__name__
        if schema == "KeysAgentSchema":
            return SimpleNamespace(text=json.dumps(_keys_payload(bpm=118, key="C minor", chords=["Cm7", "Abmaj7", "Fm7", "G7"], bar4=[])))
        if schema == "DrumsAgentSchema":
            return SimpleNamespace(text=json.dumps(_drums_payload([0, 3, 8])))
        seen_bass_prompt.append(kwargs["contents"])
        return SimpleNamespace(text=json.dumps(_bass_payload("C2", [0, 3, 8])))

    _install_fake_genai(monkeypatch, handler)
    req = _sample_request(user_request="switch to C minor, drop keys on bar 4")
    events = _parse_sse(TestClient(app).post("/api/cycle", json=req).text)
    ready = events[3][1]
    assert len(seen_bass_prompt) == 1
    assert "C minor" in seen_bass_prompt[0] and "Abmaj7" in seen_bass_prompt[0] and "[0, 3, 8]" in seen_bass_prompt[0]
    assert ready["key"] == "C minor"
    assert ready["chords"] == ["Cm7", "Abmaj7", "Fm7", "G7"]
    assert ready["tracks"]["keys"]["bars"][3] == []
    assert [e["step"] for e in ready["tracks"]["bass"]["bars"][0]] == [0, 3, 8]


def test_r004_missing_api_key_emits_cycle_error(monkeypatch: Any) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    resp = TestClient(app).post("/api/cycle", json=_sample_request())
    assert resp.status_code == 200
    events = _parse_sse(resp.text)
    assert len(events) == 1 and events[0][0] == "cycle_error"

from pathlib import Path

import pytest

from app.models import ORGAN_CATALOG, ServiceInput
from app.orchestrator import run_service
from tests.conftest import FakeGeminiAdapter

AUDIO_DIR = Path(__file__).resolve().parent.parent / "static" / "audio"


@pytest.mark.parametrize("cue", ["solemn_stab", "reflective_stab", "urgent_stab", "joyful_stab", "building"])
def test_r008_valid_organ_cues_emit_catalog_mode_and_asset(cue: str) -> None:
    for asset in [*ORGAN_CATALOG.keys(), "shout"]:
        assert (AUDIO_DIR / f"{asset}.mp3").is_file()
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=True), FakeGeminiAdapter(cues=[cue])))
    organ_events = [p for name, p in events if name == "organ_cue"]
    preacher = [p for name, p in events if name == "preacher_movement"]
    assert organ_events == [{"movement": 1, "cue": cue, "mode": "stab", "src": f"/static/audio/{cue}.mp3", "active_cue": cue}]
    assert preacher[0]["organ_cue"] == cue
    assert events[-3][1]["tool_calls"] == 8


@pytest.mark.parametrize("bad_cue", ["unknown_horn", "shout", "solemn_bed", "guitar_solo"])
def test_r008_unknown_organ_cue_rejected_and_preserves_active_state(bad_cue: str) -> None:
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=True), FakeGeminiAdapter(cues=["solemn_stab", bad_cue])))
    organ_events = [p for name, p in events if name == "organ_cue"]
    preacher = [p for name, p in events if name == "preacher_movement"]
    assert len(organ_events) == 2
    assert bad_cue in organ_events[1]["error"]
    assert organ_events[1]["cue"] == "solemn_stab" and organ_events[1]["active_cue"] == "solemn_stab"
    assert preacher[1]["organ_cue"] == "none"
    assert events[-1] == ("service_ended", {"outcome": "completed"})


def test_r007_r008_shout_trigger_includes_shout_audio_asset() -> None:
    adapter = FakeGeminiAdapter(cues=["joyful_stab"], starting_heat=7, scores=[(5, 5)])
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=True), adapter))
    shout_events = [p for name, p in events if name == "shout_triggered"]
    assert shout_events == [{"movement": 1, "heat_index": 9, "cue": "shout", "src": "/static/audio/shout.mp3"}]

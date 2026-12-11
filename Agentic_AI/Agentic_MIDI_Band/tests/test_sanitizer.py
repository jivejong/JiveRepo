import pytest

from app.sanitizer import (
    BassNoteEvent,
    BassTrack,
    DrumBar,
    DrumsTrack,
    KeysChordEvent,
    KeysTrack,
    sanitize_band_note,
    sanitize_bass,
    sanitize_bpm,
    sanitize_drums,
    sanitize_keys,
)


def _prior_drums() -> DrumsTrack:
    bar = DrumBar(kick=[0], snare=[4], hat=[0, 8], perc=[])
    return DrumsTrack(bars=[bar.model_copy() for _ in range(4)])


def _prior_bass() -> BassTrack:
    evt = BassNoteEvent(step=0, note="A2", vel=0.8, dur=4)
    return BassTrack(bars=[[evt.model_copy()] for _ in range(4)])


def _prior_keys() -> KeysTrack:
    evt = KeysChordEvent(step=0, notes=["A3", "C4"], vel=0.7, dur=4)
    return KeysTrack(style="stabs", bars=[[evt.model_copy()] for _ in range(4)])


@pytest.mark.parametrize("raw_bpm,expected", [(240, 160), (40, 70), (120, 120), (160, 160), (70, 70)])
def test_r010_sanitize_bpm_clamps_bounds(raw_bpm: int, expected: int) -> None:
    assert sanitize_bpm(raw_bpm) == expected


def test_r010_sanitize_drums_drops_oob_and_deduplicates() -> None:
    raw = {
        "bars": [
            {"kick": [8, 0, 8, 16, -1], "snare": [4, 12], "hat": [0, 2], "perc": []},
            {"kick": [0], "snare": [4], "hat": [], "perc": [15]},
            {"kick": [0], "snare": [4], "hat": [], "perc": []},
            {"kick": [], "snare": [], "hat": [], "perc": []},
        ]
    }
    track, is_fallback = sanitize_drums(raw, _prior_drums())
    assert not is_fallback
    assert track.bars[0].kick == [0, 8]
    assert track.bars[3].kick == []


def test_r010_sanitize_bass_clamps_and_drops_invalid() -> None:
    raw = {
        "bars": [
            [
                {"step": 0, "note": "C#2", "vel": 1.5, "dur": 20},
                {"step": 8, "note": "Eb3", "vel": 0.0, "dur": 0},
                {"step": 16, "note": "A2", "vel": 0.8, "dur": 2},
                {"step": 4, "note": "H9", "vel": 0.8, "dur": 2},
            ],
            [],
            [],
            [],
        ]
    }
    track, is_fallback = sanitize_bass(raw, _prior_bass())
    assert not is_fallback
    assert [(e.step, e.note, e.vel, e.dur) for e in track.bars[0]] == [
        (0, "C#2", 1.0, 16),
        (8, "Eb3", 0.1, 1),
    ]
    assert track.bars[3] == []


def test_r010_sanitize_keys_style_default_and_bar4_dropout() -> None:
    raw = {
        "style": "glissando",
        "bars": [
            [{"step": 0, "notes": ["C4", "Z9", "Eb4"], "vel": 1.3, "dur": 4}],
            [{"step": 16, "notes": ["C4"], "vel": 0.7, "dur": 4}],
            [{"step": 4, "notes": ["bad"], "vel": 0.7, "dur": 4}],
            [],
        ],
    }
    track, is_fallback = sanitize_keys(raw, _prior_keys())
    assert not is_fallback
    assert track.style == "stabs"
    assert track.bars[0][0].notes == ["C4", "Eb4"]
    assert track.bars[0][0].vel == 1.0
    assert track.bars[1] == []
    assert track.bars[2] == []
    assert track.bars[3] == []


@pytest.mark.parametrize(
    "bad_drums",
    [None, {"bars": []}, {"bars": [{"kick": [0], "snare": [4], "hat": [0]}]}],
)
def test_r005_drums_structural_failure_falls_back(bad_drums: object) -> None:
    prior = _prior_drums()
    track, is_fallback = sanitize_drums(bad_drums, prior)
    assert is_fallback
    assert track == prior


@pytest.mark.parametrize("bad_bars", [None, {"bars": [[], [], []]}, {"bars": "bad"}])
def test_r005_bass_and_keys_structural_failure_fall_back(bad_bars: object) -> None:
    prior_bass = _prior_bass()
    bass_out, bass_fb = sanitize_bass(bad_bars, prior_bass)
    assert bass_fb and bass_out == prior_bass

    prior_keys = _prior_keys()
    keys_out, keys_fb = sanitize_keys(bad_bars, prior_keys)
    assert keys_fb and keys_out == prior_keys


def test_r012_sanitize_band_note_caps_length() -> None:
    assert len(sanitize_band_note("a" * 200, "held")) == 160


def test_guitar_compact_note_strings_expand_and_bad_ones_drop() -> None:
    from app.sanitizer import GuitarTrack, sanitize_guitar

    prior = GuitarTrack(bars=[[] for _ in range(4)])
    raw = {
        "bars": [
            ["0:A4:3:80", " 4 : C5 : 2 ", "6:G#4:2:0.5", "8:Bb3:4:250", "bad", "16:A4:2:80", "2:H4:2:80", "3:A9:2:80"],
            [],
            [{"step": 1, "note": "E5", "vel": 0.7, "dur": 2}],
            ["15:E6:1:10"],
        ]
    }
    track, fallback = sanitize_guitar(raw, prior)
    assert fallback is False
    bar0 = track.bars[0]
    assert [(e.step, e.note, e.dur, e.vel) for e in bar0] == [
        (0, "A4", 3, 0.8),
        (4, "C5", 2, 0.8),
        (6, "G#4", 2, 0.5),
        (8, "Bb3", 4, 1.0),
    ]
    assert track.bars[1] == []
    assert track.bars[2][0].note == "E5"
    assert track.bars[3][0].vel == 0.1

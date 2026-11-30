# Trim Baseline: Rap_Battle

Date: 2026-11-29
Repo HEAD: f6066903c12594ff5863bb4dbc82b32c1af4aeb6
Tier: T1
Suite command: `python -m pytest tests/ -v`

## Measurements

- **Tests:** 35 passed, 0 failed, 0 skipped
- **Runtime:** 2.22s (pytest) / 3.18s (wall clock)
- **Coverage:** not available (`pytest-cov` not installed)
- **Source lines:** 1,786 (`app/` 1,025, `static/` 650, `scripts/spike_gemini.py` 111)
- **Test lines:** 458 (`tests/test_s002.py`–`tests/test_s006.py`)
- **Test-to-implementation ratio:** 25.6% (458 / 1,786)
- **File count:** 16 code/test files (11 source including `app/__init__.py` and `scripts/spike_gemini.py`, 5 test files)
- **Dependency count:** 6 (`requirements.txt`: `fastapi`, `uvicorn[standard]`, `google-genai`, `httpx`, `python-dotenv`, `pydantic`)
- **Deepest call chain (7 hops):** `battle_events` -> `stream_battle_events` -> `_stream_single_verse` -> `_finish_heat_check` -> `_handle_interrupt` -> `_attach_tts` -> `synthesize_speech` -> `resolve_voice_id`
- **Deepest inheritance chain (1 hop):** `BattleStartRequest` / `VerseOutput` / `HeatIndexOutput` / `ModeratorIntroOutput` / `JudgeVerdictOutput` -> `pydantic.BaseModel`

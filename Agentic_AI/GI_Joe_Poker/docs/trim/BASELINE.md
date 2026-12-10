# Trim Baseline: GI_Joe_Agentic_Poker

Date: 2026-12-09
Repo HEAD: 8259e5118f6819a4b8d2f212e50baffbe0db069c
Tier: T1
SPEC version: 0.5

| Measure | Baseline |
| --- | --- |
| Tests passed | 52 |
| Tests failed | 0 |
| Tests skipped | 0 |
| Suite runtime | 3.35s (`python -m pytest -v`) |
| Coverage | n/a (no coverage tool installed) |
| Source lines | 2119 (`app/` 1217, `static/` 861, `spikes/` 41) |
| Test lines | 696 (`tests/test_table.py`) |
| Test-to-implementation ratio | 33% (696 / 2119) |
| File count | 21 (12 source, 1 test, 8 docs/config; excluding `docs/trim/`, `.env`, caches) |
| Dependency count | 7 (`requirements.txt`: fastapi, uvicorn, treys, google-genai, python-dotenv, pytest, httpx) |
| Deepest inheritance chain | 1 (`BaseModel` -> models in `app/models.py`; `Protocol` -> `Agent`) |
| Deepest call chain | 10 (`stream_table` -> `drive_table` -> `take_ai_turn` -> `play_ai_turn` -> `TableEngine.apply_action` -> `_advance` -> `_finish_hand` -> `_start_hand` -> `_post_blind` -> `_put_in`) |

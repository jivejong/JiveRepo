# Trim Baseline: Agentic_MIDI_Band

Date: 2026-12-08
Repo HEAD: 0660a9ca757a24b7b5cfbfccd9cd1435f37a01a3
Branch: main
Tier: T1 (SPEC.md, AGENTS.md)
SPEC version: 0.1

## Measures

| Measure | Value |
| --- | --- |
| Tests passed | 36 (25 pytest + 11 node:test) |
| Tests failed | 0 |
| Tests skipped | 0 |
| Suite runtime | 9.31s (9.11s pytest + 0.20s node:test; 10.32s combined wall-clock) |
| Coverage | unavailable (`coverage` / `pytest-cov` not installed) |
| Source lines (all implementation) | 2,489 (`568` `app/*.py` + `207` `scripts/spike_gemini_latency.py` + `1,155` `static/js/*.js` + `99` `static/index.html` + `460` `static/style.css`) |
| Source lines (executable Python + JS) | 1,930 (`568` + `207` + `1,155`) |
| Test lines | 750 (`22` `test_api_s001.py` + `128` `test_sanitizer.py` + `183` `test_orchestrator_sse.py` + `227` `test_session_scheduler.mjs` + `92` `test_synth_mixer.mjs` + `98` `test_midi_router.mjs`) |
| Test-to-implementation ratio | 30.1% all-source (750 / 2,489); 38.9% executable Python + JS (750 / 1,930) |
| File count | 18 code/test files (12 source + 6 test); 24 project files excluding `.env`, caches, and `docs/trim/` |
| Dependency count | 4 runtime Python (`fastapi`, `pydantic`, `google-genai`, `python-dotenv`) + `uvicorn` server & `pytest` test runner; 0 third-party JS |
| Deepest call / inheritance chain | Call chain depth 8 (`post_cycle` -> `event_stream` -> `stream_cycle_events` -> `_parse_keys_result` -> `_validate_keys_payload` -> `sanitize_keys` -> `_sanitize_keys_event` -> `_clamp_vel_dur`); inheritance depth 1 (`pydantic.BaseModel` -> track/event models) |

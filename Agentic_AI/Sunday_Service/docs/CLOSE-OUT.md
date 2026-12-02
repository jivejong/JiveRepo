# Close-out: Sunday_Service

Date: 2026-12-01
SPEC version: 0.1
Tier: T1

## Baseline vs final

| Measure | Baseline (`65d4403`) | Final (`06fde2f`) | Delta |
| --- | --- | --- | --- |
| Tests (passed / failed / skipped) | 43 / 0 / 0 | 42 / 0 / 0 | -1 (coupled Should test `TT-001` dropped) |
| Suite runtime | 1.95s | 1.92s | -0.03s |
| Coverage | unavailable (`coverage`/`pytest-cov` not installed) | unavailable (`coverage`/`pytest-cov` not installed) | unchanged |
| Source lines | 1956 (`app/` 899, `static/` 877, `scripts/` 180) | 1714 (`app/` 848, `static/` 866, `scripts/` 0) | -242 (-12.4%) |
| Test lines | 405 | 347 | -58 (-14.3%) |
| Test-to-implementation ratio | 20.7% (22.8% production-only) | 20.2% | -0.5 pp |
| Tracked file count | 34 (9 source/script, 5 tests, 10 audio, 10 config/docs) | 36 total / 34 non-trim (8 source, 6 tests, 10 audio, 10 config/docs + 2 `docs/trim/`) | +2 total (0 non-trim) |
| Direct dependency count (`requirements.txt`) | 3 (`fastapi`, `uvicorn`, `google-genai`) | 3 (`fastapi`, `uvicorn`, `google-genai`) | 0 |
| Deepest inheritance chain | 1 (`* -> pydantic.BaseModel`) | 1 (`* -> pydantic.BaseModel`) | 0 |
| Deepest call chain | 10 frames (`stream_service -> ... -> load_api_key`) | 10 frames (`stream_service -> ... -> load_api_key`) | 0 |

## Requirement coverage

| R-ID | Priority | Verification | Result |
| --- | --- | --- | --- |
| R-001 | must | `tests/test_validation.py::test_r001_valid_subject_starts_service_stream`, `test_r001_invalid_subject_returns_validation_error` | pass (4/4 cases) |
| R-002 | must | `tests/test_orchestrator.py::test_r002_invalid_seed_emits_error_without_starting_movement_1`, `test_r002_r003_r004_seven_turn_service_withholds_secret_and_pushes_observable_cues` | pass (4/4 cases) |
| R-003 | must | `tests/test_orchestrator.py::test_r002_r003_r004_seven_turn_service_withholds_secret_and_pushes_observable_cues`, `tests/test_breakers_reveal.py::test_r006_r007_r012_mid_heat_completes_normally_with_reveal` | pass (2/2 cases) |
| R-004 | must | `tests/test_orchestrator.py::test_r002_r003_r004_seven_turn_service_withholds_secret_and_pushes_observable_cues` | pass (1/1 case) |
| R-005 | must | `tests/test_orchestrator.py::test_r005_compute_heat_index_and_low_substance_gate`, `test_r005_invalid_congregation_feedback_emits_error` | pass (11/11 cases) |
| R-006 | must | `tests/test_breakers_reveal.py::test_r006_low_heat_triggers_quenched_benediction_and_halts_turns`, `test_r006_r007_r012_mid_heat_completes_normally_with_reveal` | pass (3/3 cases) |
| R-007 | must | `tests/test_breakers_reveal.py::test_r007_r012_high_heat_triggers_shout_climax_and_reveal`, `test_r006_r007_r012_mid_heat_completes_normally_with_reveal`, `tests/test_organ_catalog.py::test_r007_r008_shout_trigger_includes_shout_audio_asset` | pass (4/4 cases) |
| R-008 | must | `tests/test_organ_catalog.py::test_r008_valid_organ_cues_emit_catalog_mode_and_asset`, `test_r008_unknown_organ_cue_rejected_and_preserves_active_state`, `test_r007_r008_shout_trigger_includes_shout_audio_asset` | pass (8/8 cases) |
| R-009 | must | `tests/test_tts_telemetry.py::test_r009_r011_live_tts_synthesizes_preacher_and_dual_voice_callouts_with_telemetry`, `test_r009_tts_failure_emits_audio_error_and_preserves_text_fallback`, `test_r009_stage_notes_stripped_from_spoken_output_and_tts` | pass (4/4 cases) |
| R-010 | must | `tests/test_validation.py::test_r010_mock_tts_reports_zero_audio_tokens_and_serves_toggle`, `tests/test_tts_telemetry.py::test_r010_r011_mock_tts_keeps_zero_audio_tokens_and_renders_telemetry_panel` | pass (2/2 cases) |
| R-011 | must | `tests/test_tts_telemetry.py::test_r009_r011_live_tts_synthesizes_preacher_and_dual_voice_callouts_with_telemetry`, `test_r010_r011_mock_tts_keeps_zero_audio_tokens_and_renders_telemetry_panel` | pass (2/2 cases) |
| R-012 | must | `tests/test_breakers_reveal.py::test_r006_r007_r012_mid_heat_completes_normally_with_reveal`, `test_r007_r012_high_heat_triggers_shout_climax_and_reveal`, `test_r012_incomplete_reveal_payload_emits_error` | pass (7/7 cases) |
| R-013 | should | Not required at T1 test depth (Should item; live browser ducking verified in `L-009`) | na (T1) |
| R-014 | should | Not required at T1 test depth (Should item; 4 CSS bands verified in Chrome in `L-008`) | na (T1) |

## Trim results

| Finding | Result | Commit | Log entry |
| --- | --- | --- | --- |
| T-001 | applied | `5e8d4b3` | `L-012` |
| T-002 | applied | `5b4fc18` | `L-013` |
| T-003 | applied | `a631815` | `L-014` |
| T-004 | applied | `7df440f` | `L-016` |
| T-005 | applied | `2efbaa5` | `L-015` |
| T-006 | applied | `6d739ba` | `L-017` |
| T-007 | applied | `ddd4ca0` | `L-018` |
| TT-001 | applied | `054d519` | `L-019` |
| TT-002 | applied | `12f9390` | `L-020` |
| TC-001 | applied | `63c8b91` | `L-021` |
| TC-002 | applied | `46374e1` | `L-022` |
| TC-003 | applied | `60ef6fc` | `L-023` |
| TC-004 | applied | `4aee15f` | `L-024` |
| TC-005 | applied | `e8d790e` | `L-025` |

## Not touched, and why

- **Unapplied findings**: None (all 14 of 14 findings in `docs/trim/TRIM-REPORT.md` were approved and applied).
- **UNKNOWN items**: None.
- **Untraced / EVIDENCED code kept**: Three user-directed `L-010` behaviors (stage-note stripping + hiding `vocal_direction` in UI cards, `SHOUT_BASELINE_GAIN = 1.0`, and `Sadachbia`/`Charon`/`Vindemiatrix` TTS voice mapping) were classified EVIDENCED rather than SUSPECT and left untouched as promotion candidates for `SPEC.md`.

## Open items

- **Open PROPOSAL (`L-026`)**: Call `stopAllAudio()` inside `source.onerror` in `static/app.js` so unexpected SSE disconnects stop active looping audio just as `service_error` does (`Basis: SPECULATIVE`, `Status: open`).
- **Promotion candidates (from `L-010`, to add to `SPEC.md` in a future requirements update)**:
  1. Strip inline stage notes (`(...)`, `[...]`, `*...*`) from Preacher spoken text and hide `vocal_direction` from UI transcript cards (`app/models.py`, `app/gemini_agents.py`, `static/app.js`).
  2. Play `shout.mp3` at full baseline gain (`1.0`) vs `0.55` for regular organ beds (`static/app.js`).
  3. Concrete Gemini TTS voice mapping (`Sadachbia` Preacher, `Charon` Male, `Vindemiatrix` Female in `app/gemini_agents.py`).
- **Doc drift**:
  1. `SPEC.md` `DC-03` states `spoken_text: string (3..5 sentences)`; sentence count is prompt-directed rather than code-validated.
  2. If movement 7's evaluation triggers a Heat breaker (`<= 2` or `>= 9`), `app/orchestrator.py` emits a closing movement with `movement` clamped to `7` (`DC-03` bound `1..7`), producing two `movement: 7` Preacher cards.
- **Unanswered questions**: None.

## Gate report

<gate_report stage="close_out" date="2026-12-01">
  <check n="1" result="pass">Full test suite is green at HEAD 06fde2f (42 passed, 0 failed, 0 skipped in 1.92s).</check>
  <check n="2" result="pass">All 12 active Must R-IDs (R-001–R-012) are verified by passing observable pytest tests; R-013 and R-014 are Should items outside T1 test depth.</check>
  <check n="3" result="pass">Baseline and final metrics were measured with identical line-counting, git ls-files, and pytest commands.</check>
  <check n="4" result="pass">All 14 findings in TRIM-REPORT.md are applied with commit hashes and matching CHANGE log entries L-012–L-025.</check>
  <check n="5" result="na">All 14 findings were applied; EVIDENCED L-010 items kept untouched are documented under Not touched, and why.</check>
  <check n="6" result="pass">Past log entries L-001–L-026 were only appended; no historical entry was modified or deleted.</check>
  <summary>Closed out Sunday_Service SPEC v0.1 (T1) on trim/2026-12-01 with 14 of 14 approved trim findings applied across 14 atomic commits and logged in L-012–L-025. Source lines dropped from 1956 to 1714 (-242), test lines dropped from 405 to 347 (-58, 20.2% ratio), and all 42 tests pass covering all 12 Must requirements. Open items remaining: PROPOSAL L-026 (stopAllAudio on EventSource.onerror), 3 L-010 promotion candidates for SPEC.md, and 2 minor SPEC doc drifts.</summary>
</gate_report>

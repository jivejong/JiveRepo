Repo HEAD: f6066903c12594ff5863bb4dbc82b32c1af4aeb6
Scope: full
Tier: T1 (SPEC.md, AGENTS.md)
SPEC version: 0.2
Log: present (docs/ENGINEERING_LOG.md)
Lines: source 1786 (app+static 1675, scripts 111), tests 458, ratio 25.6%

## 1. Summary

- **Tier used:** `T1` (`SPEC.md` v0.2 and `AGENTS.md` lock).
- **Documents used:** `SPEC.md`, `AGENTS.md`, `docs/kickoff/DESIGN.md`, `docs/kickoff/PLAN.md`, `docs/ENGINEERING_LOG.md`, `requirements.txt`, `docs/CLOUD_RUN_DEPLOY.md`, and git history (`9898f21`..`f606690`). Legacy pre-kickoff docs (`docs/architecture.md`, `docs/tasks.md`, `docs/handoff.md`, `docs/design_log.md`) were inspected for doc drift only. `.env`, `__pycache__/`, and `.pytest_cache/` were skipped.
- **Static analysis tools (TR2):** `vulture`, `knip`, `ts-prune`, and `depcheck` are not installed in this environment (not installed per TR1/TR2); all reference proofs use `Select-String` (grep) across `app/`, `static/`, `tests/`, and `scripts/`.
- **Classification counts (code units):**
  - `REQUIRED`: 38 (FastAPI routes/handlers, Pydantic/dataclass models, Gemini agent functions/prompts/validators, ElevenLabs TTS client, orchestrator core, Web Audio/DOM UI, 10-track `beats.json`, `Dockerfile`, 6 `requirements.txt` packages)
  - `EVIDENCED`: 0 (runtime)
  - `SUSPECT`: 7 (`T-001`–`T-007`)
  - `UNKNOWN`: 0
- **Classification counts (tests):**
  - `ACCEPTANCE`: 15
  - `ORPHAN`: 0
  - `COUPLED`: 2 (`TT-001`, `TT-003`)
  - `REDUNDANT`: 1 (`TT-002`, excess T1 depth for Should items)
  - `UNCLEAR`: 0
- **Clarity findings (REQUIRED units):** 7 (`TC-001`–`TC-007`)
- **Estimated lines removable:** 206 source lines (`T-001`–`T-007`) + 20 test lines (`TT-001`–`TT-003`) = **226 lines**.

## 2. Code findings

### T-007 Completed spike script `scripts/spike_gemini.py`
Location: scripts/spike_gemini.py:1-111
What: One-off exploration script for completed spike `SP-001` whose findings are already recorded in `docs/kickoff/DESIGN.md` and `docs/ENGINEERING_LOG.md` (`L-006`).
Rule: B7
Why suspect: Grep for `spike_gemini` across `app/`, `static/`, `tests/`, and `scripts/` returned 0 references; excluded from Docker builds via `.dockerignore`. Confirmed removable by user.
Created by: L-006 (53cda00)
Blast radius: None in runtime code, tests, or Docker build.
Risk: Low: Standalone spike script with zero callers.
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 111

### T-001 Single-call-site pass-through agent factories and callback DI indirection
Location: app/main.py:45-92, app/orchestrator.py:23-46
What: Five `get_*` factory functions in `app/main.py` wrap `app.agents.*` solely to bind `_get_client()` and pass them through six single-implementation `Callable` aliases into `stream_battle_events`.
Rule: B2, B3, B5
Why suspect: Grep for `get_verse_generator|get_heat_evaluator|get_security_responder|get_moderator_intro|get_judge_verdict` found 1 call site each (`app/main.py:129-133`) and 0 test references (tests patch `main._genai_client`). Grep for `stream_battle_events` found 1 call site (`app/main.py:127`). None of these factories or callback types are named in `DESIGN.md`.
Created by: L-007 (a3eac15), L-008 (f7bbb49), L-009 (f33a19a), L-011 (d6d0bbe)
Blast radius: `app/main.py` (`battle_events`), `app/orchestrator.py` (`stream_battle_events` and internal helpers); tests unaffected because they patch `main._genai_client` and `tts.httpx.AsyncClient`.
Risk: Low: Internal wiring only; passing `client` directly to `stream_battle_events` and calling `app.agents.*` / `app.tts.synthesize_speech` directly preserves identical runtime and test behavior.
Action: inline
If wrongly removed: R-002, R-003, R-004, R-005, R-006, R-007, R-012, R-013, R-014
Orphan tests: none
Lines: 72

### T-002 Unreachable `battle_complete` SSE listener in browser client
Location: static/app.js:301-308
What: The `battle_complete` EventSource listener can never run because the `verdict` listener (`static/app.js:277-299`) always executes first and calls `activeSource.close()`.
Rule: B7
Why suspect: In `app/orchestrator.py:366-377`, `verdict` is always yielded before `battle_complete` (and on DQ `battle_complete` is never yielded); `static/app.js:297` closes `activeSource` inside the `verdict` listener, making lines 301-308 dead code.
Created by: L-007 (a3eac15), L-008 (f7bbb49)
Blast radius: `static/app.js` only (`tests/test_s002.py:75` inspects the raw SSE stream from FastAPI, not `static/app.js`).
Risk: Low: Removing the dead listener changes no current browser behavior (note: if the user instead wants the final `telemetry_update` and `battle_complete` to reach the browser on safe completion, `verdict` should only close `activeSource` when `outcome === "disqualification"`).
Action: delete
If wrongly removed: R-002
Orphan tests: none
Lines: 8

### T-003 Single-call-site `resolve_voice_id` helper
Location: app/tts.py:22-27
What: `resolve_voice_id` is a 6-line helper called in only one place inside a 23-line function.
Rule: B2
Why suspect: Grep for `resolve_voice_id` across `app/`, `static/`, `tests/`, and `scripts/` returned only its definition (`app/tts.py:22`) and 1 call site (`app/tts.py:39`). Not named in `DESIGN.md`.
Created by: L-011 (d6d0bbe)
Blast radius: `app/tts.py:39` (`synthesize_speech`) only.
Risk: Low: Trivial 2-line inline inside `synthesize_speech`.
Action: inline
If wrongly removed: R-007
Orphan tests: none
Lines: 6

### T-004 Unused `/assets/audio` static mount and redundant `STATIC_DIR.exists()` guard
Location: app/main.py:141-145
What: Mounts `static/audio` a second time at `/assets/audio` (which nothing requests) and wraps static mounts in `exists()` checks that `index()` on line 151 does not guard.
Rule: B7, B4
Why suspect: Grep for `/assets/audio` across `app/`, `static/`, `tests/`, and `scripts/` returned only `app/main.py:145`; `beats.json` and `app/orchestrator.py:20` exclusively serve audio via `/static/audio/`.
Created by: L-007 (a3eac15), L-010 (4c2cd09)
Blast radius: None in code or tests; `docs/kickoff/PLAN.md` S-005 Interfaces mentions `/assets/audio/beats.json` (see Section 4, Doc drift).
Risk: Low: `/static` already serves `static/audio/*` directly.
Action: simplify
If wrongly removed: R-009
Orphan tests: none
Lines: 4

### T-005 Unused `_noop_tts` default callback
Location: app/orchestrator.py:49-50, 304
What: `_noop_tts` is defined as the default for `stream_battle_events(..., tts_fn=...)` but never invoked because the sole caller always passes `synthesize_speech`.
Rule: B7
Why suspect: Grep for `_noop_tts` returned only its definition (`app/orchestrator.py:49`) and default parameter (`app/orchestrator.py:304`); grep for `stream_battle_events` showed only `app/main.py:127`, which always passes `synthesize_speech`.
Created by: L-011 (d6d0bbe)
Blast radius: `app/orchestrator.py` only (automatically eliminated if `T-001` is applied).
Risk: Low: Dead default with zero callers.
Action: delete
If wrongly removed: R-008
Orphan tests: none
Lines: 3

### T-006 Write-only `BattleSession.active` field
Location: app/models.py:140, app/orchestrator.py:381
What: `BattleSession.active` is initialized to `True` and set to `False` in `finally`, but never read anywhere.
Rule: B7
Why suspect: Grep for `\.active\b` across `app/`, `static/`, `tests/`, and `scripts/` returned only the write at `app/orchestrator.py:381`.
Created by: L-007 (a3eac15)
Blast radius: `app/models.py` and `app/orchestrator.py` only.
Risk: Low: No code or test reads `session.active`.
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 2

## 3. Promotion candidates

- **Per-role ElevenLabs voice ID env vars (`app/tts.py:13-27`)**: `ELEVENLABS_VOICE_EAST`, `ELEVENLABS_VOICE_WEST`, `ELEVENLABS_VOICE_SECURITY`, `ELEVENLABS_VOICE_JUDGES`, and `ELEVENLABS_VOICE_MODERATOR` are documented in `docs/kickoff/DESIGN.md` (Assumptions) and `L-011`, but not listed in `SPEC.md` or `docs/CLOUD_RUN_DEPLOY.md`. If these env overrides are part of the intended deployment interface, add them to `SPEC.md` (or `docs/CLOUD_RUN_DEPLOY.md`) rather than deleting them.

## 4. Doc drift

- **Legacy pre-kickoff docs (`docs/architecture.md`, `docs/tasks.md`, `docs/handoff.md`)**: Describe an unbuilt architecture (LangGraph `CypherState`/`ToolNode`, Next.js/React/Tailwind/Framer Motion/GSAP, OpenTelemetry `backend/core/telemetry.py`, ElevenLabs `/stream/with-timestamps` with `eleven_flash_v2_5`, `select_beat`/`set_stage_lighting` tools, `/api/cypher`, `frontend/public/beats/`). None of these exist in the repository; the app implements `SPEC.md` v0.2 and `docs/kickoff/DESIGN.md` (FastAPI + SSE + Vanilla HTML/CSS/JS + direct `asyncio` + `eleven_multilingual_v2`).
- **`docs/kickoff/PLAN.md` (S-005 Interfaces, line 49)**: Claims `/assets/audio/beats.json` as the static manifest interface, whereas `static/audio/beats.json` and `static/app.js` use `/static/audio/` paths exclusively and never fetch `/assets/audio/beats.json`.
- **`docs/design_log.md` (line 71)**: Still lists `SP-001 Result: pending`, whereas `docs/kickoff/DESIGN.md` (line 71) and `L-006` record the completed result.

## 5. Test findings

Test budget: 458 test lines / 1,786 source lines = **25.6%** (27.3% excluding `scripts/spike_gemini.py`), within the B12 35% cap. No `ACCEPTANCE` test is listed below.

### TT-001 Source-string assertion for Mock TTS toggle lock
Location: tests/test_s002.py:79-82
Class: COUPLED
Rule: B10
Tied to: none
Action: rewrite to test behavior
Lines: 4

### TT-002 Test for Should requirements (R-013, R-014) beyond Tier T1
Location: tests/test_s004.py:53-61
Class: REDUNDANT
Rule: T1 (test acceptance criteria of Must items only)
Tied to: none
Action: drop
Lines: 9

### TT-003 Source-string assertion and Should-item test (R-015) beyond Tier T1
Location: tests/test_s006.py:99-105
Class: COUPLED
Rule: B10, T1 (test acceptance criteria of Must items only)
Tied to: none
Action: drop
Lines: 7

## 6. Clarity findings

### TC-001 Oversized `connectEventStream` registers 13 SSE handlers inline
Location: static/app.js:187-321
Rule: CL3
What: `connectEventStream` spans 135 lines with 13 inline event listeners, making the SSE lifecycle hard to scan.
Serves: R-002, R-004, R-005, R-006, R-007, R-009, R-010, R-011, R-012, R-013, R-014
Action: split
Risk: Low: Extracting named handler functions per event preserves identical DOM and audio behavior.
Lines: 135

### TC-002 Oversized and deeply nested `stream_battle_events`
Location: app/orchestrator.py:297-381
Rule: CL3
What: `stream_battle_events` is 85 lines long and nests 5 levels deep (`try` -> `for round_num` -> `for mc` -> `async for` -> `if`), obscuring the phase flow.
Serves: R-002, R-006, R-012, R-013, R-014
Action: split
Risk: Low: Splitting intro, round loop, and judge verdict into phase helpers is covered by `test_s002`–`test_s006`.
Lines: 85

### TC-003 Oversized and deeply nested `_stream_single_verse`
Location: app/orchestrator.py:212-294
Rule: CL3
What: `_stream_single_verse` is 83 lines long, nests 4 levels deep, and repeats the heat-check yield/interrupt block in two branches.
Serves: R-003, R-004, R-005, R-007
Action: split
Risk: Medium: Manages concurrent `heat_task` cancellation and mid-verse interrupt timing.
Lines: 83

### TC-004 `_handle_interrupt` combines Security intervention and DQ verdict
Location: app/orchestrator.py:132-182
Rule: CL2, CL3
What: `_handle_interrupt` is 51 lines long and does two jobs: Security mic-cut handling and Judges disqualification verdict emission.
Serves: R-005, R-006
Action: split
Risk: Low: Both event sequences are verified by `tests/test_s003.py`.
Lines: 51

### TC-005 `_apply_stage_calls` handles beat and lighting validation inline
Location: app/orchestrator.py:62-109
Rule: CL3
What: `_apply_stage_calls` is 48 lines long, mixing beat lookup/error formatting and lighting validation/error formatting in one loop.
Serves: R-009, R-010, R-011
Action: split
Risk: Low: Pure frame-building logic covered by `tests/test_s005.py`.
Lines: 48

### TC-006 Oversized `generate_mc_verse`
Location: app/agents.py:121-169
Rule: CL3
What: `generate_mc_verse` is 49 lines long because the Gemini tool-response follow-up call is built inline.
Serves: R-003, R-009, R-010, R-011
Action: split
Risk: Low: Extracting the tool-response follow-up into a small helper isolates SDK plumbing.
Lines: 49

### TC-007 Oversized `generate_security_intervention`
Location: app/agents.py:201-247
Rule: CL3
What: `generate_security_intervention` is 47 lines long due to the inline Gemini tool-response follow-up call.
Serves: R-005, R-010, R-011
Action: split
Risk: Low: Can reuse the same tool-response follow-up helper as `generate_mc_verse`.
Lines: 47

## 7. Log entries failing TR4 and SPECULATIVE decisions

None. All 12 entries (`L-001`–`L-012`) in `docs/ENGINEERING_LOG.md` have `Status: active`, `Basis: ACTUAL`, and verified evidence; all 5 design decisions (`D-001`–`D-005`) trace to active R-IDs.

## 8. UNKNOWN items

None (`scripts/spike_gemini.py` resolved by user and promoted to `T-007`).

## 9. Gate report

<gate_report stage="trim_review" date="2026-11-29">
  <check n="1" result="pass">Every T, TT, and TC finding includes all required fields and names a baseline (B2-B10), tier (T1), or readability (CL2-CL3) rule.</check>
  <check n="2" result="pass">All 7 SUSPECT findings (T-001..T-007) cite grep (Select-String) output and code-path evidence showing no requirement and no callers.</check>
  <check n="3" result="pass">No unit was marked REQUIRED based on test coverage or code existence; all trace to SPEC R-IDs/constraints or DESIGN decisions.</check>
  <check n="4" result="pass">0 ORPHAN tests found; all 7 code findings list Orphan tests: none.</check>
  <check n="5" result="pass">Test ratio is 25.6% (458/1786, under 35% B12 cap); T1 depth checked (TT-002, TT-003 flagged for Should items); 0 ACCEPTANCE tests flagged.</check>
  <check n="6" result="pass">git status verified: only docs/trim/TRIM-REPORT.md created.</check>
  <summary>Reviewed Rap_Battle (SPEC v0.2, Tier T1) across 1,786 source lines and 458 test lines (25.6% ratio). Found 7 SUSPECT code findings (~206 removable lines: completed spike scripts/spike_gemini.py, 72 lines of single-call-site agent factories and callback DI indirection in app/main.py and app/orchestrator.py, unreachable battle_complete JS listener, single-call-site resolve_voice_id, unused /assets/audio mount, unused _noop_tts, and write-only session.active), 3 test findings (~20 lines: 2 COUPLED source-string checks and 2 Should-item tests beyond T1), and 7 CL2/CL3 clarity findings on oversized functions in app/orchestrator.py, app/agents.py, and static/app.js. Flagged stale pre-kickoff docs under Doc drift. 0 UNKNOWN items remain.</summary>
</gate_report>

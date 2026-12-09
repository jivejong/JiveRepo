Repo HEAD: 0660a9ca757a24b7b5cfbfccd9cd1435f37a01a3
Scope: full
Tier: T1 (SPEC.md, AGENTS.md)
SPEC version: 0.1
Log: present
Lines: source 2489, tests 750, ratio 30%

## 1. Summary

- Tier used: `T1` (`SPEC.md`, `AGENTS.md`).
- Inputs used: `SPEC.md` (v0.1), `AGENTS.md`, `docs/KICKOFF/DESIGN.md`, `docs/KICKOFF/PLAN.md`, `docs/ENGINEERING_LOG.md`, git history (`b68a2a1`, `fe3a744`). Missing: `README.md`, `pyproject.toml`/`requirements.txt`, `package.json`, ADRs, CHANGELOG. Skipped: `.env`, `__pycache__/`, `.pytest_cache/`.
- Analysis tools: `vulture`, `knip`, `ts-prune`, `depcheck`, `ruff`, `flake8`, `pylint`, `eslint`, `pyflakes` not installed (none installed per TR2); used PowerShell `Select-String`, read-only Python AST/export scans (`PYTHONDONTWRITEBYTECODE=1`), and line counts.
- Code classification:
  - REQUIRED: 11 implementation files (`app/__init__.py`, `app/main.py`, `app/sanitizer.py`, `app/orchestrator.py`, `static/index.html`, `static/style.css`, `static/js/main.js`, `static/js/synth.js`, `static/js/scheduler.js`, `static/js/session.js`, `static/js/midi.js`) + minimal Python `.gitignore` (repo hygiene), serving R-001..R-016 and D-001..D-006.
  - EVIDENCED: 0 standalone units outside REQUIRED (all 14 log entries L-001..L-014 trace to active R-IDs/D-IDs; SP-001 spike script is flagged as `T-001`).
  - SUSPECT: 7 code findings (`T-001`..`T-007`), **232 estimated code lines removable**.
  - UNKNOWN: 0 items.
- Test classification (26 test functions across 6 files, 750 lines):
  - ACCEPTANCE: 18 tests kept (518 lines; covers Must items with zero ACCEPTANCE tests flagged).
  - Findings (`TT-001`..`TT-006`): 6 findings (1 ORPHAN, 1 COUPLED + T1, 4 REDUNDANT / T1), **232 estimated test lines removable**.
  - Line ratio breakdown: `750 / 2489 = 30.1%` across all implementation files (`568` `app/*.py` + `207` `scripts/spike_gemini_latency.py` + `1155` `static/js/*.js` + `559` HTML/CSS); `750 / 1930 = 38.9%` on executable Python+JS lines (`43.5%` excluding `scripts/spike_gemini_latency.py`). Applying `T-001`..`T-007` and `TT-001`..`TT-006` brings ratios to `518 / 2257 = 23.0%` all-source and `518 / 1698 = 30.5%` executable Python+JS.
- Clarity findings: 3 findings (`TC-001`..`TC-003`), **10 estimated lines changed**.
- Total estimated lines removable: **464 lines** (232 code + 232 tests).

## 2. Code findings

### T-001 Completed SP-001 spike script left in finished codebase

Location: scripts/spike_gemini_latency.py:1-207
What: Standalone SP-001 latency spike script duplicating Pydantic track schemas, agent prompts, and Gemini client calls now implemented in `app/sanitizer.py` and `app/orchestrator.py`.
Rule: B1, B7
Why suspect: `Select-String` across all `.py`/`.js`/`.mjs`/`.html`/`.css` files returned 0 references to `spike_gemini_latency`; `SPEC.md` requires no CLI benchmark script and `DESIGN.md` Shape excludes it (SP-001 closed in `L-007` and `DESIGN.md` line 85).
Created by: L-007 (`fe3a744`)
Blast radius: None (no imports, routes, or tests reference it; `L-007` and `DESIGN.md` record the measurements and commit `fe3a744` preserves the script in git history).
Risk: Low: 0 runtime or test callers; deleting changes no app behavior.
Action: delete
If wrongly removed: None (no active R-ID depends on this script).
Orphan tests: none
Lines: 207

### T-002 Dead `validate_user_request` helper and unreachable `allow_empty=False` branch on server

Location: app/sanitizer.py:198-206 (call site: app/orchestrator.py:29,268)
What: `validate_user_request(raw, allow_empty=False)` checks `isinstance(raw, str)`, non-empty input, and `len(trimmed) > 200`, none of which can trigger at its sole production call site.
Rule: B4, B5, B7
Why suspect: `Select-String` found 1 production call (`app/orchestrator.py:268`), which always passes `allow_empty=True` on `req.user_request` already validated as `str` with `max_length=200` by `BlackboardRequest` (`app/sanitizer.py:67`); `allow_empty=False` has 0 production callers (only `tests/test_sanitizer.py:122,126`).
Created by: L-009 (`fe3a744`)
Blast radius: `app/orchestrator.py:29,268` (replace with `req.user_request.strip()`), `tests/test_sanitizer.py:15,119-127`.
Risk: Low: `BlackboardRequest` enforces `str` and `max_length=200` at the FastAPI boundary, and `static/js/session.js:3-12` enforces trimmed 1..200 chars on user text submission (R-007).
Action: inline
If wrongly removed: R-007 (only if a future non-FastAPI caller invoked `stream_cycle_events` without `BlackboardRequest` validation or expected `/api/cycle` to reject empty requests).
Orphan tests: tests/test_sanitizer.py::test_r007_validate_user_request_rejects_invalid, lines 126-127 of tests/test_sanitizer.py::test_r007_validate_user_request_accepts_trimmed_and_caps_band_note
Lines: 10

### T-003 Defensive reflection helper `_close_client` for `genai.Client` teardown

Location: app/orchestrator.py:252-259 (call site: app/orchestrator.py:298)
What: Single-call-site helper `_close_client` probes `client.aio.aclose` and `client.close` via `getattr`/`callable` even though `stream_cycle_events` instantiates `genai.Client` directly on line 271.
Rule: B2, B4
Why suspect: `Select-String` found 1 call site (`app/orchestrator.py:298`), `DESIGN.md` does not name `_close_client`, and installed `google-genai` `Client` (plus `_FakeClient` in `tests/test_orchestrator_sse.py:50-62`) unconditionally provides `aio.aclose` and `close` (`hasattr` check: both `True`).
Created by: L-010 (`fe3a744`)
Blast radius: `app/orchestrator.py:298` (`finally:` block of `stream_cycle_events`); `tests/test_orchestrator_sse.py` already defines both methods on `_FakeClient`.
Risk: Low: inlining `await client.aio.aclose()` and `client.close()` keeps `stream_cycle_events` at 38 lines with identical cleanup behavior.
Action: inline
If wrongly removed: R-002 (only if a future custom test stub omitted `aio.aclose` or `close`).
Orphan tests: none
Lines: 7

### T-004 Dead `BaseModel` branch and `_MISSING` sentinel in `_read_field`

Location: app/sanitizer.py:19,89-94
What: `_read_field` handles `isinstance(obj, BaseModel)` and returns a `_MISSING` sentinel even though every sanitizer caller passes plain JSON `dict`s or `None`.
Rule: B4, B7
Why suspect: All callers of `sanitize_drums`, `sanitize_bass`, and `sanitize_keys` (`app/orchestrator.py:129,154,185` via `json.loads`, `tests/test_sanitizer.py:40-116`) pass `dict` or `None`, never `BaseModel`; every caller of `_read_field` checks `isinstance(..., list|int|str)` or membership in `VALID_KEYS_STYLES`, all of which reject `None`.
Created by: L-009 (`fe3a744`)
Blast radius: Internal to `app/sanitizer.py` (`_read_bars`, `sanitize_drums`, `_sanitize_bass_event`, `_sanitize_keys_event`, `sanitize_keys`).
Risk: Low: simplifying `_read_field(obj, name)` to `return obj.get(name) if isinstance(obj, dict) else None` preserves identical behavior on every `dict` and non-`dict` input.
Action: simplify
If wrongly removed: R-005, R-010 (only if a future caller passed a `BaseModel` instance directly to `sanitize_*`).
Orphan tests: none
Lines: 4

### T-005 Redundant `autoJamCap` option/validation/field and `getCurrentBar` guard in `session.js`

Location: static/js/session.js:45,59,70,75,238,259
What: `createSessionController` accepts an `autoJamCap` constructor option unused in production, re-validates `cap >= 1` already validated at the boundary, emits unused `autoJamCap` in `onCycleStateChange`, and guards `scheduler.getCurrentBar ? ... : 0` despite `createScheduler` always providing `getCurrentBar`.
Rule: B4, B5, T1
Why suspect: `Select-String` shows `static/js/main.js:180` omits `autoJamCap` and ignores `autoJamCap` in `renderCycleState` (`main.js:154`), `app/main.py:18-26` and `static/js/main.js:172` already validate integer `>= 1` at the boundary, and `static/js/scheduler.js:112` unconditionally returns `getCurrentBar`.
Created by: L-012 (`fe3a744`)
Blast radius: `static/js/session.js:45,59,70,75,238,259`; `tests/test_session_scheduler.mjs:202` (call `session.setAutoJamCap(2)` after construction instead of constructor arg).
Risk: Low: production callers always pass `createScheduler()` and update cap via `setAutoJamCap` from `loadConfig`.
Action: simplify
If wrongly removed: R-009, R-016 (only if an internal caller passed an invalid cap directly to `setAutoJamCap` or omitted `getCurrentBar` on a scheduler object).
Orphan tests: none
Lines: 3

### T-006 Unused `BassTrack` import in `app/orchestrator.py`

Location: app/orchestrator.py:16
What: `BassTrack` is imported from `app.sanitizer` but never referenced in `app/orchestrator.py`.
Rule: B7
Why suspect: Python AST import scan reported `UNUSED IMPORTS in app\orchestrator.py: [('BassTrack', 12)]` and `Select-String` for `BassTrack` returned only line 16 in `app/orchestrator.py`.
Created by: L-010 (`fe3a744`)
Blast radius: None (`app/orchestrator.py:16` only).
Risk: Low: removing an unreferenced import has zero runtime effect.
Action: delete
If wrongly removed: None (unreferenced).
Orphan tests: none
Lines: 1

### T-007 Unused `export` keywords on internal JS helpers and constant

Location: static/js/synth.js:75, static/js/midi.js:10, static/js/session.js:1,3,29
What: Five internal symbols (`pitchToHz`, `pitchToMidi`, `MAX_REQUEST_LEN`, `validateUserRequest`, `extractSseEvents`) carry `export` with zero production importers.
Rule: B7
Why suspect: Export scan across `static/js/*.js` and `tests/*.mjs` found 0 external references to `pitchToHz`, `pitchToMidi`, `MAX_REQUEST_LEN`, and `extractSseEvents`; `validateUserRequest` is imported only by `tests/test_session_scheduler.mjs:5` for assertions duplicated on lines 158-160 (`TT-006`).
Created by: L-008, L-011, L-012, L-014 (`fe3a744`)
Blast radius: `static/js/synth.js:75`, `static/js/midi.js:10`, `static/js/session.js:1,3,29`, and `tests/test_session_scheduler.mjs:5,146-148` (paired with `TT-006`).
Risk: Low: dropping `export` keeps all five symbols module-local with zero runtime impact.
Action: simplify
If wrongly removed: None (no production module imports any of these symbols).
Orphan tests: none
Lines: 0

## 3. Promotion candidates

- **Queuing prompts submitted while a cycle is already in-flight or staged during Bar 1–2** (`static/js/session.js:239`): `SPEC.md` R-016 specifies queuing only for Bar 3–4 submissions; queuing during `inFlight || staged` prevents silently dropping rapid Bar 1–2 prompts. Recommend adding to R-016 in `SPEC.md` rather than deleting.
- **Re-arming Auto-Jam after cap exhaustion** (`static/js/session.js:256`): clicking the Auto-Jam toggle when `autoJamRemaining === 0` resets remaining cycles to `autoJamCap` and starts a new capped batch; `SPEC.md` R-009 does not specify post-exhaustion re-enabling. Recommend clarifying in R-009.
- **Stage Chatter DOM cap (`MAX_CHATTER_ITEMS = 30`)** (`static/js/main.js:78,113-115`): bounds chatter feed height/memory during long sessions; not stated in R-012. Recommend keeping or noting in R-012.

## 4. Doc drift

- **`DESIGN.md` D-006 vs. server validation (`app/sanitizer.py:67`, `app/orchestrator.py:268`)**: D-006 states `1..200` trimmed chars on user text requests are enforced "on both client and server". On the server, `POST /api/cycle` allows empty/whitespace `user_request` (`allow_empty=True` for Evolve/Auto-Jam) and `BlackboardRequest` checks raw `max_length=200` before trimming, so a 201-char whitespace-padded prompt with <=200 trimmed chars passes client validation (`static/js/session.js:3-12`) but fails FastAPI validation with HTTP 422.
- **Missing dependency manifest / `README.md`**: `DESIGN.md` Assumptions assumes `fastapi`, `uvicorn`, `google-genai`, and `python-dotenv` are installed, but no `requirements.txt`/`pyproject.toml` or `README.md` exists yet (`README.md` is generated at T1 close-out).

## 5. Test findings

### TT-001 External Web MIDI router tests for Should requirement R-015

Location: tests/test_midi_router.mjs:1-98
Class: REDUNDANT
Rule: T1
Tied to: none
Action: drop
Lines: 98

### TT-002 Synth mute and master volume tests for Should requirements R-013 and R-014 asserting internal GainNode wiring

Location: tests/test_synth_mixer.mjs:1-92
Class: COUPLED
Rule: B10, T1
Tied to: none
Action: drop
Lines: 92

### TT-003 Mid-cycle request queuing test for Should requirement R-016

Location: tests/test_session_scheduler.mjs:171-194
Class: REDUNDANT
Rule: T1
Tied to: none
Action: drop
Lines: 24

### TT-004 Orphan server `validate_user_request` tests

Location: tests/test_sanitizer.py:119-127
Class: ORPHAN
Rule: B11
Tied to: T-002
Action: delete with its code
Lines: 8

### TT-005 Missing `GEMINI_API_KEY` server-config failure-mode test

Location: tests/test_orchestrator_sse.py:178-183
Class: REDUNDANT
Rule: T1
Tied to: none
Action: drop
Lines: 6

### TT-006 Redundant direct `validateUserRequest` loop inside R-007 test

Location: tests/test_session_scheduler.mjs:5,146-148
Class: REDUNDANT
Rule: B11
Tied to: T-007
Action: drop
Lines: 4

## 6. Clarity findings

### TC-001 Nested ternary for Evolve button label

Location: static/js/main.js:156
Rule: CL6
What: Nested ternary `inFlight ? "EVOLVING..." : (staged ? "STAGED..." : "EVOLVE")` packs three button states into one line.
Serves: R-008
Action: rewrite plainly
Risk: Low: replacing with an `if`/`else if`/`else` block produces identical button labels.
Lines: 5

### TC-002 Redundant `(asyncio.TimeoutError, Exception)` catch clause

Location: app/orchestrator.py:248
Rule: CL6
What: Catching `(asyncio.TimeoutError, Exception)` is redundant because `asyncio.TimeoutError` subclasses `Exception`, misleading a reader into thinking timeouts are handled differently.
Serves: R-004, R-005
Action: rewrite plainly
Risk: Low: simplifying to `except Exception:` catches the exact same exceptions.
Lines: 1

### TC-003 Meaningless names `info` and `data`

Location: static/js/main.js:151, static/js/synth.js:88-90
Rule: CL1
What: Callback argument `info` (`onBarOneStepZero: (info) => ...`) and noise buffer variable `data` (`const data = buffer.getChannelData(0)`) use CL1-disallowed generic names instead of problem-domain terms (`downbeat`, `samples`).
Serves: R-001, R-003
Action: rename
Risk: Low: local parameter/variable renames with no interface change.
Lines: 4

## 7. Log entries that failed TR4, SPECULATIVE decisions, and the code each one produced

None. All 14 entries in `docs/ENGINEERING_LOG.md` (`L-001`..`L-014`) are `Status: active`, `Basis: ACTUAL`, and their cited files, scripts, and test counts exist and match. All 6 design decisions (`D-001`..`D-006`) trace to active R-IDs (0 SPECULATIVE).

## 8. UNKNOWN items

None.

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-08">
  <check n="1" result="pass">Every T, TT, and TC finding includes all required fields and names a baseline, tier, or readability rule.</check>
  <check n="2" result="pass">All 7 SUSPECT findings (T-001..T-007) cite Select-String, Python AST, export scan, or hasattr evidence showing no requirement or production caller.</check>
  <check n="3" result="pass">No unit was marked REQUIRED based on test coverage or code existence; validate_user_request was flagged despite unit tests.</check>
  <check n="4" result="pass">The sole ORPHAN test finding (TT-004) is listed under T-002 Orphan tests.</check>
  <check n="5" result="pass">Test ratio computed (30% all-source; 38.9% executable Python+JS), T1 test depth enforced against Should items/failure modes, and 0 ACCEPTANCE tests flagged.</check>
  <check n="6" result="pass">git status verified to show only docs/trim/TRIM-REPORT.md created.</check>
  <summary>Reviewed Agentic_MIDI_Band (SPEC v0.1, T1) across 2,489 source lines and 750 test lines. Found 7 SUSPECT code findings (232 lines removable, led by the completed 207-line SP-001 spike script and dead server validate_user_request helper), 6 test findings (232 lines removable, mainly Should-item tests for R-013..R-016 and a B10 GainNode test), and 3 clarity findings (10 lines changed). All 14 engineering log entries passed TR4 and 0 items were left UNKNOWN.</summary>
</gate_report>

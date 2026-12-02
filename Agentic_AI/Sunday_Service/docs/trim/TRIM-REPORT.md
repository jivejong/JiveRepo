Repo HEAD: 2d290f2b8bc4c118e16607e349d915d97bbc1c55
Scope: full
Tier: T1 (SPEC.md / AGENTS.md)
SPEC version: 0.1
Log: present
Lines: source 1956, tests 405, ratio 20.7%

## 1. Summary

- **Tier used**: `T1` (from `SPEC.md` and `AGENTS.md`).
- **Documents used**: `SPEC.md`, `docs/KICKOFF/DESIGN.md`, `docs/KICKOFF/PLAN.md`, `docs/ENGINEERING_LOG.md`, `AGENTS.md`, `pyproject.toml`, `requirements.txt`, `tests/` (5 files), and git log (9 commits). Not present: README, ADRs, CHANGELOG, issue/TODO files, coverage reports. Skipped: `.env`.
- **Analysis tools**: `vulture`, `knip`, `ts-prune`, `depcheck`, `ruff`, `flake8`, `mypy`, and `eslint` are not installed; evidence uses `git grep`, Python stdlib `ast`, and read-only Pydantic verification.
- **Line counts**: source `1956` (`app/` 899, `static/` 877, `scripts/spike_gemini.py` 180; production-only `app/` + `static/` = 1776), tests `405` (`20.7%` whole-repo, `22.8%` production-only — below the `35%` `B12` cap).
- **Code classifications**: REQUIRED `67`, EVIDENCED `3`, SUSPECT `7` (`T-001`–`T-007`), UNKNOWN `0`.
- **Test classifications**: ACCEPTANCE `17` (41 cases), COUPLED `2` (`TT-001`–`TT-002`), ORPHAN `0`, REDUNDANT `0`, UNCLEAR `0`.
- **Clarity findings**: `5` (`TC-001`–`TC-005`) on REQUIRED units.
- **Estimated lines removable**: `218` total (`204` code: `180` throwaway spike script + `24` production lines; `14` test lines). Approving `TC-005` also deduplicates ~`75` repeated test-stub lines.

## 2. Code Findings

### T-001 Delete throwaway SP-001 Gemini spike script
Location: scripts/spike_gemini.py:1-180
What: Standalone 180-line spike script duplicating `load_api_key`, `_extract_audio_part`, and `_extract_audio_tokens` with stale pre-`L-010` voice names (`Charon`/`Puck`/`Kore`).
Rule: B1 (and B7)
Why suspect: `SPEC.md` contains no requirement for a CLI probe script; `docs/KICKOFF/DESIGN.md:49` and `docs/KICKOFF/PLAN.md:5,20` explicitly designate it a throwaway spike script; `git grep -n "spike_gemini" Agentic_AI/Sunday_Service` returned zero references in `app/`, `static/`, `tests/`, or `Dockerfile` (excluded in `.dockerignore:8`), matching only historical doc records (`L-004`, `DESIGN.md`, `PLAN.md`).
Created by: L-004 (6a045d6)
Blast radius: None; excluded from Docker image, unimported by app and tests, and preserved in git history (`6a045d6`) with results recorded in `DESIGN.md:50` and `L-004`.
Risk: Low: Unreferenced throwaway script outside runtime and test paths.
Action: delete
If wrongly removed: None (`R-001`–`R-014` do not depend on `scripts/spike_gemini.py`).
Orphan tests: none
Lines: 180

### T-002 Remove redundant client-side ServiceReveal validation
Location: static/app.js:250-257
What: Re-validates `outcome`, `mood`, `secret_reason`, `summary`, and `turn_scores` in `renderReveal` after the backend has already validated `ServiceReveal` via Pydantic.
Rule: B4 (and T1 tier rule: validate external input at the boundary; trust internal data)
Why suspect: `app/orchestrator.py:125-133,262-268` validates every reveal through `ServiceReveal.model_validate` and emits `error` (never `service_reveal`) on failure; `git grep -n "renderReveal" Agentic_AI/Sunday_Service` shows its sole caller is the same-origin `service_reveal` SSE handler (`static/app.js:325`).
Created by: L-007 (ffea84b)
Blast radius: `static/app.js:249-274` (`renderReveal` only); `tests/test_breakers_reveal.py` verifies `R-012` at `run_service`.
Risk: Low: Backend `ServiceReveal` (`app/models.py:138-148`) enforces the identical constraints before emitting `service_reveal`.
Action: delete
If wrongly removed: R-012 (only if the server bypassed `ServiceReveal.model_validate` and emitted malformed `service_reveal` payloads).
Orphan tests: none
Lines: 8

### T-003 Remove redundant `_normalize_int` float-to-int helper
Location: app/gemini_agents.py:102-105,117-119
What: Single-call-site helper and loop converting whole-number floats (`3.0 -> 3`) on `substance_score` and `resonance_score` before Pydantic validation.
Rule: B4 (and B2)
Why suspect: `git grep -n "_normalize_int" Agentic_AI/Sunday_Service` found only one call site (`app/gemini_agents.py:119`); read-only Pydantic check confirmed `CongregationToolFeedback` already coerces `3.0`/`4.0` to `int` (`3`, `4`) and rejects `3.5` (`int_from_float`). No SPEC requirement or log entry cites `_normalize_int`.
Created by: L-006 (a82effc)
Blast radius: `app/gemini_agents.py:108-120` (`_parse_congregation_calls`) feeding `CongregationToolFeedback.model_validate` in `app/orchestrator.py:100`.
Risk: Low: Pydantic v2 non-strict `int` validation already provides identical behavior.
Action: delete
If wrongly removed: R-005 (only if `CongregationToolFeedback` switched to `strict=True` and Gemini returned JSON floats for integer scores).
Orphan tests: none
Lines: 7

### T-004 Inline pass-through wrapper `handleQueuedEvent`
Location: static/app.js:340-343,349
What: Single-call-site wrapper function whose body only looks up `EVENT_HANDLERS[type]` and forwards `data`.
Rule: B3 (and B2)
Why suspect: `git grep -n "handleQueuedEvent" Agentic_AI/Sunday_Service` found only one call site (`static/app.js:349` inside 8-line `drainQueue`); not named in `DESIGN.md` and not split out under `CL2`/`CL3`.
Created by: L-005 (51d9540)
Blast radius: `static/app.js:345-352` (`drainQueue` only); no tests call it.
Risk: Low: Pure 4-line local inline inside `drainQueue`.
Action: inline
If wrongly removed: R-009 / R-010 (only if inlining omitted `await` in `drainQueue`).
Orphan tests: none
Lines: 4

### T-005 Remove redundant `.stage.eruption` class toggle and CSS selector
Location: static/app.js:83,88; static/styles.css:217
What: Toggles a `.eruption` class on `#stage` under the exact same condition as `stage.dataset.band = "shout"` and duplicates `.stage[data-band="shout"]` in CSS.
Rule: B7 (and B1)
Why suspect: `git grep -n "eruption" Agentic_AI/Sunday_Service` confirms `.eruption` is toggled only when `band === "shout"` (`static/app.js:88`), shares the identical CSS rule block with `.stage[data-band="shout"]` (`static/styles.css:217-222`), and is queried by no JS or test.
Created by: L-007 (ffea84b), superseded by L-008 (9dcacbd)
Blast radius: `static/app.js:79-89` (`applySanctuaryBand`) and `static/styles.css:217-222`; `#eruption-banner` (`R-007`) is separate and unaffected.
Risk: Low: `.stage[data-band="shout"]` already applies the exact same styles.
Action: delete
If wrongly removed: R-007 / R-014 (only if `stage.dataset.band` stopped being set to `"shout"`).
Orphan tests: none
Lines: 3

### T-006 Remove unused `client` parameter from `GeminiAgentAdapter.__init__`
Location: app/gemini_agents.py:188-189
What: Accepts an optional `client: genai.Client | None = None` injection parameter that no caller or test ever supplies.
Rule: B5
Why suspect: `git grep -n "GeminiAgentAdapter" Agentic_AI/Sunday_Service` shows the only instantiation is `GeminiAgentAdapter()` with zero arguments (`app/main.py:25`), and all tests pass stub adapters rather than injecting `genai.Client`.
Created by: L-006 (a82effc)
Blast radius: `app/gemini_agents.py:188-194` only (`app/main.py:25` passes no arguments).
Risk: Low: Zero callers pass `client`.
Action: simplify
If wrongly removed: None (`R-001`–`R-014` unaffected; tests override `get_agent_adapter` or pass stub adapters to `run_service`).
Orphan tests: none
Lines: 1

### T-007 Remove unused `env_path` parameter from `load_api_key`
Location: app/gemini_agents.py:61
What: Accepts an optional `env_path: Path = ENV_PATH` parameter whose value never varies across the codebase.
Rule: B5
Why suspect: `git grep -n "load_api_key" Agentic_AI/Sunday_Service` shows the sole production call site is `load_api_key()` with zero arguments (`app/gemini_agents.py:193`), and no test calls `load_api_key`.
Created by: L-006 (a82effc)
Blast radius: `app/gemini_agents.py:61-66` only.
Risk: Low: Zero callers pass `env_path`.
Action: simplify
If wrongly removed: None (`R-001`–`R-014` unaffected).
Orphan tests: none
Lines: 1

## 3. Promotion Candidates

All three items are EVIDENCED by `L-010` (`Basis: ACTUAL`, user instruction 2026-12-01) and should be added to `SPEC.md` through the requirements stage rather than deleted:

1. **Strip inline stage notes from Preacher spoken text and hide `vocal_direction` in UI cards** (`app/models.py:45-47,91`, `app/gemini_agents.py:358`, `static/app.js:298`): `SPEC.md` `R-004` / `R-009` / `DC-03` do not state that parenthetical/bracketed/asterisked stage directions must be stripped or that `vocal_direction` must stay hidden from UI transcript cards.
2. **Play Shout eruption track at full baseline gain (`1.0` vs `0.55` for regular organ beds)** (`static/app.js:3,317`): `SPEC.md` `R-007` / `R-013` mention baseline volume and 40% auto-ducking but do not specify separate baselines for organ beds vs `shout.mp3`.
3. **Specific Gemini TTS prebuilt voice mapping (`Sadachbia` Preacher, `Charon` Male, `Vindemiatrix` Female)** (`app/gemini_agents.py:21-25`): `SPEC.md` `R-009` and constraints specify only "distinct prebuilt voices", not these concrete voice IDs.

## 4. Doc Drift

1. **3–5 sentence length (`SPEC.md` `R-004`, `R-006`, `R-007`, `DC-03`)**: `DC-03` specifies `spoken_text: string (3..5 sentences)`, but `PreacherMovementRecord` (`app/models.py:81-92`) only validates non-empty text; sentence count is requested in the LLM prompt (`app/gemini_agents.py:270`) and not enforced in code.
2. **Movement-7 breaker numbering (`SPEC.md` `R-003`, `R-006`, `R-007`, `DC-03`)**: If movement 7's Congregation evaluation drops Heat to `<= 2` or raises it to `>= 9`, `app/orchestrator.py:229-230,255` emits an 8th Preacher closing turn (`benediction` or `shout_climax`) with `movement` clamped to `7` (`min(last_movement + 1, MAX_MOVEMENTS)`) to satisfy `DC-03` (`1..7`), producing two `movement: 7` Preacher cards despite `R-003`'s 7-turn cap.

## 5. Test Findings

### TT-001 Drop source-grepping JS test covering Should item R-013
Location: tests/test_tts_telemetry.py:90-94
Class: COUPLED
Rule: B10 (and T1 tier rule: test acceptance criteria of Must items through observable behavior only)
Tied to: none
Action: drop
Lines: 6

### TT-002 Rewrite internal constant and model-validator test to assert observable behavior
Location: tests/test_tts_telemetry.py:80-87
Class: COUPLED
Rule: B10 (and B11)
Tied to: none
Action: rewrite to test behavior
Lines: 8

## 6. Clarity Findings

### TC-001 Split `_run_regular_turns` (47 lines, mixed responsibilities)
Location: app/orchestrator.py:185-231
Rule: CL3 (and CL2)
What: Spans 47 lines (over the ~40-line cap) and mixes preacher emission, congregation evaluation/error handling, `TurnScore` recording, callout TTS attachment, telemetry emission, and breaker checking while returning a 6-tuple.
Serves: R-003, R-004, R-005, R-006, R-007, R-009, R-011
Action: split
Risk: Low: Internal refactor covered by `tests/test_orchestrator.py`, `tests/test_breakers_reveal.py`, and `tests/test_tts_telemetry.py`.
Lines: 30

### TC-002 Split `generate_preacher_movement` (45 lines, prompt assembly + API/tool dispatch)
Location: app/gemini_agents.py:244-288
Rule: CL3 (and CL2)
What: Spans 45 lines (over the ~40-line cap) because it builds the multi-part movement prompt and configures/invokes Gemini plus tool-call follow-up in one method.
Serves: R-003, R-004, R-008
Action: split
Risk: Low: Pure helper extraction (`_build_preacher_prompt`) preserving exact prompt and API behavior.
Lines: 25

### TC-003 Simplify `run_service` (44 lines) and 13-parameter `_finish_service` state threading
Location: app/orchestrator.py:234-315
Rule: CL3
What: `run_service` spans 44 lines (over the ~40-line cap) largely because 13 positional arguments and a 6-tuple return are manually threaded between `run_service`, `_run_regular_turns`, and `_finish_service`.
Serves: R-002, R-003, R-006, R-007, R-012
Action: rewrite plainly
Risk: Low: Private `@dataclass` session state inside `app/orchestrator.py`; public `run_service` signature and SSE events stay unchanged.
Lines: 45

### TC-004 Split `startStream` (41 lines, stream setup + listener registration)
Location: static/app.js:378-418
Rule: CL3 (and CL2)
What: Spans 41 lines (over the ~40-line cap), combining stage reset and `EventSource` creation with registering three separate event listener groups.
Serves: R-001, R-009, R-010
Action: split
Risk: Low: Local extraction (`bindStreamListeners`) in `static/app.js` with identical listener behavior.
Lines: 20

### TC-005 Deduplicate five repeated fake Gemini adapters across test modules
Location: tests/test_validation.py:9-27; tests/test_orchestrator.py:7-30; tests/test_breakers_reveal.py:7-31; tests/test_organ_catalog.py:11-37; tests/test_tts_telemetry.py:15-41
Rule: CL5
What: Repeats the same 4-to-5-method fake `GeminiAgentAdapter` implementation across five separate test files (~110 lines of boilerplate).
Serves: R-001, R-002, R-003, R-004, R-005, R-006, R-007, R-008, R-009, R-010, R-011, R-012
Action: deduplicate
Risk: Low: Consolidating into one configurable test fake in `tests/conftest.py` keeps all test assertions unchanged.
Lines: 75

## 7. Log Entries Failing TR4 and Speculative Decisions

- **Log entries failing TR4**: None. All 11 entries (`L-001`–`L-011`) have `Status: active`, `Basis: ACTUAL`, and verified evidence.
- **SPECULATIVE decisions**: None. All 3 design decisions (`D-001`–`D-003`) carry `Basis: ACTUAL` and trace to active R-IDs.

## 8. UNKNOWN Items

- None.

## 9. Gate Report

<gate_report stage="trim_review" date="2026-12-01">
  <check n="1" result="pass">Every T, TT, and TC finding includes all required fields and names a baseline, tier, or readability rule.</check>
  <check n="2" result="pass">Every SUSPECT finding (T-001–T-007) cites git grep and/or read-only Pydantic verification showing no requirement and no callers.</check>
  <check n="3" result="pass">No unit was marked REQUIRED based on code existence or test presence; all 67 REQUIRED units trace to SPEC R-IDs/DCs/constraints and 3 EVIDENCED units trace to L-010.</check>
  <check n="4" result="na">Zero ORPHAN tests found; all code findings explicitly list Orphan tests: none.</check>
  <check n="5" result="pass">Test ratio is 20.7% whole-repo (22.8% production-only), under the 35% B12 cap; T1 depth flagged R-013 in TT-001; no ACCEPTANCE test is a finding.</check>
  <check n="6" result="pass">git status shows only Agentic_AI/Sunday_Service/docs/trim/TRIM-REPORT.md added.</check>
  <summary>Audited Agentic_AI/Sunday_Service (T1, SPEC v0.1, HEAD 2d290f2) across 1956 source lines and 405 test lines (20.7% ratio). Found 7 SUSPECT code units (~204 removable lines, led by 180-line throwaway scripts/spike_gemini.py plus 24 lines of redundant validation, coercion, wrapper, CSS, and unused parameters), 2 COUPLED test findings (~14 lines, including JS source-grepping on Should item R-013), 5 CL2/CL3/CL5 clarity findings on REQUIRED code/tests, 3 L-010 promotion candidates, and 2 minor SPEC doc drifts. Zero TR4 failures, zero SPECULATIVE decisions, and zero UNKNOWN items.</summary>
</gate_report>

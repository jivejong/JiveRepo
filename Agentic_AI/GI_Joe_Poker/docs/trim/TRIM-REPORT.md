# Trim Review Report: GI_Joe_Agentic_Poker

Repo HEAD: 8259e5118f6819a4b8d2f212e50baffbe0db069c
Scope: full
Tier: T1 (SPEC.md, AGENTS.md)
SPEC version: 0.5
Log: present (docs/ENGINEERING_LOG.md, L-001 to L-056)
Lines: source 2119 (app 1217, static 861, spikes 41), tests 696, ratio 33%

> Note (TR2): `vulture`, `knip`, `ts-prune`, `depcheck`, `ruff`, `flake8`, and `mypy` are not installed in this environment and were not installed. Evidence below comes from Python AST/regex reference scans, `Select-String`, and `git grep`.

## 1. Summary

- **Tier used:** T1 (`SPEC.md` line 14, `AGENTS.md` line 5; `<deviation>none</deviation>`).
- **Documents used:** `SPEC.md` (v0.5), `AGENTS.md`, `docs/KICKOFF/DESIGN.md`, `docs/KICKOFF/PLAN.md`, `docs/ENGINEERING_LOG.md`, `requirements.txt`, git log. Absent: `README.md`, ADRs, `CHANGELOG`, issue/TODO files. Skipped: `.env`, `.venv/`, `__pycache__/`, `.pytest_cache/`.
- **Code classifications:**
  - `REQUIRED`: 7 backend modules (`app/models.py`, `app/engine.py`, `app/isolation.py`, `app/agents.py`, `app/llm_client.py`, `app/roster.py`, `app/main.py`), 4 static files (`static/index.html`, `static/app.js`, `static/pit.css`, `static/gi_joe.json`), `.gitignore` (minimal 4-line stack hygiene), and all 7 pinned dependencies in `requirements.txt` (`fastapi`, `uvicorn`, `treys`, `google-genai`, `python-dotenv`, `pytest`, `httpx`).
  - `EVIDENCED`: 9 units backed by active `ACTUAL` log entries (`requirements.txt` L-030; `rename_duplicates` L-032; `REQUEST_TIMEOUT_MS` L-040; extra custom-profile & built-in caps L-052; Forge delete character L-053; `ForgedPersona` L-045 & `ReflectionReply`/`OpponentRead` L-043; `control_table`/`hand_audit` 409 edge checks L-027/L-029; current-hand-only `public_history` L-051; fallback cause string L-031).
  - `SUSPECT`: 3 findings (`T-001` to `T-003`).
  - `UNKNOWN`: 0.
- **Test classifications (35 test functions / 52 parametrized cases in `tests/test_table.py`):**
  - `ACCEPTANCE`: 32 test functions (all Must items `R-001` to `R-011`; 0 findings).
  - `COUPLED` / T1 beyond-tier: 2 (`TT-001`, `TT-003`).
  - `REDUNDANT` / T1 beyond-tier: 1 (`TT-002`).
  - `ORPHAN`: 0.
  - `UNCLEAR`: 0.
- **Clarity findings on kept code:** 4 (`TC-001` to `TC-004`).
- **Estimated lines removable:** 43 source lines (`T-001` to `T-003`) + 54 test lines (`TT-001` to `TT-003`) = **97 lines** (plus ~33 lines refactored in place for `TC-001` to `TC-004`).

## 2. Code findings

### T-001 Leftover throwaway spike script `spikes/sp001_gemini.py`

Location: spikes/sp001_gemini.py:1-41
What: Throwaway SP-001 verification script remains in the repository after its findings were recorded and production Gemini calls moved to `app/llm_client.py`.
Rule: B7 (and B1)
Why suspect: `PLAN.md:28` marks `spikes/` as `(throwaway)` and `SPEC.md:149` constrains `google-genai` to a single `llm_client.py` module; `Select-String -Path app/*,static/*,tests/* -Pattern "sp001|spikes"` returned 0 references.
Created by: 5d909440befea7ee5e02a6ce14efe26f8460edf8 (L-011)
Blast radius: None; zero imports or callers in `app/`, `static/`, or `tests/`.
Risk: Low: SP-001 results are already recorded verbatim in `docs/KICKOFF/DESIGN.md` (SP-001 Result) and `docs/ENGINEERING_LOG.md` (L-011).
Action: delete
If wrongly removed: none (no active R-ID depends on `spikes/sp001_gemini.py`).
Orphan tests: none
Lines: 41

### T-002 Stray un-dotted `gitignore` file

Location: gitignore:1
What: Root-level file named `gitignore` (no leading dot) containing `*.env` sits alongside `.gitignore`.
Rule: B7 (and B1)
Why suspect: Git ignores files named `gitignore` without a leading dot, `.gitignore` already ignores `.env`, and `Select-String -Path app/*,static/*,tests/*,docs/*,SPEC.md,AGENTS.md -Pattern "gitignore"` returned 0 matches.
Created by: 5d909440befea7ee5e02a6ce14efe26f8460edf8
Blast radius: None.
Risk: Low: completely inert file; `.gitignore` remains untouched and already lists `.env`.
Action: delete
If wrongly removed: none.
Orphan tests: none
Lines: 1

### T-003 Unused `position: relative;` declaration on `.bubble`

Location: static/pit.css:249
What: `.bubble` sets `position: relative;` even though neither `.bubble::before` (`display: block`) nor any descendant uses absolute positioning or `z-index`.
Rule: B7
Why suspect: Full scan of `static/pit.css` for `position` and `z-index` found only `body::after { position: fixed; }` (line 32) and `.bubble { position: relative; }` (line 249), with 0 `z-index` or `position: absolute` rules.
Created by: 8259e5118f6819a4b8d2f212e50baffbe0db069c (L-048)
Blast radius: `.bubble` styling in `static/pit.css` only.
Risk: Low: removing `position: relative;` without positioned descendants or `z-index` does not change layout or stacking.
Action: delete
If wrongly removed: R-013 (visual layout of public talk bubbles, if a positioned child were ever added).
Orphan tests: none
Lines: 1

## 3. Promotion candidates

These `EVIDENCED` behaviors were user-approved during build and should be promoted into `SPEC.md` through the requirements stage rather than deleted:

1. **Duplicate seat name disambiguation and `"Dealer"` reservation** (`app/main.py:84-95`, L-026/L-032): appends `" 2"`, `" 3"` case-insensitively and reserves `"Dealer"` so logs and reads stay unambiguous.
2. **Delete saved custom character in Forge** (`static/app.js:159-176`, L-047/L-053): deletes saved custom profiles from `localStorage` (`gijoe.custom`) and lobby seat pickers.
3. **Extended server-side profile caps and built-in roster spoofing defense** (`app/roster.py:14-16, 30-58`, `app/models.py:30`, L-046/L-052): caps custom `persona_prompt` at 1,000 chars, `speech_constraints`/`sample_table_talk` at 250 chars, `name`/`archetype_label`/`archetype_override` at 40 chars, and substitutes server-side `gi_joe.json` entries when `roster == "gi_joe"`.
4. **30-second Gemini request timeout** (`app/llm_client.py:10, 25`, L-037/L-040): fails hung Gemini calls so the driver retries once and falls back instead of stalling the SSE stream.
5. **Current-hand-only prompt history** (`app/isolation.py:21`, L-036/L-051): filters `AgentContextView.public_history` to the current hand so earlier hands reach agents only through `your_opponent_reads`.
6. **Control and replay HTTP 409 edge behavior** (`app/main.py:208-212, 224-225`, L-029): rejects `POST /control` on Play tables, `step` when unpaused, and out-of-range hand numbers with 409.

## 4. Doc drift

1. **`README.md` absent:** No project README exists yet (generated at close-out for T1).
2. **`SPEC.md` R-007 ("At the end of each hand"):** `app/main.py:292` skips reflection after the final hand (`while table.reflected_hands < engine.hand_number - 1`) since no later hand consumes those reads (recorded in L-042).
3. **`SPEC.md` DC-04 and DC-07 vs LLM wire schemas:** Gemini receives `ReflectionReply` (`reads: list[OpponentRead]`) instead of `OpponentReadUpdate` (`Record<string, string>`) and `ForgedPersona` instead of full `CharacterProfile` (which has open-map `hook_config`), because the Gemini Developer API rejects open-map schemas (L-043, L-045).
4. **`SPEC.md` DC-05 vs serialized payloads:** `LlmAgent._serialize` (`app/agents.py:184`) omits `table_snapshot` from `public_history` entries (L-034); `stream_payload` (`app/isolation.py:38`) omits `public_history` from Play Mode `seat_view` and adds `your_turn` (`PlayStreamMessage`, L-025).
5. **`SPEC.md` DC-07 `archetype_override`:** Supported by `POST /forge` (`app/models.py:30`, `app/roster.py:25`), but the Forge UI (`static/index.html`, `static/app.js:115`) provides no input and always sends `null`.
6. **`SPEC.md` constraint (`MockAgent`) and `PLAN.md` S-002:** Both name a `MockAgent` class for 500-hand tests, while `tests/test_table.py:114` uses a seeded random chooser lambda (L-016) and `ScriptedAgent` for retry tests.
7. **`SPEC.md` R-010 (150-call cap):** `app/main.py:276` checks `LLM_CALL_CAP` once per turn (and per-seat reflection), so a retry on turn 150 can allow 151 calls before switching to fallback (L-035).
8. **`PLAN.md:14` S-009 done check:** Still capitalizes `"Knowing is half the battle"`, whereas `SPEC.md` v0.4/v0.5 and `static/index.html:14` use lowercase `"knowing is half the battle"` (L-050, L-054).
9. **`app/engine.py:77` docstring:** States `"Advances only through apply_action"`, omitting `apply_draw` added in S-004.

## 5. Test findings

Test budget: 696 test lines / 2,119 source lines = **33%** (33.5% excluding `spikes/sp001_gemini.py`), within B12's 35% cap. Under T1 ("Test the acceptance criteria of Must items through observable behavior only"), all 32 Must-item tests (`R-001` to `R-011`) are `ACCEPTANCE` and kept; the 3 tests for Should item `R-012` exceed T1 test depth and are flagged below.

### TT-001 `test_r012_server_limits_submitted_profiles` tests Should item and non-criterion failure modes

Location: tests/test_table.py:674-696
Class: COUPLED
Rule: T1 (test depth beyond tier: tests Should item R-012 and non-criterion failure modes) / B10
Tied to: none
Action: drop
Lines: 23

### TT-002 `test_r012_adversarial_persona_stays_legal` tests Should item and duplicates illegal-action fallback

Location: tests/test_table.py:641-658 (and test helper branch tests/test_table.py:495-496)
Class: REDUNDANT
Rule: T1 (test depth beyond tier: tests Should item R-012) / B11
Tied to: none
Action: drop
Lines: 20

### TT-003 `test_r012_forge_rate_limit` tests Should-item failure modes and Pydantic field length guarantee

Location: tests/test_table.py:661-671
Class: COUPLED
Rule: T1 (test depth beyond tier: tests Should item R-012 failure modes) / B10
Tied to: none
Action: drop
Lines: 11

## 6. Clarity findings

### TC-001 Four duplicate JSON `POST` `fetch` blocks in `static/app.js`

Location: static/app.js:109-117, 193-202, 333-337, 345-349
Rule: CL5
What: The same `fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(...) })` logic is repeated four times across `generateCharacter`, `startMatch`, `submitAction`, and `sendControl`.
Serves: R-002, R-009
Action: deduplicate
Risk: Low: extracting a 5-line `postJson(url, body)` helper preserves exact request semantics.
Lines: 20

### TC-002 Nested ternary in `replayLine`

Location: static/app.js:387
Rule: CL6
What: `audit.private_thought ? \` (thinks: ${audit.private_thought}${audit.bluffing ? "; bluffing" : ""})\` : ""` nests a second ternary inside a template literal inside a ternary.
Serves: R-008, R-011
Action: rewrite plainly
Risk: Low: replacing with a plain `if` block keeps identical replay string formatting.
Lines: 5

### TC-003 Double-`await` one-liner in `loadRoster`

Location: static/app.js:68
Rule: CL6
What: `const roster = await (await fetch("gi_joe.json")).json();` chains two asynchronous steps in one expression, diverging from the two-step `fetch` pattern used elsewhere in `app.js`.
Serves: R-006
Action: rewrite plainly
Risk: Low: splitting `const response = await fetch("gi_joe.json"); const roster = await response.json();` has identical behavior.
Lines: 3

### TC-004 Four-step nested one-liner loading `GI_JOE_ROSTER`

Location: app/roster.py:9-12
Rule: CL6
What: `GI_JOE_ROSTER` nests file read, `json.loads`, `map(CharacterProfile.model_validate, ...)`, and a dict comprehension in a single expression.
Serves: R-006, R-012
Action: rewrite plainly
Risk: Low: splitting file read/JSON parse from the `CharacterProfile.model_validate` dict construction preserves exact module-load behavior.
Lines: 5

## 7. Log entries that failed TR4, SPECULATIVE decisions, and the code each one produced

- **SPECULATIVE DESIGN decisions:** 0 (`D-001` to `D-007` and `D-009` all have `Basis: ACTUAL` and active R-ID traces; `D-008` was deferred to `SPEC.md` `later` in L-009).
- **`L-029` (PROPOSAL, accepted — L9/TR4 format defect with no follow-up `CHANGE` entry):** Retains `Basis: SPECULATIVE` and places the user confirmation (`user instruction "L-029 confirm", 2026-12-09`) on the `Status:` line rather than in `Evidence:`. Code produced: the four 409 edge checks in `app/main.py:208-212` (`control_table`) and `app/main.py:224-225` (`hand_audit`), originally built in S-006 (`L-027`, active/ACTUAL). Retained as a promotion candidate rather than flagged for deletion because the user explicitly confirmed it on 2026-12-09.
- **`L-014, L-017, L-021, L-026, L-036, L-037, L-046, L-047` (accepted PROPOSALs — L9 format mismatch only):** Each kept `Basis: SPECULATIVE` and recorded the user's instruction on `Status:` instead of `Evidence:`. All 8 have subsequent `Status: active`, `Basis: ACTUAL` entries (`L-030, L-038/L-039, L-031, L-032, L-051, L-040, L-052, L-053`) citing the dated user instruction in `Evidence:`, so their code passes TR4.
- **Stale symbol names in active `Evidence:` lines (behavior verified at updated names):**
  - `L-016` cites `test_r003_chip_conservation_holdem` (now `test_r003_chip_conservation[holdem]` at `tests/test_table.py:107`).
  - `L-020` cites `app/engine.py _speak` (named `_say` at `app/engine.py:153`).
  - `L-034` cites `LlmAgent._ask exclude argument` (extracted to `LlmAgent._serialize` at `app/agents.py:184`).

## 8. UNKNOWN items

None. Every code unit, file, dependency, and test traced cleanly to an active R-ID, an active log entry, or a concrete `SUSPECT` finding.

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-09">
  <check n="1" result="pass">All 10 findings (T-001..T-003, TT-001..TT-003, TC-001..TC-004) contain every required field and cite a baseline, tier, or readability rule.</check>
  <check n="2" result="pass">All 3 SUSPECT findings (T-001..T-003) cite the Select-String and AST/CSS scans showing no requirement and no runtime or test reference.</check>
  <check n="3" result="pass">No unit was classified REQUIRED based on test presence or code existence; every REQUIRED unit traces to SPEC R-001..R-013, DC-01..DC-08, or constraints.</check>
  <check n="4" result="pass">No ORPHAN tests exist; all three code findings list "Orphan tests: none".</check>
  <check n="5" result="pass">Test ratio is 33% (696/2119), under the 35% B12 cap; 32 Must ACCEPTANCE tests are kept and 3 Should-item R-012 tests are flagged against T1 depth.</check>
  <check n="6" result="pass">git status shows only Agentic_AI/GI_Joe_Poker/docs/trim/TRIM-REPORT.md added.</check>
  <summary>Audited GI_Joe_Poker (T1, SPEC v0.5, HEAD 8259e51). The codebase is lean: 2,119 source lines and 696 test lines (33% ratio, within B12's 35% cap). Found 3 SUSPECT code items (43 lines removable: leftover throwaway spike spikes/sp001_gemini.py, stray un-dotted gitignore file, and dead position: relative in pit.css), 3 test findings (54 lines removable: three R-012 tests covering a Should item and failure modes beyond T1 test depth), and 4 clarity findings on kept code (CL5 duplicated POST fetch logic in app.js; CL6 nested ternary and two multi-step one-liners). Zero UNKNOWN items remain. Six user-approved EVIDENCED behaviors are listed as SPEC promotion candidates, and nine minor doc-drift items plus L9 log-format notes (notably L-029) are recorded.</summary>
</gate_report>

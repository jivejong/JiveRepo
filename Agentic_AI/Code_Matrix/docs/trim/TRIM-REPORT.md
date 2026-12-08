# Trim report: Code_Matrix

Repo HEAD: 84e76b5
Scope: full
Tier: T1 (SPEC.md `<tier>`; matches AGENTS.md lock)
SPEC version: 0.2
Log: present (docs/ENGINEERING_LOG.md, L-001..L-018)
Lines: source 1713, tests 430, ratio 25.1%

Line counts are physical lines including blanks. Source = app.py, badges.py, catalog.py, llm_client.py, progression.py, spike_component.py, arcade_component/index.html, badge_component/index.html, spike_component/index.html. fallback_snippets.json (2749 lines, 340 snippets) is data and excluded.

Documents used: SPEC.md, AGENTS.md, docs/KICKOFF/DESIGN.md, docs/KICKOFF/PLAN.md, docs/ENGINEERING_LOG.md, tests/, git log. Not present: README, CHANGELOG, ADRs, TODO/issue files, requirements.txt, pyproject.toml, docs/trim/BASELINE.md. docs/KICKOFF/BRAINSTORM.md is not tracked and AGENTS.md marks it non-authoritative; not read.
Tools: vulture and knip are not installed (not installed by this review). Evidence is `grep -rnw` over *.py and *.html, excluding `__pycache__`.

## 1. Summary

| Classification | Count |
| --- | --- |
| REQUIRED | all units not listed below (app.py screens and orchestration, catalog, LLM client, fairness validators, both production components, post-mortem metrics) |
| EVIDENCED | 3: env-var config reading in `_read_secret` (L-013), `cycle_offset` refill rotation (L-011), constant-time `hmac.compare_digest` (L-013) |
| SUSPECT | 12 code findings (T-001..T-012) |
| UNKNOWN | 3 (U-1..U-3) |
| Tests | 18 functions: 12 ACCEPTANCE, 2 ORPHAN, 1 REDUNDANT, 1 COUPLED, 2 tier-depth (Should item at T1); 3 ACCEPTANCE tests carry a COUPLED assertion |
| Clarity | 3 (TC-001..TC-003) |

Estimated lines removable: code about 283, tests about 75 (about 358 total). Tier used: T1.

## 2. Code findings

### T-001 Spike harness kept after SP-001 closed

Location: spike_component.py:1-38, spike_component/index.html:1-164
What: The SP-001 throwaway harness ships alongside the app, but the app never loads it.
Rule: B1, B7
Why suspect: `grep -rnw spike_component` finds references only inside spike_component.py itself (lines 12-13); app.py declares only `arcade_component` and `badge_component`. No R-ID asks for a spike entrypoint; SP-001 is closed (L-008 SPIKE, DESIGN SP-001 Result).
Created by: L-008, 84e76b5
Blast radius: none at runtime; L-008 Evidence cites the command, which stays reproducible from 84e76b5.
Risk: Low: no import or test references it.
Action: delete
If wrongly removed: none (SP-001 evidence is in git history)
Orphan tests: none
Lines: 202

### T-002 Python speed and tier-progression rules used only by tests

Location: progression.py:12-41
What: `speed_for_cleared` and `advance_polyglot_tier` restate the rules that the arcade JS actually runs (`currentSpeedLabel` arcade_component/index.html:67-77, `resolveActiveCard` :223-230); no production code calls them.
Rule: B7 (also CL5: the same thresholds are written twice)
Why suspect: `grep -rnw speed_for_cleared` → progression.py:12 and tests/test_progression.py only; `grep -rnw advance_polyglot_tier` → progression.py:30 and tests/test_progression.py only. D-002 puts in-round state in JS, so these functions are never on the runtime path.
Created by: L-011, 84e76b5
Blast radius: tests/test_progression.py imports (lines 10, 12) and two tests.
Risk: Medium: R-005 and R-006 lose their only pytest, which today verifies code that never runs (see U-2).
Action: delete
If wrongly removed: none at runtime; R-005, R-006 behavior lives in arcade_component/index.html.
Orphan tests: test_r005_polyglot_tier_progression_and_victory, test_r006_single_language_speed_escalation
Lines: 30

### T-003 Component args and event fields that no receiver reads

Location: app.py:293; arcade_component/index.html:38, 95, 124, 161-165, 171, 176; badges.py:68
What: The host sends `language` to the arcade (stored in `state.language`, never read) and `mode` to the badge component (never read), and the arcade emits `highest_tier_cleared`, `cleared_count` and `remaining`, which the host never reads.
Rule: B7
Why suspect: `grep -n "state\.language"` → only the write at :124; `grep -n "\.mode" badge_component/index.html` → no hits; app.py reads only `cards, strikes, elapsed_ms, strikes_count, peak_speed, outcome, batch_id, event, request_id` (app.py:184-311); the host computes highest tier itself (app.py:195, 201).
Created by: L-010, L-011, L-014, 84e76b5
Blast radius: app.py `_arcade_component(...)` call; badges.py `component_args`; PLAN S-002 interface text (see Doc drift D-3).
Risk: Low: fields are write-only.
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 12

### T-004 Guards on internal catalog and asset inputs

Location: catalog.py:75-76, 87-88, 98-101, 104-106, 110-111; badges.py:12-13
What: `get_tier_info`, `find_language_tier`, `load_fallback_batch` and `encode_badge_data_uri` check for tiers, languages, files and bank shapes that only project code and project data supply.
Rule: B4
Why suspect: Every caller passes values drawn from `TIER_CATALOG` (app.py:144, 218, 223, 236, 244 selectboxes built from the catalog) or project files (`DEFAULT_FALLBACK_PATH`, `DEFAULT_BADGES_DIR`); no external input reaches these functions. `path.read_text`/`read_bytes` already raise `FileNotFoundError` naming the path. T1 validates at boundaries and trusts internal data.
Created by: L-010, L-014, 84e76b5
Blast radius: tests/test_catalog_and_fallback.py:35-38 (TT-004).
Risk: Low: a corrupted bank would surface as KeyError/IndexError instead of a named message.
Action: delete
If wrongly removed: none (no R-ID covers malformed project data)
Orphan tests: none (assertions rewritten under TT-004)
Lines: 12

### T-005 Write-only BatchTelemetry token split

Location: llm_client.py:61-62, 153-154, 194-195
What: `BatchTelemetry.input_tokens` and `output_tokens` are set but never read; the host reads only `llm_tokens`, `estimated_cost_usd`, `batches_generated`, `fallback_mode`, `fallback_reason` (app.py:116-120).
Rule: B7
Why suspect: `grep -rnw input_tokens` / `output_tokens` → llm_client.py only, as dataclass fields, keyword args and `estimate_cost_usd` parameters; no `.input_tokens` read in app.py or tests. DC-07 lists only `llm_tokens`.
Created by: L-012, 84e76b5
Blast radius: llm_client.py only.
Risk: Low: cost is still computed from local totals.
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 6

### T-006 Arcade JS fallback defaults for args the host always sends

Location: arcade_component/index.html:40-41, 121-132, 136, 309
What: `startRound` defaults every arg (`|| "polyglot"`, `|| 36`, `cfg.pixels_per_sec`, …) and the initial `state.speedMap` repeats SPEED_CONFIG, though app.py:290-300 always sends all of them.
Rule: B4 (also CL5: the speed values 36/54/86/122 are written in three places: progression.py:3-9, index.html:40, index.html:127-130)
Why suspect: `grep -rnw pixels_per_sec` → only index.html:127; no key of that name exists in SPEED_CONFIG. app.py:290-300 passes `mode, tier, snippets, batch_id, speed_config, initial_strikes_count` unconditionally.
Created by: L-010, 84e76b5
Blast radius: arcade_component/index.html only.
Risk: Low: the host contract is fixed in one call site.
Action: simplify
If wrongly removed: none
Orphan tests: none
Lines: 5

### T-007 GEMINI_MODEL override for a value with one setting

Location: app.py:95, 114; llm_client.py:169, 186
What: A `GEMINI_MODEL` secret and a `model` keyword thread through to `generate_batch` to override `DEFAULT_MODEL`, which has one value.
Rule: B5
Why suspect: No R-ID or DESIGN decision names it; the constraint says the model is swapped by editing llm_client.py ("isolated behind llm_client.py for single-file model swapping"). Origin is PLAN.md Notes line 16 only; no log entry. `grep -rnw GEMINI_MODEL` → app.py:95 only.
Created by: PLAN.md note (line 16), 84e76b5
Blast radius: app.py `get_runtime_secrets`, `fetch_session_batch`; `generate_batch` signature.
Risk: Low: no deployment sets it today (no secrets.toml in repo).
Action: delete
If wrongly removed: none (a later provider toggle is a SPEC `later` item)
Orphan tests: none
Lines: 4

### T-008 `.parsed` fallback in `_parse_response`

Location: llm_client.py:134-136
What: When `response.text` is empty the parser tries `response.parsed`, which google-genai derives from that same text.
Rule: B4
Why suspect: No requirement or log entry names it; tests never exercise it (`grep -n parsed tests/` → no hits). The retry loop already treats an empty response as a failure.
Created by: L-012, 84e76b5
Blast radius: llm_client.py only.
Risk: Low: an empty text still raises and is retried.
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 3

### T-009 Bad MAX_BATCHES_PER_SESSION silently becomes the default

Location: app.py:88-92, 97
What: A non-integer or negative cap is swallowed and replaced by 10 or clamped to 0 rather than reported.
Rule: T1 tier rule "Errors name the input and the cause, then exit non-zero" (also B4)
Why suspect: D-006 specifies a default only when the key is unset, not when it is malformed; no log entry covers the silent fallback.
Created by: L-013, 84e76b5
Blast radius: app.py `get_runtime_secrets`.
Risk: Low: misconfiguration now fails loudly instead of running with the wrong cap.
Action: simplify
If wrongly removed: none
Orphan tests: none
Lines: 3

### T-010 Path parameters with one value

Location: catalog.py:94; badges.py:50
What: `load_fallback_batch(path=...)` and `build_badge_payload(assets_dir=...)` take a directory or file parameter that no caller sets.
Rule: B5
Why suspect: `grep -rn "path=" ` and `grep -rn "assets_dir="` across app.py, llm_client.py and tests → no caller passes either argument.
Created by: L-010, L-014, 84e76b5
Blast radius: catalog.py, badges.py.
Risk: Low: callers use the defaults.
Action: inline
If wrongly removed: none
Orphan tests: none
Lines: 2

### T-011 Repeated `.strip()` checks on values already stripped

Location: llm_client.py:76, 98, 172, 175
What: `configured_code` and `api_key` are stripped and emptiness-checked again, though `_read_secret` (app.py:83-84) and `resolve_live_api_key` already return stripped or None.
Rule: B4
Why suspect: Every production path into `is_access_granted(configured_code, …)` and `generate_batch(api_key)` passes through `_read_secret` or `resolve_live_api_key` (app.py:104-115, 256, 415). The user-typed `provided_code` strip (line 78, 80) is a real boundary and stays.
Created by: L-012, L-013, 84e76b5
Blast radius: llm_client.py; tests/test_access_and_quota.py:15 asserts a whitespace configured code (falls under TT-005).
Risk: Low
Action: simplify
If wrongly removed: none
Orphan tests: none
Lines: 2

### T-012 `.get()` defaults on dicts the host builds itself

Location: badges.py:19-20, 32, 36-38, 53-57; app.py:164, 174; progression.py:70-75
What: Badge, outcome and post-mortem code reads keys with fallback defaults (`or ["Code"]`, `.get("language", ...)`, `.get("defect_category", "none")`) from dicts that `build_run_outcome` and the arcade's own `strikesLog` always populate.
Rule: B4
Why suspect: `build_run_outcome` (app.py:168-180) always sets every key read in badges.py; arcade `recordCardOutcome` (index.html:185-206) always sets every strike key read in `build_post_mortem_rows`.
Created by: L-014, L-016, 84e76b5
Blast radius: badges.py, app.py, progression.py; test inputs in test_badge_assets.py already supply the keys used.
Risk: Low
Action: simplify
If wrongly removed: none
Orphan tests: none
Lines: 2

## 3. Promotion candidates

- P-1: 34-language roster (L-009, user decision 2026-12-07). SPEC R-002 and goal text still say 32; take the count to the requirements stage.
- P-2: Fallback deals only the selected language, 10 unique snippets per language, 340 total (L-017, L-018). R-009 states only "at least 3 per tier"; record the per-language rule in the SPEC.
- P-3: 80 px mouse-drag resolve threshold (`MOUSE_DRAG_PX`, arcade_component/index.html:26). SPEC fixes only the 40 px touch flick.
- P-4: Environment variables as a config source beside `.streamlit/secrets.toml` (`_read_secret`, app.py:75-84; L-013). The constraint names secrets.toml only.

## 4. Doc drift

- D-1: SPEC R-002, DC-03 heading and goal say 32 languages; catalog.py holds 34 (L-009).
- D-2: DESIGN D-005 (Status active) and PLAN S-001/S-002 describe a 20- then 50-snippet bank cycling across tier languages; the code deals 340 per-language snippets. The log superseded L-005, DESIGN.md was not updated.
- D-3: PLAN S-002 Interfaces say `round_complete` returns `highest_tier_cleared` and `need_batch` carries `remaining`; the host reads neither (T-003).
- D-4: SPEC constraint "Deploy free on Streamlit Community Cloud": the project has no requirements.txt or pyproject.toml declaring streamlit, google-genai or pydantic.
- D-5: No README exists (close-out at T1 generates one).
- D-6: Test name `test_r009_fallback_bank_has_50_balanced_snippets` claims 50 snippets; the bank holds 340 (TT-003).

## 5. Test findings

### TT-001 Polyglot progression test exercises dead Python

Location: tests/test_progression.py:29-41
Class: ORPHAN
Rule: B7 via T-002 (also B11: six parametrized cases repeat the same five `advance_polyglot_tier` assertions)
Tied to: T-002
Action: delete with its code
Lines: 13

### TT-002 Single Language escalation test exercises dead Python

Location: tests/test_progression.py:44-51
Class: ORPHAN
Rule: B7 via T-002
Tied to: T-002
Action: delete with its code
Lines: 8

### TT-003 Fallback bank test duplicated across two files

Location: tests/test_progression.py:16-26
Class: REDUNDANT
Rule: B11
Tied to: none
Action: drop lines 18-24 (duplicated by tests/test_catalog_and_fallback.py:41-58 for every language); keep the `cycle_offset` rotation assertion and rename the test for what it checks
Lines: 8

### TT-004 Roster lookup test asserts internal guards, five times over

Location: tests/test_catalog_and_fallback.py:35-38
Class: COUPLED
Rule: B10 (asserts that a guard rejects an impossible input), B11 (repeated identically in each of 5 parametrized cases)
Tied to: T-004
Action: rewrite to test behavior (keep the lookup table, drop the `pytest.raises` lines)
Lines: 4

### TT-005 R-013 gate-disabled test (Should item at T1)

Location: tests/test_access_and_quota.py:13-24
Class: tier-depth (Should item; T1 tests Must acceptance criteria only)
Rule: T1 tier rule "Test the acceptance criteria of Must items"
Tied to: none
Action: drop
Lines: 12

### TT-006 R-013 gate lock/unlock test (Should item at T1)

Location: tests/test_access_and_quota.py:27-50
Class: tier-depth (Should item; T1 tests Must acceptance criteria only)
Rule: T1 tier rule "Test the acceptance criteria of Must items"
Tied to: none
Action: drop
Lines: 24

### TT-007 Refill dedup test asserts a single `>` comparison

Location: tests/test_progression.py:54-57
Class: COUPLED
Rule: B10 (asserts a language guarantee; R-008 criteria do not cover dedup, and the live dedup also runs in JS `handleNextBatch`)
Tied to: none
Action: drop
Lines: 4

### TT-008 Badge test asserts absent internal keys

Location: tests/test_badge_assets.py:43-44
Class: COUPLED
Rule: B10 (asserts key names in an internal dict, not the rendered badge)
Tied to: none
Action: drop
Lines: 2

### TT-009 Cost assertion computed by the function under test

Location: tests/test_llm_client.py:60
Class: COUPLED
Rule: B10 (expected value comes from `estimate_cost_usd`, so the assertion cannot fail)
Tied to: none
Action: rewrite to test behavior (assert the literal USD value)
Lines: 0

Budget: 25.1% is under the 35% cap; no finding above relies on the ratio.

## 6. Clarity findings

### TC-001 `render_playing_screen` renders the banner, mounts the arcade and handles its events

Location: app.py:267-312
Rule: CL2, CL3
What: 46 lines doing three jobs; the event dispatch is buried after the banner markup.
Serves: R-004, R-008, R-009
Action: split (banner render, event handling)
Risk: Low: pure extraction inside one module.
Lines: 10

### TC-002 Exception tuple that `Exception` already covers

Location: llm_client.py:6, 201
What: `except (ValidationError, ValueError, Exception)` reads as selective but catches everything; `ValidationError` is imported only for this tuple.
Serves: R-008
Action: rewrite plainly (`except Exception`, drop the import)
Risk: Low: identical behavior.
Lines: 2

### TC-003 `st.rerun()` used as an implicit return

Location: app.py:194-198, 255-260
What: Control falls through to the summary or error code unless the reader knows `st.rerun()` raises.
Serves: R-005, R-013
Action: rewrite plainly (explicit `return` after the rerun, or `if/else`)
Risk: Low: no behavior change.
Lines: 2

## 7. Log entries that fail TR4, and SPECULATIVE decisions

- None of the 16 active entries fail TR4: each cites a dated user instruction, a test name that exists, or a command with its result. Superseded: L-005, L-017.
- No PROPOSAL entries exist.
- SPECULATIVE decision outside the log: PLAN.md Notes line 16 (`GEMINI_MODEL` override, no R-ID, no log entry). Produced T-007.

## 8. UNKNOWN items

- U-1 `images/*.jpeg` (6 files, about 14.9 MB) are referenced by no code (`grep -rn "images/"` → no hits); D-003 names them only as the one-time conversion source for `assets/badges/*.png`. Question: keep the source JPEGs in the repo for regenerating badges, or delete them now that the PNGs are canonical?
- U-2 R-005 and R-006 rules run only in arcade_component/index.html; their pytests verify the unused Python copy (T-002). R-003, R-004, R-007, R-011 and R-014 likewise have only the Chrome checks in L-010..L-016. Question: do you accept the logged manual Chrome checks as T1 verification for these R-IDs, or do you want a slice that adds automated tests for the JS rules?
- U-3 tests/test_badge_assets.py imports Pillow, which arrives transitively through streamlit and has no DECISION entry. Question: is a test-only direct import of a transitive dependency acceptable without a DECISION entry?

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-07">
  <check n="1" result="pass">All 12 T, 9 TT and 3 TC findings carry every field; each Rule names B-, CL- or a T1 tier rule.</check>
  <check n="2" result="pass">Every SUSPECT cites its grep result or the missing R-ID/log entry; vulture and knip are not installed.</check>
  <check n="3" result="pass">No unit is REQUIRED on tests or existence; T-002 code with R-named tests is classed SUSPECT.</check>
  <check n="4" result="pass">TT-001 and TT-002 are listed under T-002.</check>
  <check n="5" result="pass">Ratio 25.1% (430/1713) is under the 35% cap; tier depth compared: the two R-013 Should tests are flagged as tier-depth; no Must ACCEPTANCE test is a finding.</check>
  <check n="6" result="pass">git status shows only docs/trim/ changed.</check>
  <summary>T1 review of Code_Matrix at 84e76b5. 12 SUSPECT code findings, about 283 lines: chiefly the SP-001 spike harness left in the tree (202 lines) and Python speed/tier rules that duplicate the arcade JS and run only in tests (30 lines); the rest are write-only fields, internal-data guards, and a one-value GEMINI_MODEL override. 9 test findings (about 75 lines): 2 orphans, 1 duplicate, 4 coupled assertions, 2 Should-item tests beyond T1 depth. 3 clarity findings. Doc drift: SPEC still says 32 languages, DESIGN D-005 still describes the 50-snippet cycling bank, no README and no dependency manifest for Streamlit Cloud. Unknown: keeping the source JPEGs, whether manual Chrome checks verify the JS-only R-IDs, and the transitive Pillow import.</summary>
</gate_report>

## 10. User decisions (2026-12-07)

- Approved for 05b-trim-execute: T-001 through T-012 (T-002 approved in a second reply the same day), TC-001, TC-002, TC-003, and TT-001, TT-002, TT-003, TT-004, TT-007, TT-008, TT-009. TT-001 and TT-002 go with T-002; TT-004 goes with T-004.
- Not approved (keep): TT-005, TT-006 (R-013 access-gate tests).
- U-1: keep images/*.jpeg.
- U-2: user accepts the manual Chrome checks in L-010..L-016 as T1 verification for R-003, R-004, R-005, R-006, R-007, R-011, R-014.
- U-3: unresolved (user: unknown). No action taken.

## 11. Live LLM check (2026-12-07, after GEMINI_API_KEY was added to .streamlit/secrets.toml)

- Run 1: `generate_batch("Python", 1, "Gavin Belson", key)` reached `gemini-3.1-flash-lite` (model slug confirmed); both attempts failed `ValidationError`, fell back to the offline bank, and recorded 2043 tokens and $0.000549 with `batches_generated=0`.
- Run 2 (diagnostic, one raw call): 5 valid / 5 defective, categories within the allowed set, bug lines consistent; rejected only because snippet 7 had 2 lines (DC-02 requires 3..5).
- Effect: the validator and fallback behave as R-008 specifies; the model breaks the line-count rule often enough that live play may fall back frequently. Any change (prompt wording, schema constraints, retry count) changes R-008/D-004 behavior and is outside the trim findings.
- Follow-up chosen by user (2026-12-07): enforce the 3..5 line limit in the Gemini response schema itself. This is a behavior CHANGE to R-008/D-004, not a trim finding; it gets its own commit and CHANGE log entry after the trim commits.

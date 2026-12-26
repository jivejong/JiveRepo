# Engineering log: Code_Matrix

Opened: 2026-12-07
SPEC version: 0.2
Lock: tier T1; situation greenfield; style idiomatic_pragmatist
Standard: engineering-log-standard 2

## L-001 Bidirectional Streamlit custom component bridge

Date: 2026-12-07
Stage: design
Type: DECISION
What: Use zero-build `st.components.v1.declare_component` (vanilla HTML5/JS `postMessage` bridge) with a stable `key` for the Arcade and Badge Export `<canvas>` components, gated by SP-001.
Why: `st.components.v1.html` is one-way and cannot return round outcomes or request Single Language async batch refills; `declare_component` supports bidirectional messaging on Streamlit Community Cloud with no npm build step.
Basis: ACTUAL
Evidence: User selected Option A on 2026-12-07; traces to R-003, R-004, R-005, R-006, R-008, R-011, R-012 and Community Cloud constraint (`docs/KICKOFF/DESIGN.md` D-001).
Traces: R-003, R-004, R-005, R-006, R-008, R-011, R-012, D-001, SP-001
Status: active

## L-002 Client/server active-round state split

Date: 2026-12-07
Stage: design
Type: DECISION
What: Keep active-round physics, per-card resolution locking, and strike/escalation counters in the JS `<canvas>` component while Python `st.session_state` owns cross-tier orchestration, batch fetching, telemetry, and post-run views.
Why: Emitting only `need_batch` and `round_complete` avoids per-card Streamlit rerun flicker and guarantees atomic single-resolution concurrency safety.
Basis: ACTUAL
Evidence: User selected Option A on 2026-12-07; traces to R-003, R-004, R-005, R-006, R-007, R-008, R-012, DC-04, DC-06 (`docs/KICKOFF/DESIGN.md` D-002).
Traces: R-003, R-004, R-005, R-006, R-007, R-008, R-012, D-002
Status: active

## L-003 Taint-free badge base asset delivery via base64 data URI

Date: 2026-12-07
Stage: design
Type: DECISION
What: Convert `images/*.jpeg` once into canonical 1200×675 PNGs in `assets/badges/` and pass only the earned PNG as a `data:image/png;base64,...` URI to the Badge Export `<canvas>` component at run end.
Why: Keeps `assets/badges/` canonical per DC-05, prevents exposing `.streamlit/secrets.toml` via component static roots, and ensures `canvas.toBlob()` never throws a CORS `SecurityError`.
Basis: ACTUAL
Evidence: User selected Option A on 2026-12-07; traces to R-010, R-011, DC-05 (`docs/KICKOFF/DESIGN.md` D-003).
Traces: R-010, R-011, D-003
Status: active

## L-004 LLM structured-output validation and retry/fallback boundary

Date: 2026-12-07
Stage: design
Type: DECISION
What: Isolate Gemini calls in `llm_client.py` using `google-genai` structured output bound to Pydantic v2 `SnippetBatch` plus fairness checks, retrying once before transparent fallback to `fallback_snippets.json`.
Why: Rejects malformed or unfair batches before gameplay starts, avoids unnecessary offline fallbacks on transient API errors, and records exact `usage_metadata` token counts.
Basis: ACTUAL
Evidence: User selected Option A on 2026-12-07; traces to R-008, R-009, R-012, DC-02, DC-07 (`docs/KICKOFF/DESIGN.md` D-004).
Traces: R-008, R-009, R-012, D-004
Status: active

## L-005 Offline fallback bank coverage and cycling

Date: 2026-12-07
Stage: design
Type: DECISION
What: Curate 10 snippets per tier (50 total, 5 valid / 5 defective + presenter roasts) in `fallback_snippets.json`, dealing matching-language snippets first and shuffling/cycling remaining tier snippets labeled with their true language when needed.
Why: Satisfies R-009's >=3/tier floor and completes 9-card Polyglot tiers without repeats while keeping all 32 languages playable offline without authoring 192+ esoteric snippets.
Basis: ACTUAL
Evidence: User selected Option A on 2026-12-07; traces to R-001, R-002, R-005, R-006, R-009, DC-03 (`docs/KICKOFF/DESIGN.md` D-005).
Traces: R-001, R-002, R-005, R-006, R-009, D-005
Status: superseded by L-017

## L-006 Access gate, session batch cap, and static cost telemetry

Date: 2026-12-07
Stage: design
Type: DECISION
What: Configure optional `GEMINI_API_KEY`, `ACCESS_CODE`, and `MAX_BATCHES_PER_SESSION` (default `10`) in `.streamlit/secrets.toml`, offering one-click offline demo play when gated or capped, and compute USD cost from static token rate constants in `llm_client.py`.
Why: Protects promotional Gemini credits on public deployments while preserving zero-config local development and offline fallback play.
Basis: ACTUAL
Evidence: User selected Option A on 2026-12-07; traces to R-009, R-012, R-013, DC-01, DC-07 (`docs/KICKOFF/DESIGN.md` D-006).
Traces: R-009, R-012, R-013, D-006
Status: active

## L-007 SPEC version bump 0.1 to 0.2 for chosen component and schema constraints

Date: 2026-12-07
Stage: design
Type: PLAN_CHANGE
What: Bumped `SPEC.md` from version 0.1 to 0.2 under rule D5 to append the chosen `st.components.v1.declare_component` and Pydantic v2 technical constraint with zero requirement edits.
Why: Keeps `SPEC.md`, `DESIGN.md`, `PLAN.md`, `AGENTS.md`, and `docs/ENGINEERING_LOG.md` synchronized on the chosen bidirectional component and validation stack.
Basis: ACTUAL
Evidence: `SPEC.md` `<change_log>` entry v0.2 dated 2026-12-07; user approved D-001 and D-004 on 2026-12-07.
Traces: R-003, R-004, R-005, R-006, R-008, R-011, R-012, D-001, D-004, L-001, L-004
Status: active

## L-008 SP-001 iframe persistence and export/share sandbox verification

Date: 2026-12-07
Stage: build
Type: SPIKE
What: Proved `declare_component` keeps the live `<canvas>` `requestAnimationFrame` loop mounted across `need_batch` reruns and allows `toBlob()`, `<a download>`, `navigator.clipboard.writeText`, and `navigator.canShare({files})` inside Streamlit's iframe sandbox.
Why: Confirms D-001 and D-003 before building the arcade playfield (S-001/S-002) and client-side badge export (S-005) with no top-level clipboard workaround needed.
Basis: ACTUAL
Evidence: Chrome verification of `streamlit run agentic_ai/code_matrix/spike_component.py` (Streamlit 1.55.0) showed `mountId=9ge7g630` unchanged across `batchId` `1->2->3`, `frameCount` `109->8529`, `toBlob` `size=1334`, `download/clipboard/canShareFiles` all `true`, and `DESIGN.md` SP-001 Result.
Traces: SP-001, D-001, D-003, R-008, R-011
Status: active

## L-009 Retain all 34 DC-03 languages across 5 tiers

Date: 2026-12-07
Stage: build
Type: DECISION
What: Kept all 34 languages enumerated in `SPEC.md` DC-03 (10, 8, 6, 6, 4 across Tiers 1-5, Whitespace excluded) instead of trimming two languages to match the prose count of 32.
Why: Resolves the internal `SPEC.md` R-002/DC-03 count mismatch per explicit user instruction without dropping any DC-03 language.
Basis: ACTUAL
Evidence: User selected "Keep all 34 languages listed in DC-03" via prompt question on 2026-12-07; verified in `catalog.py` and `test_r002_five_tier_roster_and_whitespace_excluded`.
Traces: R-002, DC-03
Status: active

## L-010 S-001 walking skeleton and 3-strike triage loop

Date: 2026-12-07
Stage: build
Type: SLICE
What: Built `catalog.py`, 20-snippet seed `fallback_snippets.json`, `arcade_component/index.html` 60 FPS `<canvas>` triage component, `app.py` host shell, and `tests/test_catalog_and_fallback.py`.
Why: Establishes mode/roster selection, horizontal descending code slabs, atomic single-resolution locking, and 3-strike DC-06 game-over handback in offline fallback mode.
Basis: ACTUAL
Evidence: `python -m pytest agentic_ai/code_matrix/tests/test_catalog_and_fallback.py -v` (11 passed); `streamlit run agentic_ai/code_matrix/app.py` Chrome check passed mode selection, canvas rendering, `ArrowRight` & >80px mouse drag single resolution, and 3-strike `GAME_OVER` summary (`0` tokens, 0 console errors; synthetic touch-pointer script skipped due to `evaluate_script` timeout).
Traces: S-001, R-001, R-002, R-003, R-004, R-007, R-009, DC-01, DC-03, DC-04, DC-06
Status: active

## L-011 S-002 50-snippet fallback bank, Polyglot 5-tier climb, and Single Language escalation

Date: 2026-12-07
Stage: build
Type: SLICE
What: Expanded `fallback_snippets.json` to 50 balanced snippets (10/tier), added `progression.py` and `cycle_offset` rotation in `catalog.py`, and wired Polyglot 5-tier briefings/victory plus Single Language speed escalation and async `need_batch` refills in `arcade_component/index.html` and `app.py`.
Why: Completes full offline Polyglot Tier 1-5 progression (9 cards/tier across Slow/Medium/Fast) and endless Single Language escalation (Slow->Medium->Fast->Overdrive) with seamless queue replenishment.
Basis: ACTUAL
Evidence: `python -m pytest agentic_ai/code_matrix/tests -v` passed (30 passed); `streamlit run agentic_ai/code_matrix/app.py` verified in Chrome through Tiers 1-5 (`VICTORY`, `accuracy_pct: 100`, `highest_tier_cleared: 5`) and Single Language `Python` (`cleared=0->16`, `Slow->Medium->Fast->Overdrive`, `refills=0->1->2`, 0 console errors).
Traces: S-002, R-005, R-006, R-008, R-009, D-001, D-002, D-005, DC-06
Status: active

## L-012 S-003 isolated Gemini batch client, fairness validator, and telemetry

Date: 2026-12-07
Stage: build
Type: SLICE
What: Created `llm_client.py` with `SnippetItem`/`SnippetBatch` Pydantic v2 fairness validators, `google-genai` structured output (`gemini-3.1-flash-lite`), single automatic retry, static USD cost estimation, and fallback wiring in `app.py`, plus mocked unit tests in `tests/test_llm_client.py`.
Why: Enforces DC-02 and R-008 fairness guardrails before gameplay begins, isolates the external LLM boundary, and accumulates DC-07 token/cost telemetry cleanly.
Basis: ACTUAL
Evidence: `python -m pytest agentic_ai/code_matrix/tests -v` passed (38 passed); `GenerateContentConfig(response_schema=SnippetBatch)` validated against `google-genai` 1.70.0; `streamlit run agentic_ai/code_matrix/app.py` verified in Chrome (`Fallback / Demo Mode active — 0 tokens | $0.0000 | 0 live batches`, 0 console errors; live Gemini network call unexecuted without `GEMINI_API_KEY`).
Traces: S-003, R-008, R-009, R-012, D-004, D-006, DC-02, DC-07
Status: active

## L-013 S-004 configurable access gate and per-session batch cap

Date: 2026-12-07
Stage: build
Type: SLICE
What: Added constant-time `is_access_granted` and `resolve_live_api_key` batch-cap policy in `llm_client.py`, wired `.streamlit/secrets.toml`/env config, `render_access_gate_screen` (with one-click `Play Offline Demo`), and fallback reason banners into `app.py`, and added `tests/test_access_and_quota.py`.
Why: Protects promotional Gemini API credits on public deployments while preserving zero-config local runs and unauthenticated offline demo play.
Basis: ACTUAL
Evidence: `python -m pytest agentic_ai/code_matrix/tests -v` passed (44 passed); `streamlit run agentic_ai/code_matrix/app.py` with `ACCESS_CODE=MATRIX2026` and `MAX_BATCHES_PER_SESSION=1` verified in Chrome (blocked start screen, rejected `"WRONG"`, bypassed via `Play Offline Demo` into `Offline Demo Mode — 0 tokens`, unlocked on `"MATRIX2026"`, 0 console errors).
Traces: S-004, R-009, R-013, D-006, DC-01, DC-07
Status: active

## L-014 S-005 badge asset conversion, compositing, mode awards, and share flow

Date: 2026-12-07
Stage: build
Type: SLICE
What: Converted all six `images/*.jpeg` templates to 1200x675 PNGs under `assets/badges/`, created `badges.py` and `badge_component/index.html` for taint-free base64 compositing and desktop/mobile share export, wired mode-separated awards into `app.py`, and added `tests/test_badge_assets.py`.
Why: Delivers IP-safe 16:9 skill badges stamped "100% Jive Certified" / "github.com/jivejong/jiverepo" with Polyglot presenter awards by name only and Single Language non-tier audit badges.
Basis: ACTUAL
Evidence: `python -m pytest agentic_ai/code_matrix/tests -v` passed (51 passed); `streamlit run agentic_ai/code_matrix/app.py` verified in Chrome (Polyglot presenter award + Share Badge download/clipboard confirmation banner, Single Language `Rust` `SINGLE-STACK AUDIT: RUST` without tier title, 0 console errors).
Traces: S-005, R-010, R-011, D-001, D-003, DC-05
Status: active

## L-015 Remove duplicate badge footer overlay

Date: 2026-12-07
Stage: build
Type: CHANGE
What: Removed canvas `fillText` footer rendering (`100% Jive Certified` / `github.com/jivejong/jiverepo`) and trimmed overlay height (`SAFE_H=475`) in `badge_component/index.html`, dropping the unused footer fields from `badges.py` `component_args`.
Why: The six pre-generated `assets/badges/*.png` backgrounds already bake the footer into the base image, so drawing it again duplicated the text.
Basis: ACTUAL
Evidence: User instruction on 2026-12-07; `python -m pytest agentic_ai/code_matrix/tests -v` passed (51 passed).
Traces: R-010, DC-05, S-005
Status: active

## L-016 S-006 Incident Post-Mortem, session telemetry panel, and retro CRT ambience

Date: 2026-12-07
Stage: build
Type: SLICE
What: Added `compute_post_mortem_metrics` and `build_post_mortem_rows` in `progression.py`, styled `#000000`/`#33ff33` monospace CRT scanline ambience across `app.py` and both `<canvas>` components, replaced raw JSON output with a 3x2 telemetry metrics panel and `Incident Post-Mortem` `st.table`, and added `tests/test_post_mortem.py`.
Why: Completes R-012 post-run auditability and R-014 retro terminal ambience across all screens without blocking pointer interactions or corrupting badge exports.
Basis: ACTUAL
Evidence: `python -m pytest agentic_ai/code_matrix/tests -v` passed (58 passed); `streamlit run agentic_ai/code_matrix/app.py` verified in Chrome (pure `#000000`/`#33ff33` CRT theme, clean expander icon, untruncated 3x2 metrics, 3-row `Incident Post-Mortem` table, updated badge overlay, 0 console errors).
Traces: S-006, R-012, R-014, D-002, D-006, DC-06, DC-07
Status: active

## L-017 Lock fallback batches strictly to the player-selected language

Date: 2026-12-07
Stage: build
Type: DEVIATION
What: Expanded `fallback_snippets.json` to 72 snippets covering all 34 DC-03 languages (balanced valid/defective pairs per language) and updated `load_fallback_batch` in `catalog.py` to return 10 snippets exclusively in the selected language instead of rotating other tier languages.
Why: User requested on 2026-12-07 that dealt code remain strictly in the chosen language for the tier/run rather than rotating across tier languages.
Basis: ACTUAL
Evidence: User instruction on 2026-12-07; `python -m pytest agentic_ai/code_matrix/tests -v` (58 passed) and `SnippetBatch.model_validate` across all 34 languages passed (Chrome re-check skipped because `DevToolsActivePort` was absent).
Traces: D-005, L-005, R-001, R-005, R-006, R-009
Status: superseded by L-018

## L-018 Expand offline fallback bank to 10 unique snippets for all 34 languages

Date: 2026-12-07
Stage: build
Type: DEVIATION
What: Expanded `fallback_snippets.json` to 340 unique curated snippets (10 per language, 5 valid and 5 defective across all 34 DC-03 languages) while preserving the two-mode (`polyglot` and `single`) structure.
Why: Eliminates repeated questions in offline fallback mode per user instruction dated 2026-12-07 while keeping Polyglot tiers locked to one selected language per tier.
Basis: ACTUAL
Evidence: User instruction on 2026-12-07; `python -m pytest agentic_ai/code_matrix/tests -v` (58 passed) and `SnippetBatch.model_validate` across all 34 languages verified 340 unique snippets.
Traces: D-005, L-005, L-017, R-005, R-006, R-009
Status: active

## L-019 Trim T-001: remove the SP-001 spike harness

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Deleted `spike_component.py` and `spike_component/index.html`.
Why: The app never loaded them and SP-001 is closed (B1, B7).
Basis: ACTUAL
Evidence: Commit d12a7bf, 202 source lines removed; `python -m pytest tests -q` 58 passed.
Traces: R-008, R-011, SP-001, L-008
Status: active

## L-020 Trim T-002: remove unused Python progression rules

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Deleted `speed_for_cleared` and `advance_polyglot_tier` from `progression.py` with their two tests (TT-001, TT-002).
Why: Only tests called them; the game runs these rules in `arcade_component/index.html` (B7).
Basis: ACTUAL
Evidence: Commit ec59693, 32 source and 30 test lines removed; `python -m pytest tests -q` 45 passed; user accepted manual checks for R-005 and R-006 on 2026-12-07.
Traces: R-005, R-006, L-011
Status: active

## L-021 Trim T-003: drop component fields nothing reads

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Removed the arcade `language` arg, the badge `mode` arg, and the emitted `highest_tier_cleared`, `cleared_count` and `remaining` fields.
Why: Neither side of the component bridge read them (B7).
Basis: ACTUAL
Evidence: Commit c0d5d95, 12 source lines removed; `python -m pytest tests -q` 45 passed.
Traces: R-005, R-006, R-010, L-010, L-011, L-014
Status: active

## L-022 Trim T-005: remove the unused token split from telemetry

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Removed `BatchTelemetry.input_tokens` and `output_tokens`.
Why: They were written but never read (B7); cost is computed from the same counts.
Basis: ACTUAL
Evidence: Commit 709475b, 6 source lines removed; `python -m pytest tests -q` 45 passed.
Traces: R-012, L-012
Status: active

## L-023 Trim T-007: remove the GEMINI_MODEL override

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Removed the `GEMINI_MODEL` secret, the `model` parameter of `generate_batch`, and the `default` parameter of `_read_secret`; this drops the override in `docs/KICKOFF/PLAN.md` Notes.
Why: The model has one value and the constraint swaps it by editing `llm_client.py` (B5).
Basis: ACTUAL
Evidence: Commit 6840667, net 2 source lines removed; `python -m pytest tests -q` 45 passed.
Traces: R-008, L-012
Status: active

## L-024 Trim T-004: drop guards on internal catalog and asset data

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Removed the tier, language, file and bank-shape checks in `catalog.py` and the asset check in `badges.py`, with the assertions that tested them (TT-004).
Why: Only project code and project files reach these functions (B4).
Basis: ACTUAL
Evidence: Commit 92af418, net 15 source and 6 test lines removed; `python -m pytest tests -q` 45 passed.
Traces: R-001, R-009, R-010, L-010, L-014
Status: active

## L-025 Trim T-008: remove the `.parsed` response fallback

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Removed the `response.parsed` branch from `_parse_response`.
Why: google-genai derives it from the same text, and an empty response is already retried (B4).
Basis: ACTUAL
Evidence: Commit 95cdddf, 3 source lines removed; `python -m pytest tests -q` 45 passed.
Traces: R-008, L-012
Status: active

## L-026 Trim T-006: drop arcade defaults for args the host always sends

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Removed the argument fallbacks and the duplicate speed table in `arcade_component/index.html`.
Why: `app.py` passes every argument, so the fallbacks could not apply (B4).
Basis: ACTUAL
Evidence: Commit b38cfde, net 6 source lines removed; `python -m pytest tests -q` 45 passed.
Traces: R-003, R-006, L-010
Status: active

## L-027 Trim T-009: fail loudly on a bad MAX_BATCHES_PER_SESSION

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: A non-integer cap now raises `ValueError` instead of becoming 10; the redundant `max(0, ...)` clamp is gone and a negative cap still blocks live batches.
Why: T1 requires bad external input to be reported, not replaced.
Basis: ACTUAL
Evidence: Commit b0a8b46, net 4 source lines removed; `python -m pytest tests -q` 45 passed.
Traces: R-013, D-006, L-013
Status: active

## L-028 Trim T-010: inline path parameters nobody sets

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Removed `load_fallback_batch(path=)` and `build_badge_payload(assets_dir=)`; both use the module constant.
Why: No caller passed either parameter (B5).
Basis: ACTUAL
Evidence: Commit 5e590d1, net 9 source lines removed; `python -m pytest tests -q` 45 passed.
Traces: R-009, R-010, L-010, L-014
Status: active

## L-029 Trim T-011: drop repeated strips of the API key

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Removed the repeated `.strip()` checks on `api_key`; the `configured_code` strip in `is_access_granted` was left in place.
Why: The key arrives stripped or None (B4); a kept R-013 test passes a whitespace-only access code.
Basis: ACTUAL
Evidence: Commit 40355a6, 4 source lines simplified; `python -m pytest tests -q` 45 passed; `tests/test_access_and_quota.py:15`.
Traces: R-013, L-012, L-013
Status: active

## L-030 Trim T-012: drop defaults on dicts the app builds itself

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Badge, run-outcome and post-mortem code index their keys directly instead of supplying fallbacks.
Why: `build_run_outcome` and the arcade strike log always set those keys (B4).
Basis: ACTUAL
Evidence: Commit 3180fa8, net 1 source line removed; `python -m pytest tests -q` 45 passed.
Traces: R-010, R-012, L-014, L-016
Status: active

## L-031 Trim TT-003: drop duplicated fallback bank assertions

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Removed the batch size, language and balance assertions from `tests/test_progression.py` and renamed the test for its rotation check.
Why: `tests/test_catalog_and_fallback.py` already makes them for every language (B11).
Basis: ACTUAL
Evidence: Commit 6cd4171, net 5 test lines removed; `python -m pytest tests -q` 45 passed.
Traces: R-009, L-011
Status: active

## L-032 Trim TT-007: drop the refill comparison test

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Removed `test_r008_refill_request_deduplication`.
Why: It asserted a single `>` comparison, and no R-008 criterion covers refill deduplication (B10).
Basis: ACTUAL
Evidence: Commit 9da6a8d, 7 test lines removed; `python -m pytest tests -q` 44 passed.
Traces: R-008, L-011
Status: active

## L-033 Trim TT-008: drop assertions on absent dictionary keys

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Removed the footer-key and portrait-key assertions from the badge rules test and renamed it.
Why: They checked key names in an internal dict, not the rendered badge (B10).
Basis: ACTUAL
Evidence: Commit 8adf670, net 2 test lines removed; `python -m pytest tests -q` 44 passed.
Traces: R-010, L-014
Status: active

## L-034 Trim TT-009: assert the cost as a literal value

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: The telemetry test expects a literal USD value instead of calling `estimate_cost_usd`.
Why: The assertion computed its expectation with the code under test and could not fail (B10).
Basis: ACTUAL
Evidence: Commit b6a42b2, 1 test line changed; `python -m pytest tests -q` 44 passed.
Traces: R-012, L-012
Status: active

## L-035 Trim TC-001: split the playing screen function

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Moved the batch mode banner and arcade event handling out of `render_playing_screen`.
Why: One 46-line function did three jobs (CL2, CL3).
Basis: ACTUAL
Evidence: Commit c6bf4a2, 22 lines added and 15 removed; `python -m pytest tests -q` 44 passed.
Traces: R-004, R-008, R-009, L-010
Status: active

## L-036 Trim TC-002: catch Exception plainly

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Replaced `except (ValidationError, ValueError, Exception)` with `except Exception` and dropped the unused import.
Why: The tuple looked selective but caught everything (CL6).
Basis: ACTUAL
Evidence: Commit a4a2cda, 2 source lines changed; `python -m pytest tests -q` 44 passed.
Traces: R-008, L-012
Status: active

## L-037 Trim TC-003: return explicitly after st.rerun

Date: 2026-12-07
Stage: trim
Type: CHANGE
What: Added `return` after the tier-cleared and access-unlock reruns.
Why: Control flow depended on knowing that `st.rerun()` raises (CL6).
Basis: ACTUAL
Evidence: Commit 7cfbbed, 2 source lines added; `python -m pytest tests -q` 44 passed.
Traces: R-005, R-013, L-011, L-013
Status: active

## L-038 Proposal: take the award quote from the awarded tier

Date: 2026-12-07
Stage: trim
Type: PROPOSAL
What: After clearing Tier 1 and failing Tier 2, the award names the Tier 1 presenter but quotes the Tier 2 batch roast; quote the awarded tier instead.
Why: The quote is attributed to the wrong presenter.
Basis: ACTUAL
Evidence: `app.py:185` stores the current batch roast and `app.py:160` picks the presenter of the highest cleared tier.
Traces: R-010
Status: accepted

## L-039 Proposal: fix the example secrets file

Date: 2026-12-07
Stage: trim
Type: PROPOSAL
What: Remove the doubled `=` in `.streamlit/secrets.toml.example`.
Why: A copy of the file does not parse as TOML, and `_read_secret` ignores the error.
Basis: ACTUAL
Evidence: `.streamlit/secrets.toml.example` line 1 reads `GEMINI_API_KEY = = "YOUR-GEMINI-API-KEY"`.
Traces: R-009, R-013
Status: accepted

## L-040 Proposal: add a dependency manifest

Date: 2026-12-07
Stage: trim
Type: PROPOSAL
What: Add `requirements.txt` listing streamlit, google-genai and pydantic.
Why: Streamlit Community Cloud needs it to install the runtime dependencies.
Basis: ACTUAL
Evidence: The project has no `requirements.txt` or `pyproject.toml`; SPEC.md constraint names Streamlit Community Cloud.
Traces: R-008, R-009
Status: accepted

## L-041 Proposal: update the token price constants

Date: 2026-12-07
Stage: trim
Type: PROPOSAL
What: Check Google's price page and update the input and output rates in `llm_client.py`.
Why: Third-party listings give $0.25 and $1.50 per 1M tokens against the coded $0.075 and $0.30, which would understate the displayed cost.
Basis: SPECULATIVE
Evidence: `llm_client.py:12-13`; web search on 2026-12-07, not confirmed against Google's own page.
Traces: R-012, D-006
Status: accepted

## L-042 Proposal: reject a negative batch cap

Date: 2026-12-07
Stage: trim
Type: PROPOSAL
What: Report a negative `MAX_BATCHES_PER_SESSION` as an error.
Why: It is accepted silently and behaves as zero.
Basis: ACTUAL
Evidence: Setting the value to `-1` and starting a run shows "Fallback Mode (Session batch cap reached)".
Traces: R-013, L-027
Status: open

## L-043 Proposal: remove the remaining internal fallback defaults

Date: 2026-12-07
Stage: trim
Type: PROPOSAL
What: Remove defaults on internal data that lay outside the approved findings.
Why: They are the same pattern as T-004, T-006 and T-012 (B4).
Basis: ACTUAL
Evidence: `app.py:178` and `app.py:187`, `badges.py:51`, `catalog.py:107`, `arcade_component/index.html:378`.
Traces: R-010, L-030
Status: open

## L-044 Proposal: rename DEFAULT_MODEL

Date: 2026-12-07
Stage: trim
Type: PROPOSAL
What: Rename `DEFAULT_MODEL` to `MODEL`.
Why: Nothing can override it since T-007, so "default" misleads (CL1).
Basis: ACTUAL
Evidence: `llm_client.py:10` and `llm_client.py:178`.
Traces: R-008, L-023
Status: open

## L-045 Quote the awarded tier on the presenter award

Date: 2026-12-07
Stage: build
Type: CHANGE
What: A game over after a cleared tier now keeps that tier's roast for the award and badge (accepts L-038).
Why: The quote was attributed to the wrong presenter; user instruction "L-038 fix" on 2026-12-07.
Basis: ACTUAL
Evidence: `test_r010_award_quotes_the_roast_of_the_awarded_tier` failed before the change and passes after; `python -m pytest tests -q` 46 passed.
Traces: R-010, L-038
Status: active

## L-046 Fix the example secrets file

Date: 2026-12-07
Stage: build
Type: CHANGE
What: The user removed the doubled `=` from `.streamlit/secrets.toml.example` (accepts L-039).
Why: A copy of the file did not parse; user message "L-039 I fixed" on 2026-12-07.
Basis: ACTUAL
Evidence: `toml.load` parses the file and returns the key `GEMINI_API_KEY`.
Traces: R-009, L-039
Status: active

## L-047 Add requirements.txt with pinned versions

Date: 2026-12-07
Stage: build
Type: CHANGE
What: Added `requirements.txt` pinning streamlit 1.55.0, google-genai 1.70.0 and pydantic 2.12.5 (accepts L-040).
Why: User instruction on 2026-12-07; unpinned names resolved to google-genai 3.8.0, a major version the app was not tested on.
Basis: ACTUAL
Evidence: `pip install --dry-run --python-version 3.11 -r requirements.txt` resolves all three pins.
Traces: R-008, R-009, L-040
Status: active

## L-048 Limit snippet length in the Gemini response schema

Date: 2026-12-07
Stage: build
Type: CHANGE
What: The response schema asks for `code` as a list of 3 to 5 strings, which `llm_client.py` joins into the DC-02 string before validation.
Why: Live batches were rejected for 2-line snippets; user chose the 3-5 line limit on 2026-12-07.
Basis: ACTUAL
Evidence: `test_r008_code_sent_as_a_list_of_lines_keeps_its_indentation` passes; 6 of 6 live batches stayed live (one needed the retry for a defect category).
Traces: R-008, D-004, DC-02
Status: active

## L-049 Proposal: limit defect categories in the response schema

Date: 2026-12-07
Stage: build
Type: PROPOSAL
What: Constrain `defect_category` to the four allowed values plus `none` in the response schema.
Why: A live attempt returned `race_condition` and cost a retry.
Basis: ACTUAL
Evidence: Live Verilog batch on 2026-12-07 failed validation on `defect_category 'race_condition'`.
Traces: R-008, L-048
Status: open

## L-050 Proposal: count failed live attempts against the batch cap

Date: 2026-12-07
Stage: close
Type: PROPOSAL
What: Make failed generation attempts count toward `MAX_BATCHES_PER_SESSION`, or cap them separately.
Why: A batch that fails validation twice spends tokens and leaves the cap unchanged.
Basis: ACTUAL
Evidence: `llm_client.py:158` returns `batches_generated=0` on fallback; the first live run on 2026-12-07 used 2043 tokens with 0 batches counted.
Traces: R-013, D-006
Status: open

## L-051 Close out SPEC 0.2

Date: 2026-12-07
Stage: close
Type: CLOSE
What: Closed out SPEC version 0.2 with 22 of 24 trim findings applied and 2 declined.
Why: The user instructed "Close out" after a successful browser run on 2026-12-07.
Basis: ACTUAL
Evidence: `docs/CLOSE-OUT.md`; `python -m pytest tests -q` 46 passed at 208efa0.
Traces: L-050
Status: active

## L-052 Update the token price constants

Date: 2026-12-25
Stage: build
Type: CHANGE
What: Set the input and output rates in `llm_client.py` to $0.25 and $1.50 per 1M tokens (accepts L-041).
Why: The coded $0.075 and $0.30 understated the displayed cost.
Basis: ACTUAL
Evidence: User instruction on 2026-12-25; the same rates as `WWE_Hallmark/app.py` for the same model. Not checked against Google's price page.
Traces: R-012, D-006, L-041
Status: active

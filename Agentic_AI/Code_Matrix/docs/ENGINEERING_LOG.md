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

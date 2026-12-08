# DESIGN: Code_Matrix (SPEC version: 0.2)

## Shape

1. **Streamlit Host Shell** (`st.session_state`): enforces optional access gate, owns run config (DC-01), mode/tier/language selection, session quota & token telemetry (DC-07), presenter awards, and Incident Post-Mortem views (DC-06).
2. **Catalog & Fallback Store**: holds the static 5-tier 32-language roster and presenter metadata (DC-03), plus curated 50-snippet `fallback_snippets.json`.
3. **LLM Client Boundary** (`llm_client.py`): calls `gemini-3.1-flash-lite` via `google-genai` structured output, validates DC-02 schema and fairness rules, retries once, tracks token usage/cost, and switches to fallback on error or quota exhaustion.
4. **Badge Asset Store** (`assets/badges/`): holds six pre-converted 1200×675 PNG base templates (from `images/*.jpeg`, DC-05); Python encodes only the earned PNG as a base64 data URI at run end.
5. **Arcade Custom Component** (`declare_component`, vanilla HTML5/JS `<canvas>`): runs the 60 FPS descending-card loop, drag/keyboard/40px flick triage, single-resolution lock, 3-strike / 9-card / 5-card escalation rules, and emits `need_batch` or `round_complete` events to Python.
6. **Badge Export Component** (`declare_component`, vanilla HTML5/JS `<canvas>`): composites run stats and "100% Jive Certified" footer onto the earned base PNG data URI and executes `navigator.share` or desktop PNG download + clipboard copy.
7. **Data Flow**: Host Shell -> `llm_client.py` (or Fallback Store) -> 10-snippet batch -> Arcade Component -> `need_batch` (Single Language async refill) / `round_complete` (DC-04 events) -> Host Shell (DC-06/DC-07) -> Badge Export Component.

## Decisions

### D-001 Bidirectional Streamlit Custom Component Bridge

Decision: Use zero-build `st.components.v1.declare_component` (plain HTML5/JS speaking Streamlit's `postMessage` protocol) with a stable `key` for both the Arcade and Badge Export `<canvas>` components.
Options: `st.components.v2.component`, newer API with stricter Streamlit version coupling on Community Cloud | `st.components.v1.html` + separate FastAPI/WebSocket sidecar, violates single-app Community Cloud free-tier deployment.
Why: `st.components.v1.html` is one-way and cannot return strike/outcome payloads or trigger Single Language mid-run batch refills; `declare_component` adds bidirectional messaging with zero npm build step and keeps deployment inside Streamlit Community Cloud.
Basis: ACTUAL
Traces: R-003, R-004, R-005, R-006, R-008, R-011, R-012 | constraint: vanilla HTML5/JS `<canvas>` component; Streamlit Community Cloud deployment
Revisit when: SP-001 shows `declare_component` unmounts the `<canvas>` iframe on `setComponentValue` reruns or Streamlit's iframe sandbox blocks `navigator.share`, file download, and clipboard APIs.
Status: active

### D-002 Client/Server Active-Round State Split

Decision: Keep active-round arcade state inside the JS `<canvas>` component and cross-tier orchestration, batch fetching, telemetry, and post-run views in Python `st.session_state`, exchanging only `need_batch` and `round_complete` events.
Options: Per-card round-trip to Python on every sort, causes Streamlit rerun flicker between cards and breaks 60 FPS arcade pacing.
Why: Local JS ownership guarantees atomic per-card single-resolution locking (R-004), immediate 3-strike cutoff (R-007), smooth 60 FPS descent (R-003), and uninterrupted Single Language escalation (R-006) while keeping Python responsible for orchestration and auditability (R-012).
Basis: ACTUAL
Traces: R-003, R-004, R-005, R-006, R-007, R-008, R-012, DC-04, DC-06 | constraint: Streamlit host shell; 60 FPS `<canvas>` arcade loop
Revisit when: A requirement demands server-authoritative anti-cheat or mid-round server persistence.
Status: active

### D-003 Taint-Free Badge Asset Delivery via Base64 Data URI

Decision: Pre-convert the six `images/*.jpeg` files once into 1200×675 PNGs under `assets/badges/` and pass only the single earned PNG to the Badge Export `<canvas>` component as a `data:image/png;base64,...` URI at run end.
Options: Streamlit `enableStaticServing = true` under `static/badges/`, duplicates/diverges from `assets/badges/` and adds reverse-proxy path fragility | Server-side Pillow compositing with `st.download_button`, fails R-011 single-click `navigator.share` / clipboard flow and Constraint 2.
Why: Preserves the canonical `assets/badges/` path (DC-05), avoids exposing project root or `.streamlit/secrets.toml` through a component static path, and guarantees `canvas.toBlob()` never throws a CORS `SecurityError`.
Basis: ACTUAL
Traces: R-010, R-011, DC-05 | constraint: pre-generated 1200×675 PNGs under `assets/badges/`; client-side badge compositing
Revisit when: Badge base PNGs exceed ~2 MB each and cause perceptible component payload lag.
Status: active

### D-004 LLM Structured-Output Validation and Retry/Fallback Boundary

Decision: Isolate Gemini calls in `llm_client.py` using `google-genai` structured output bound to a Pydantic v2 `SnippetBatch` schema plus a fairness validator (10 snippets, 3–5 lines, `bug_line` consistency, 4–6 valid), retrying once on API/validation failure before falling back transparently to `fallback_snippets.json`.
Options: Raw `json.loads` with manual dict checks and zero retries, drops to fallback on transient API errors and duplicates schema logic | 3 retries with exponential backoff, stalls 1-to-4 minute mobile sessions.
Why: Enforces DC-02 and R-008 fairness guardrails at the boundary, reuses Pydantic already shipped with `google-genai`, records exact `usage_metadata` tokens (DC-07), and guarantees gameplay never starts on malformed payloads or crashes on API failure.
Basis: ACTUAL
Traces: R-008, R-009, R-012, DC-02, DC-07 | constraint: `gemini-3.1-flash-lite` via `google-genai` isolated in `llm_client.py`
Revisit when: Runtime provider toggle (`<later>`) is promoted to an active requirement and requires a shared multi-provider adapter interface.
Status: active

### D-005 Offline Fallback Bank Coverage and Cycling

Decision: Ship `fallback_snippets.json` with 10 curated snippets per tier (50 total, 5 valid / 5 defective per tier across representative tier languages, plus tier presenter roasts), dealing matching-language snippets first and cycling/shuffling remaining tier snippets (labeled with each snippet's true language) when unbanked languages or endless Single Language rounds occur in fallback mode.
Options: Curate 6–10 snippets for every single one of the 32 languages (192–320 total), high authoring and defect-accuracy risk across esoteric Tier 3–5 languages | Lock fallback mode to 1 demo language per tier, violates R-001/R-002 selectable roster in offline play.
Why: Exceeds R-009's ≥3/tier floor, completes a full 9-card Polyglot tier without repeats (R-005), supports endless Single Language escalation (R-006), and keeps all 32 languages selectable without broken states.
Basis: ACTUAL
Traces: R-001, R-002, R-005, R-006, R-009, DC-03 | constraint: offline fallback snippets in `fallback_snippets.json`
Revisit when: Offline demo feedback requests dedicated native-language fallback banks for specific unbanked languages.
Status: active

### D-006 Access Gate, Session Batch Cap, and Static Cost Telemetry

Decision: Read optional `.streamlit/secrets.toml` keys (`GEMINI_API_KEY`, `ACCESS_CODE`, `MAX_BATCHES_PER_SESSION` defaulting to `10`), showing a pre-game gate with code input plus one-click "Play Offline Demo" only when `ACCESS_CODE` is configured, switching cleanly to fallback when the batch cap or missing key is reached, and estimating `estimated_cost_usd` via static per-1M token constants in `llm_client.py`.
Options: Mandatory `ACCESS_CODE` and `GEMINI_API_KEY` hard-fail at startup, breaks local dev and R-009/R-013 demo fallback | Runtime HTTP pricing lookup, adds an unnecessary external dependency.
Why: Protects promotional Gemini credits on public Streamlit Community Cloud deployments while keeping local zero-config runs and unauthenticated demo play functional.
Basis: ACTUAL
Traces: R-009, R-012, R-013, DC-01, DC-07 | constraint: `.streamlit/secrets.toml` config; no database; Streamlit Community Cloud deployment
Revisit when: Gemini Flash Lite pricing changes materially or multi-provider telemetry (`<later>`) is added.
Status: active

## Spikes

### SP-001 Custom Component Iframe Lifecycle and Share/Download Sandbox Verification

Blocks: D-001, R-008, R-011
Timebox: half a session (S)
Exit: Minimal local `declare_component` harness run under `streamlit run` demonstrates: (1) a running `requestAnimationFrame` `<canvas>` state survives a Python rerun triggered by `setComponentValue({event: "need_batch"})` and receives updated `args` without resetting; (2) `canvas.toBlob()` on a base64 PNG data URI executes without `SecurityError`; (3) `<a download>` PNG export, `navigator.clipboard.writeText`, and `navigator.canShare` behavior are observed and documented under Streamlit's iframe sandbox (identifying whether clipboard/share needs a top-level fallback notice).
Result: Verified 2026-12-07 on Streamlit 1.55.0 in Chrome (`spike_component.py`): (1) `requestAnimationFrame` `<canvas>` persisted across `setComponentValue({event: "need_batch"})` + `st.rerun()` (`mountId=9ge7g630` unchanged, `batchId` updated `1 -> 2 -> 3`, `frameCount` incremented `109 -> 8529` without reset); (2) `exportCanvas.toBlob("image/png")` over a `data:image/png;base64,...` URI succeeded (`ok: true, size: 1334`, no `SecurityError`); (3) Component iframe sandbox (`allow-forms allow-modals allow-popups allow-popups-to-escape-sandbox allow-same-origin allow-scripts allow-downloads`) allowed `<a download>` (`ok: true`), `navigator.clipboard.writeText` (`ok: true`), and `navigator.canShare({files})` (`hasShare: true, hasCanShare: true, canShareFiles: true`), with 0 console errors (no top-level fallback notice required).

## Assumptions

- System monospace font stack (`'Courier New', Courier, monospace`) satisfies R-014 retro CRT styling without external font CDN requests.
- Default `MAX_BATCHES_PER_SESSION = 10` covers a complete 5-tier Polyglot Master run with retries or ~100 Single Language snippets.
- Default descent timing constants (Slow ~12s, Medium ~8s, Fast ~5s, Overdrive ~3.5s; Down/S fast-drop 4x) yield 1-to-4 minute runs per SPEC `<goal><success>`.
- Static input/output token rate constants in `llm_client.py` for `gemini-3.1-flash-lite` are sufficient for DC-07 estimated cost display.

## Open questions

- None (custom component iframe persistence and sandbox share/download behavior converted to SP-001).

## Rejected (do not revisit without new evidence)

- `st.components.v1.html` + separate FastAPI/WebSocket backend: violates free single-app Streamlit Community Cloud deployment.
- `st.components.v2.component`: newer API with unnecessary Streamlit version-pinning risk on Community Cloud.
- Per-card JS -> Python Streamlit rerun: breaks 60 FPS arcade smoothness with inter-card flicker.
- Exposing repo root via `declare_component` or `enableStaticServing` mirror: risks `.streamlit/secrets.toml` exposure or Cloud reverse-proxy path drift.
- Server-side Pillow badge compositing only: fails R-011 single-click `navigator.share` / clipboard UX and Constraint 2.
- Hand-authoring 192–320 fallback snippets across all 32 languages: excessive maintenance and correctness risk on esoteric Tier 3–5 languages.
- Runtime external pricing API fetch: unnecessary network dependency for portfolio telemetry.

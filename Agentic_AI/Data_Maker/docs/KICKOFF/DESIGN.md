# DESIGN: synthetic-data-generator (SPEC version: 0.10)

## Shape

- `core`: input checker, pipeline `run()`, CSV writer, report formatter. The CLI and the web UI both call it.
- `model`: `ModelService` interface with `generate`, `judge`, `repair`, `suggest_schema`, `metered`. `GeminiService` is the real implementation; a scripted `FakeModel` exists in tests only.
- `cli`: argparse front end (`python -m data_maker`).
- `web`: stdlib HTTP front end bound to 127.0.0.1 (`python -m data_maker.web`).
- `comic`: the characters on the web page: their panels, remarks, and reports (D-011).
- Flow: inputs → generate a batch → schema check → judge (all rows, or a sample) → one repair per rejection → schema check of the repair → append to CSV → report.

## Decisions

### D-001 One core pipeline, two thin front ends

Decision: The CLI and the web UI both call one core `run()` and one input checker.
Options: separate pipelines per front end (duplicates checks; risks R-019 "same validation") | web UI runs the CLI as a subprocess (R-021 would depend on parsing terminal output)
Why: R-019 needs identical validation and R-021 needs the same values as the report file.
Basis: ACTUAL
Traces: R-001, R-002, R-003, R-019, R-020, R-021
Revisit when: a front end needs behavior the core cannot expose.
Status: active

### D-002 Model client is google-genai; key from GEMINI_API_KEY

Decision: Call `gemini-3.1-flash-lite` through the official `google-genai` SDK, reading the key from the `GEMINI_API_KEY` environment variable.
Options: raw REST via urllib (hand-rolled auth, retry, and error parsing) | google-generativeai (legacy, deprecated SDK)
Why: It is the only dependency the constraints allow, and the key never touches a file.
Basis: ACTUAL
Traces: R-004 | constraints: model, deps, API key
Revisit when: SP-001 shows the SDK cannot reach the model or cannot distinguish a quota refusal.
Status: active

### D-003 JSON mode, all values as strings

Decision: Each request uses JSON output with a response schema: an array of objects keyed by field name, every value a string. All type parsing is local. A reply that cannot be read in the shape its request asked for raises `ModelFailure`.
Options: CSV text from the model (quoting and escaping failures) | function calling (more ceremony, same result)
Why: Local parsing makes R-005 uniform; "12.5" as integer and "2026-02-30" as date are rejected by the same code.
Basis: ACTUAL
Traces: R-004, R-005 | constraint: LLM writes rows directly
Revisit when: SP-001 shows the response schema is unsupported on this model.
Status: active

### D-004 ModelService seam with a scripted stand-in

Decision: The core takes a `ModelService` as a parameter; tests pass a `FakeModel` that returns scripted rows, verdicts, and repairs and counts calls. A verdict is per row and lists failed checks from {a, b, c}.
Options: monkeypatch the SDK (ties tests to SDK internals) | record and replay HTTP (extra dependency, live recording)
Why: It answers the SPEC open question on test fixtures and gives a deterministic test of "exactly one repair request per rejected row".
Basis: ACTUAL
Traces: R-009, R-011, R-012, R-013 | open question: test fixtures
Revisit when: the stand-in drifts from the real service's behavior.
Status: active

### D-005 Batched pipeline with deterministic sampling

Decision: Generate in batches of 50, requesting N rows in total with no top-up. Judge in batches of 50. Judge all of the first 100 schema-valid rows, then fix the R-009 rate once. After that, judge schema-valid row i (counted from 1 after the first 100) when floor(i*rate) > floor((i-1)*rate). One repair request per rejected row; a repaired row gets the schema check only and is not counted as judged. The one exception to no top-up is R-024: after a failed judging request, the rows awaiting its verdict are generated again once.
Options: random sampling (done checks not repeatable; seeding is F-15, in later) | every k-th row (40%, 60%, and 80% have no integer k)
Why: It gives an exact, repeatable rate for the R-009 and R-010 checks.
Basis: ACTUAL
Traces: R-008, R-009, R-010, R-011, R-013, R-014, R-024 | constraint: batches | non_goals: replacement rows, re-judging repairs
Revisit when: a batch of 50 exceeds the model's output limit (SP-001).
Status: active

### D-006 Write the CSV as rows are accepted; report beside it

Decision: After inputs pass their checks, truncate the CSV and write the header before the first model call; append each row once accepted. On a quota or rate-limit refusal, stop, print the report and summary line, and exit 1. The report goes to `<csv stem>.report.txt` beside the CSV, overwritten each run.
Options: hold rows in memory and write at the end (an unwritable path is found only after spending model calls)
Why: R-007 catches a bad path before any model call, and R-006's partial output falls out naturally.
Basis: ACTUAL
Traces: R-006, R-007, R-010, R-015, R-016 | DC-02, DC-03
Revisit when: DC-02 or DC-03 change.
Status: active

### D-007 Schema text format

Decision: Inline form is `name:type, name:type`; a schema file holds the same text, separated by commas or newlines. The suggestion (R-017) prints exactly the inline form.
Options: JSON (hard to quote inline in a shell) | YAML (a dependency)
Why: One form serves R-002, R-017, and R-018, so a pasted suggestion works unchanged.
Basis: ACTUAL
Traces: R-002, R-017, R-018 | DC-01
Revisit when: field names need commas or colons.
Status: active

### D-008 CLI flags

Decision: argparse with `--description`, `--schema` or `--schema-file` (mutually exclusive), `--rows`, and `--out` (required unless in suggestion mode: no schema given). Exit 0 on success, non-zero on every failure.
Options: click or typer (a dependency) | positional arguments (ambiguous once the schema is optional)
Why: Stdlib only, and argparse already rejects a schema given both ways (R-002).
Basis: ACTUAL
Traces: R-001, R-002, R-003, R-007, R-017
Revisit when: a new input is added to the SPEC.
Status: active

### D-009 Web UI on stdlib http.server, loopback only

Decision: `ThreadingHTTPServer` bound to 127.0.0.1:8765 with `GET /` (form), `POST /run` (synchronous run, renders report or input errors), and `GET /download` (last run's CSV from memory, as an attachment). Address reuse is turned off, so a second server on the same port fails to start (R-025).
Options: Flask (a dependency) | FastAPI plus uvicorn (two or more dependencies; async not needed)
Why: The constraints and R-022 are met with no dependency; binding to loopback refuses other machines.
Basis: ACTUAL
Traces: R-019, R-020, R-021, R-022, R-025 | constraint: deps
Revisit when: a blocking request becomes a problem (no performance budget today).
Status: active

### D-010 uv project, stdlib unittest

Decision: `pyproject.toml` managed by uv, Python >=3.11 (the floor of the spiked google-genai 3.6.1); tests run with `uv run python -m unittest`. Live smoke tests run with `GEMINI_API_KEY` set and are skipped without it.
Options: pytest (a dev dependency) | plain venv with requirements.txt (manual setup)
Why: Fewest dependencies, one repeatable command for every done check, and the stand-in test R-013 needs.
Basis: ACTUAL
Traces: R-013 | constraints: Python, deps
Revisit when: the test count makes unittest awkward.
Status: active

### D-011 Web page streamed as the run progresses

Decision: `POST /run` writes the page in parts: the form, then a panel the first time the run reaches generating, judging, and repairing, each below the one before. When the run ends, CSS hides those panels and the reports, each with its character and remark, are written in their place. A `ModelService` wrapper in `comic` sees each step as its request is made and notes the rejected rows and their repairs. The rules for rejecting a row and keeping a repair are `core` functions that the pipeline and the retcon report share. The wrapper also knows whose request was made last, so a stopped run's error is given to that character. A one-line script scrolls to the panels as the run starts, and the form posts to `/run#report`, so the finished page and input errors are scrolled to as well. Styles live in `data_maker/theme.css`, inlined into the page; fonts are Bangers and Comic Neue from Google Fonts with installed fallbacks; the character images are served from `images/`.
Options: a background thread with the page polling a status route (shared state and JavaScript) | one loading screen for the whole run (does not follow the steps) | progress callbacks in `core` (changes the pipeline both front ends share) | one panel over the whole window, replaced at each step (built in S-013; passes too quickly to read)
Why: R-028 needs each step shown as it happens, and this keeps the synchronous run of D-009 with no new dependency or thread.
Basis: ACTUAL
Traces: R-027, R-028, R-029, R-030, R-031, R-032
Revisit when: a step must be shown that makes no model request.
Status: active

### D-012 Token counts reach a run through a metered service

Decision: `ModelService.metered(on_usage)` returns a service that calls `on_usage` with the token counts of each reply that carries them. `GeminiService` returns a copy of itself that shares its client, and reads the counts from the reply before checking it, so an unusable reply is still counted. The web wrapper of D-011 meters its model, once per run, and adds each count to the step whose request is in progress.
Options: totals kept on the one service the web server shares (two runs at once would mix) | counts returned by `generate`, `judge`, and `repair` (changes `core` and every caller) | thread-local storage (hidden state)
Why: R-033 needs each run's own counts by step.
Basis: ACTUAL
Traces: R-033
Revisit when: the command line needs the counts, or the client library stops reporting them.
Status: active

### D-013 Local contiguous primary_key generation and datetime type

Decision: Add `datetime` (`YYYY-MM-DDTHH:MM:SS`, verified via ASCII regex and `datetime.fromisoformat`) to `TYPE_CHECKS`, and add `primary_key` to `SCHEMA_TYPES` (at most one per schema, requiring at least one non-`primary_key` field). Strip `primary_key` fields via `model_fields()` before calling `model.generate`, `model.judge`, `model.repair`, `passes_schema`, `repair_problem`, and comic report row displays. Assign `primary_key` values inside `append_rows()` starting at `totals["delivered"] + 1`.
Options: pass batch start offset to the LLM prompt (model can still duplicate, skip, or reset IDs across batches and drops) | checkbox on integer columns (adds a second schema concept not representable in inline `name:type` text)
Why: Guarantees unique contiguous 1..N primary keys across 50-row batches, dropped/repaired rows, R-024 regenerations, and R-006 quota stops without relying on model arithmetic.
Basis: ACTUAL
Traces: R-002, R-005, R-034 | DC-01, DC-02
Revisit when: multi-table foreign keys (F-12) or custom starting offsets are requested.
Status: active

### D-014 Web UI dynamic column builder form

Decision: Replace the static schema `<textarea>` with `render_form()` emitting repeatable `.column-row` elements (`col_name` text input, `col_type` `<select>` over `SCHEMA_TYPES`, `Remove` button), a `<template>`, `+ Add Column` button, and a small inline script with zero dependencies. Parse submissions with `urllib.parse.parse_qs(..., keep_blank_values=True)` and pair columns via `itertools.zip_longest`, passing them to `check_inputs(..., columns=columns)` which reuses `validate_fields()`. Re-render the submitted form values (HTML-escaped) before streaming `/run` output.
Options: client-side serialization into a hidden `schema` text field (breaks when JS is unavailable and hides validation per row) | third-party frontend library (violates zero-added-dependency constraint)
Why: Eliminates confusing `name:type` text syntax while keeping CLI and web validation unified in `core.validate_fields()` and preserving the comic book theme (R-027).
Basis: ACTUAL
Traces: R-019, R-027, R-035 | D-001, D-009, D-011
Revisit when: schema suggestion or field-level options (e.g. ranges, nullability) are added to the web UI.
Status: active

## Spikes

### SP-001 Can google-genai drive gemini-3.1-flash-lite as D-002 and D-003 assume?

Blocks: D-002, D-003, D-005, R-006
Timebox: half a session
Exit: A script returns a JSON array of 50 string-valued rows for a 3-field schema; the exception class and status code for a quota or rate-limit refusal are recorded (SDK source or a forced 429); whether the SDK retries by default is recorded.
Result: Yes (2026-11-29, google-genai 3.6.1); D-002, D-003, and D-005 stand.

- JSON mode with a response schema returned 50 of 50 rows with exactly the schema keys and string values (finish reason STOP, 1,054 output tokens).
- A 429 raises `google.genai.errors.ClientError` with `code` 429 and `status` `RESOURCE_EXHAUSTED`. Every 4xx raises that class, so a quota refusal is identified by the code. Forced with a local stub, not observed from the live service.
- The client does not retry by default: with `retry_options` unset it makes one attempt, and the stub received one request.
- Without an explicit `api_key`, the SDK prefers `GOOGLE_API_KEY` over `GEMINI_API_KEY`, so D-002 needs `GEMINI_API_KEY` passed explicitly.

## Assumptions

- Style is minimalist_surgeon: user answer, 2026-11-29.
- Model-dependent done checks use FakeModel plus one live smoke test per model-touching slice: user answer 2b, 2026-11-29.
- Project root is `Agentic_AI/Data_Maker/` inside JiveRepo; JiveRepo git rules apply: user answer, 2026-11-29.
- Batch size 50: a mid-size request; SP-001 checks it.
- R-009 rejection rate is rejections / 100 schema-valid rows.
- A run that never reaches 100 schema-valid rows judged every row, so its sample rate shows 100%: SPEC silent; accepted 2026-11-29.
- A row the judge returns no verdict for is dropped and counted as judged and rejected, with no check failure counted: SPEC silent; accepted 2026-11-29.
- A repaired row that fails the schema check counts under schema-validation failures in DC-03: SPEC silent; accepted 2026-11-29.
- A suggested schema that fails DC-01 parsing exits non-zero with a message and prints no schema: SPEC silent; accepted 2026-11-29.
- SPEC 0.4 now states the four behaviors marked "SPEC silent" above.

## Open questions

- PII collision guard at T1 (blocks: nothing).

## Rejected (do not revisit without new evidence)

- Flask, FastAPI, click, typer, pytest, YAML: each adds a dependency the constraints do not need.
- Random sampling: not repeatable without seeding, which is F-15 (later).
- Web UI calling the CLI as a subprocess: R-021 would depend on parsing terminal text.
- CSV text from the model: quoting failures.

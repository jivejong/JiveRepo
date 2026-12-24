# PLAN: synthetic-data-generator (SPEC version: 0.10)

| Slice | Goal | Traces | Demonstrable result | Done check | Size | Depends |
| ----- | ---- | ------ | ------------------- | ---------- | ---- | ------- |
| SP-001 | Confirm google-genai drives gemini-3.1-flash-lite with JSON output; find the quota refusal shape | R-006 (blocks D-002, D-003, D-005) | Spike script prints 50 string-valued rows | `uv run --env-file .env --with google-genai python spikes/sp001_gemini.py`: prints 50 JSON rows; SPIKE log entry records exception class, status code, retry default | S | none |
| S-001 | Walking skeleton: description + inline schema → rows → schema check → CSV | R-004, R-005, R-007 | A real CSV of Ohio residents | Unit tests pass; live smoke command writes a CSV with the expected header | S | SP-001 |
| S-002 | Full input checks | R-001, R-002, R-003, R-007 | Bad inputs fail cleanly with no CSV | Unit tests pass, one per criterion | S | S-001 |
| S-003 | Judge, sampling, summary line | R-008, R-009, R-010, R-011, R-012, R-026 | Summary line shows judged, rejected, rate | Unit tests pass (rates for 5, 35, 50 rejections); live judge test rejects age -5, accepts 42 | M | S-002 |
| S-004 | Partial output on quota stop | R-006, R-010, R-023 | Quota stop leaves partial CSV, exits non-zero | Unit tests pass with FakeModel raising QuotaRefused on call 3 | S | S-003 |
| S-005 | One repair per rejected row | R-013, R-014 | Rejected rows come back repaired | Unit tests pass; repair calls equal rejections | S | S-004 |
| S-006 | DC-03 run report on terminal and file | R-015, R-016 | `out/residents.report.txt` matches the terminal | Unit tests pass; report file equals stdout report | S | S-005 |
| S-007 | Schema suggestion and paste-back | R-017, R-018 | Suggested schema prints and pastes back | Unit tests pass; live suggestion test passes | S | S-006 |
| S-008 | Local web UI | R-019, R-020, R-021, R-022 | Form at 127.0.0.1:8765 gives download and report | Unit tests pass; manual browser check passes | M | S-006 |
| S-009 | Regenerate once after a failed judging request | R-023, R-024 | One failed judging request no longer ends the run | Unit tests pass | S | S-008 |
| S-010 | One web server at a time | R-025 | A second server start fails, naming the address | Unit tests pass; manual two-server check passes | S | S-008 |
| S-011 | Tests for new Must cases | R-002 | Lowercase-type and letter-case cases are tested | Unit tests pass | S | S-008 |
| S-012 | Comic book theme | R-027, R-028 | Titled, themed page at 127.0.0.1:8765 | Unit tests pass; manual browser check passes | S | S-008 |
| S-013 | Characters during a run | R-028 | Stan Lee and Comic Book Guy appear as the run moves | Unit tests pass; manual live run in the browser passes | S | S-012 |
| S-014 | Characters and reports on the page | R-028, R-029, R-030, R-031 | Each character stays on the page with a remark and report | Unit tests pass; manual live run in the browser passes | M | S-013 |
| S-015 | Unreadable responses and errors in character | R-023, R-032 | A stopped run shows its reports and a character's error message | Unit tests pass; manual browser check passes | S | S-014 |
| S-016 | Token usage report | R-033 | Mr. Burns reports the run's tokens by step | Unit and live tests pass; manual live run in the browser passes | S | S-015 |
| S-017 | Local primary_key and datetime types | R-002, R-005, R-034 | Primary keys stay contiguous 1..N across batches; datetime validates as ISO | Unit tests pass | S | S-016 |
| S-018 | Web UI dynamic column builder | R-019, R-027, R-035 | Form uses column name input, type dropdown, and add/remove buttons | Unit tests pass | S | S-017 |

Sizes: 7 S + 2 M = 5.5 sessions = 11 hours at about 2 hours per session; appetite is 11 hours max (SPEC 0.3), so no margin.
Must slices (SP-001 to S-004) come before should slices (S-005 to S-008).
Deviation (2026-11-30): S-009 to S-011, added for SPEC 0.4, are not in the sizes above and fall outside the 11-hour appetite, which is unchanged.
Deviation (2026-11-30): S-012 to S-014, added for SPEC 0.5, are not in the sizes above and fall outside the 11-hour appetite, which is unchanged.
Deviation (2026-11-30): S-015, added for SPEC 0.7, is not in the sizes above and falls outside the 11-hour appetite, which is unchanged.
Deviation (2026-11-30): S-016, added for SPEC 0.8, is not in the sizes above and falls outside the 11-hour appetite, which is unchanged.
Deviation (2026-12-23): S-017 and S-018, added for SPEC 0.10, are not in the sizes above and fall outside the 11-hour appetite, which is unchanged.

Notes:
- Every done check also requires the full suite to pass: `uv run python -m unittest` exits 0.
- Live smoke tests live in `tests/test_live.py`, skipped when `GEMINI_API_KEY` is unset. A live done check means: with the key set, `uv run python -m unittest tests.test_live -v` passes with nothing skipped.
- A run that never reaches 100 schema-valid rows reports sample rate 100% (DESIGN Assumptions).
- A row with no judge verdict is dropped and counted judged and rejected, with no check failure counted (DESIGN Assumptions).
- A repaired row failing the schema check counts under schema-validation failures (DESIGN Assumptions).
- A suggestion that fails DC-01 parsing exits non-zero with a message (DESIGN Assumptions).
- Test data uses fictional values only; any IP address in tracked tests uses 203.0.113.x, except the loopback bind check in S-008.

## SP-001 Confirm google-genai drives gemini-3.1-flash-lite

Builds: A throwaway script requests 50 rows of `name:string, age:integer, city:string` as a JSON array of string-valued objects using a response schema, and reports the row count. Record from SDK source (`google.genai.errors`) or a forced 429 the exception class and HTTP status for a 429 / RESOURCE_EXHAUSTED refusal, and whether the client retries by default.
Touches: `spikes/` only; nothing enters the package.
Interfaces: none; the result feeds D-002, D-003, D-005 and is written to the DESIGN SP-001 Result line and a SPIKE log entry.
Done check: `uv run --env-file .env --with google-genai python spikes/sp001_gemini.py` prints a row count of 50 (or the count received); SPIKE entry holds the exception class, status code, and retry default. If JSON mode or 50-row batches fail, stop and reopen D-003 or D-005 with the user.
Not in this slice: ModelService (S-001); judge and repair prompts (S-003, S-005).

## S-001 Walking skeleton

Builds:
- R-004: rows come from `GeminiService.generate`, requesting N rows in batches of 50 (D-005), no top-up. Rows beyond those requested in a batch are discarded.
- R-005: a row is dropped if a schema key is missing, a key outside the schema is present, or a value is not a JSON string. Type parses: integer `-?\d+`; decimal `-?\d+(\.\d+)?`; boolean `true`/`false` case-insensitive; date a valid calendar date in `YYYY-MM-DD`; string anything, including empty.
- DC-02: header is the field names in schema order; booleans written lowercase; other values written as received; stdlib `csv` writer on a file opened with `newline=''`.
- R-007: open the file in truncate mode and write the header before the first model call (D-006); append rows as accepted.
- `pyproject.toml` (uv, Python >=3.11, dependency `google-genai`); `.gitignore` adds `out/`, `.venv/`, and `__pycache__/`.
Touches: `cli`, `core`, `model` (`GeminiService.generate`), `tests/` (`FakeModel`, D-004), `pyproject.toml`, `.gitignore`.
Interfaces:
- CLI `uv run python -m data_maker --description TEXT --schema "name:type, ..." --rows N --out PATH` (D-008)
- `parse_schema(text) -> list[Field]`, split on commas or newlines (D-007, DC-01)
- `ModelService.generate(description, fields, n) -> list[dict]` (D-004)
- `run(inputs, model, out_stream) -> RunResult` (D-001)
- env var `GEMINI_API_KEY` (D-002)
Done check:
- Unit: FakeModel returns 5 rows, 3 bad (`age:"12.5"`, date `"2026-02-30"`, an extra key): CSV holds exactly the 2 good rows. A second run to the same path leaves only the second run's content.
- Live smoke: `uv run python -m data_maker --description "adult residents of Ohio" --schema "name:string, age:integer, city:string, registered:boolean, birth_date:date" --rows 20 --out out/residents.csv` exits 0; first line is `name,age,city,registered,birth_date`; 0 to 20 data rows.
Not in this slice: `--schema-file` and input errors (S-002); judge (S-003).

## S-002 Full input checks

Builds:
- R-001: empty or missing `--description` exits non-zero with a message naming the description.
- R-002: `--schema-file` loads the same text format and gives a header identical to the inline run. An unreadable file, duplicate field name, or type outside DC-01 exits non-zero with a message naming the field (or the file, if unreadable). Both schema flags together is an argparse mutually-exclusive error.
- R-003: missing, non-integer, or outside 10..100000 exits non-zero and prints `allowed range: 10 to 100000`.
- R-007: unwritable `--out` exits non-zero with a message naming the path.
- All checks run before the CSV is opened. No schema flag at all is an error `schema required (--schema or --schema-file)` until S-007 replaces it.
Touches: `cli`, `core` (input checker).
Interfaces: `check_inputs(description, schema_text, schema_file, rows_text) -> Inputs | list[str]`, errors as plain strings (D-001); reused by S-008.
Done check: Unit: one test per R-001, R-002, R-003 criterion and the unwritable-path case; each asserts a non-zero exit, a message containing the named item, and no output file.
Not in this slice: suggestion mode (S-007); web form errors (S-008).

## S-003 Judge, sampling, summary line

Builds:
- R-008: schema-valid rows are judged in requests of up to 50.
- R-012: the judge prompt states checks (a) ranges, (b) internal consistency, (c) domain vocabulary; for (a) it uses the description's ranges or, where none are stated, the model's own domain knowledge.
- R-009: schema-valid rows 1 to 100 are always judged. If a batch straddles row 100, judge the part up to row 100 first, set the rate, then sample the rest. Rate from r rejections in rows 1 to 100: r <= 10 → 10%; 11-20 → 20%; 21-30 → 40%; 31-40 → 60%; 41-49 → 80%; r >= 50 → 100%. After row 100, judge schema-valid row i (counted from 1 after the first 100) when floor(i*rate) > floor((i-1)*rate) (D-005).
- R-011: a row with a non-empty failed-checks list is not written (dropped until S-005). Unsampled rows are written unjudged.
- R-010: the run's final stdout line is `Judging: <judged> judged, <rejected> rejected, sample rate <rate>%`; 100% when N <= 100.
- L-020: the generation and judge prompts state today's date.
Touches: `core`, `model` (`GeminiService.judge`, the `generate` prompt), `tests/`.
Interfaces:
- `ModelService.judge(description, fields, rows) -> list[list[str]]`: failed checks per row, in input order, each a subset of `["a","b","c"]` (D-004)
- `RunResult` gains `judged`, `rejected`, `sample_rate`, `fail_a`, `fail_b`, `fail_c` (DC-03)
Done check:
- Unit (FakeModel): N=50 → judged equals schema-valid count, rate 100%. N=1000 with 5 rejections in rows 1-100 → rate 10%, fixed for the run, rows 1-100 all judged. 35 rejections → 60%; 50 → 100%. A rejected row is absent from the CSV.
- Live: `tests.test_live` judges the fixed row `age:"-5"` under "adult residents of Ohio" and gets `"a"` in its failed checks; `age:"42"` does not fail (a).
Not in this slice: repair (S-005); DC-03 report (S-006).

## S-004 Partial output on quota stop

Builds:
- R-006: `GeminiService` maps the exception recorded in SP-001 to `QuotaRefused`; SDK retry settings stay at the default SP-001 recorded.
- `run` catches `QuotaRefused`, stops, keeps every row accepted so far, closes the stream, and returns `stopped_by_quota=True`.
- The CLI prints `stopped: model service refused the request (rate limit or quota)`, then the R-010 summary line, and exits 1.
- L-019: any other model-service failure (rejected key, server or network error, blocked or truncated response) exits non-zero with a one-line error naming the cause.
- L-029: on a quota refusal during judging, the schema-valid rows still awaiting a verdict are written.
- L-028: the generation and judge prompts state that an age counts only the birthdays reached by today's date.
Touches: `core`, `model`, `cli`.
Interfaces: `QuotaRefused` exception and `RunResult.stopped_by_quota` (D-004, D-006).
Done check: Unit: FakeModel raises `QuotaRefused` on its 3rd call → CSV holds every row accepted before the refusal; exit code 1; refusal message and summary line printed.
Not in this slice: report file (S-006); waiting or retrying (not specified).

## S-005 Repair

Builds:
- R-013: each judge-rejected row gets exactly one `repair` call with its failed checks.
- R-014: the repaired row gets the S-001 schema check only. Pass → written, not counted again in `judged`. Fail → dropped and counted as a schema failure. `rejected` still counts the original rejection.
Touches: `core`, `model` (`GeminiService.repair`).
Interfaces: `ModelService.repair(description, fields, row, failed_checks) -> dict` (D-004).
Done check:
- Unit: FakeModel whose repairs always fail the schema check → repair calls equal rejections and no repaired rows are in the CSV. FakeModel repairing `age "-5"` to `"40"` → no CSV row has age -5, the repaired row is present, `judged` unchanged.
- Live: `tests.test_live` repairs the age -5 row and the result passes the schema check.
Not in this slice: re-judging repaired rows (non_goals); repairing schema-invalid rows (non_goals).

## S-006 Run report (DC-03)

Builds:
- R-015: `format_report(result)` returns these lines in order: `Rows requested: N`, `Rows delivered: n`, `Schema validation failures: n`, `Check (a) ranges failures: n`, `Check (b) consistency failures: n`, `Check (c) vocabulary failures: n`, `Rows judged: n`, `Rows rejected: n`, `Sample rate: n%`. A row failing several checks counts under each.
- R-016: the CLI prints the report on every run, including a quota stop, and writes it to `<csv stem>.report.txt` beside the CSV, overwriting each run. The R-010 summary line is still printed.
Touches: `core`, `cli`.
Interfaces: `format_report(RunResult) -> str` (DC-03, D-006); reused by S-008.
Done check: Unit: FakeModel run with N=1000 delivering 940 shows `Rows requested: 1000` and `Rows delivered: 940`; `out/residents.report.txt` equals the stdout report; a second run overwrites it; a quota stop still writes it.
Not in this slice: HTML report (S-008).

## S-007 Schema suggestion

Builds:
- R-017: with neither schema flag, the CLI still runs the description and row-count checks (a missing row count fails per R-003), then calls `suggest_schema`, validates the result with `parse_schema`, prints one inline line `name:type, ...`, exits 0, and writes no CSV. A suggestion that fails parsing exits non-zero with a message.
- R-018: the printed line, unchanged or edited, works as `--schema`.
Touches: `cli`, `model` (`GeminiService.suggest_schema`).
Interfaces: `ModelService.suggest_schema(description) -> str` in D-007 inline form (DC-01).
Done check:
- Unit: FakeModel suggests `"name:string, age:integer"` → stdout is that line, no file written. Pasted back → header `name,age`. With `age` removed → header `name`. Missing row count → non-zero exit.
- Live: the "census of Minas Tirith residents" suggestion parses with unique names.
Not in this slice: suggestion in the web UI (non_goals).

## S-008 Local web UI

Builds:
- R-022: `ThreadingHTTPServer` bound to `127.0.0.1:8765`.
- R-019: `GET /` serves a form with description, schema text, and row count. `POST /run` calls `check_inputs`; on errors the page shows them (including `allowed range: 10 to 100000`) and nothing is generated; otherwise it calls `run()` into an in-memory stream.
- R-021: the page shows `format_report` output in `<pre>`; a quota stop also shows the refusal message.
- R-020: `GET /download` serves the last CSV with `Content-Disposition: attachment; filename=data.csv`.
Touches: `web` (new), reusing `core`.
Interfaces: `uv run python -m data_maker.web` (D-009); `check_inputs` (D-001, S-002); `run` (D-001); `format_report` (DC-03).
Done check:
- Unit (server on an ephemeral port with FakeModel): POST with row count 500 → 200 with the report; row count 9 → range message and zero model calls; `/download` → CSV with the DC-02 header; quota stop → partial download and a page naming the refusal; the server's bound address is 127.0.0.1.
- Manual: open `http://127.0.0.1:8765`, run 20 rows live; the download opens as a CSV.
Not in this slice: schema suggestion (non_goals); background jobs or progress (no requirement).

## S-009 Regenerate once after a failed judging request

Builds:
- R-024: when a judge request raises `ModelFailure`, `run` discards the rows awaiting its verdict, requests that many new rows from `generate` once, and puts them through the schema check and the same sampling positions. No further top-up if some of the new rows fail the schema check.
- R-023: a `ModelFailure` from that further generation or judge request stops the run as today. A `QuotaRefused` during it follows R-006: a refused generation request writes the old rows without a verdict; a refused judge request writes the new ones.
Touches: `core`, `tests/` (`FakeModel` gains a scripted model failure).
Interfaces: none new.
Done check: Unit: one failed judge call → the run completes, the discarded rows are absent, and one further `generate` call asks for that many rows. A second failure on the further attempt → exit code 1, one-line error, report and summary line, earlier rows kept. Two separate failures each get one further attempt. A quota refusal on the further attempt behaves as R-006.
Not in this slice: further attempts for generate or repair requests; waiting between attempts (not specified).

## S-010 One web server at a time

Builds:
- R-025: the server does not reuse its address, and a start on a port already in use prints `error: cannot start the web UI on 127.0.0.1:8765: <cause>` and exits non-zero.
Touches: `web`, `tests/`.
Interfaces: none new.
Done check:
- Unit: a second server on the first server's port fails to start, and the first still serves the form.
- Manual: run `uv run python -m data_maker.web` twice; the second exits non-zero naming the address.
Not in this slice: a port option (no requirement).

## S-011 Tests for new Must cases

Builds: R-002 tests only, for criteria SPEC 0.4 added that have no test.
Touches: `tests/test_cli.py`.
Interfaces: none.
Done check: Unit: `age:Integer` is rejected naming the field; `age:integer, Age:integer` gives the header `age,Age`.
Not in this slice: code changes.

## S-012 Comic book theme

Builds:
- R-027: the tab title and heading read `Canonical Data Maker`; the background is yellow and text and elements are red and black, with white in input boxes; fonts are Bangers and Comic Neue from Google Fonts, falling back to Impact and Comic Sans MS.
- R-028, groundwork: `GET /images/stanLee.png` and `GET /images/comicBookGuy.png` serve the two images, and no other name is served.
Touches: `web`, `data_maker/theme.css` (new), `images/` (new), `tests/test_web.py`.
Interfaces: `GET /images/<name>` (D-011).
Done check:
- Unit: the page's title and heading read `Canonical Data Maker`; each image is served as `image/png`, and another name under `/images/` returns 404.
- Manual: the page in a browser has a yellow background, red and black elements, and comic fonts.
Not in this slice: characters on the page (S-013); reports and remarks (S-014).

## S-013 Characters during a run

Builds:
- R-028: `POST /run` writes the form at once, then a panel each time the run moves to generating (Stan Lee), judging, or repairing (Comic Book Guy), each drawn over the one before. The panels are hidden once the results are written.
- R-028: a write that fails because the browser has gone is ignored, so the run finishes and its CSV is kept.
Touches: `web`, `theme.css`, `tests/`.
Interfaces: a `ModelService` wrapper in `web` that reports the step before passing each request on (D-004, D-011).
Done check:
- Unit: each step's panel is written before its request is made; a run with no rejections writes no repair panel; a run whose page writes all fail still returns its CSV.
- Manual: a live run in the browser shows the panels changing.
Not in this slice: reports and remarks (S-014).

## S-014 Characters and reports on the page

Builds:
- R-028: the panels of S-013 move onto the page below the form, each written the first time its step is reached and left there until the run ends; the page scrolls to them as the run starts, and the form posts to `/run#report`.
- R-031: Stan Lee's generation report with a remark stating rows requested and delivered.
- R-029: the DC-03 text appears under a data quality report heading with Comic Book Guy and a remark filled with the run's numbers and, for a rejected row with a failed check, that check and one of the row's values.
- R-030: a retcon report with Comic Book Guy, a sarcastic remark, the retconned and dropped counts, and the first 20 rejected rows with failed checks, outcome, and changed values; all row values are escaped.
- All remarks are lines written in the code. The rules for rejecting a row and keeping a repair move into `core` functions, with no change to what the pipeline writes.
Touches: `web`, `comic` (new), `core`, `theme.css`, `tests/`.
Interfaces: `is_rejection(verdict) -> bool` and `repair_problem(row, repaired, fields) -> str | None` in `core`, the second naming why a repair is not kept (D-011).
Done check:
- Unit (FakeModel): one test per criterion of R-029, R-030, and R-031, and of the amended R-028 that a test can observe.
- Manual: a live run in the browser shows the panels staying on the page, then the three reports.
Not in this slice: showing rows in the command-line report (DC-03 is unchanged).

## S-015 Unreadable responses and errors in character

Builds:
- R-023: a reply that is not JSON, not an array of objects, or lacks what its request asked for (a verdict's row number and known checks, a suggested field's name and type) raises `ModelFailure`, so R-024 and R-017 apply to it as to any other failure.
- R-032: a stopped web run opens its results with a panel in which Stan Lee (generation) or Comic Book Guy (judging or repair) delivers a line written in the code, with the existing plain cause beneath.
Touches: `model`, `comic`, `web`, `tests/`.
Interfaces: `GeminiService.request_text(prompt, item_schema) -> str`, the one method that calls the model, so tests can script its reply (D-003, D-004).
Done check:
- Unit: each kind of unreadable reply raises `ModelFailure` from `generate`, `judge`, `repair`, or `suggest_schema`, and a readable one is returned as before; one test per R-032 criterion.
- Manual: a stopped run in the browser shows the character's message, the cause, and the reports.
Not in this slice: character voices on the command line (R-032 is the web UI); retries beyond R-024.

## S-016 Token usage report

Builds:
- R-033: a fourth report after the retcon report, with Mr. Burns, a remark written in the code that states the run's total tokens, and a table of requests and input, output, thinking, and total tokens for generating, judging, repairing, and the run.
- R-033: the counts come from each reply's usage data, including a reply that is then found unusable; a count the reply omits shows as 0.
- `GET /images/Mr_Burns.png` serves the third character image.
Touches: `model`, `comic`, `web`, `theme.css`, `tests/`.
Interfaces: `ModelService.metered(on_usage) -> ModelService` and `Usage(input_tokens, output_tokens, thinking_tokens, total_tokens)` (D-012).
Done check:
- Unit: one test per R-033 criterion (`FakeModel` gains scripted counts); a constructed client-library reply, whole or unusable, reports its counts; two metered services report separately.
- Live: with the key set, `uv run python -m unittest tests.test_live -v` passes with nothing skipped, including a request that reports a total above 0.
- Manual: a live run in the browser shows Mr. Burns' report.
Not in this slice: a cost estimate (not requested); token counts on the command line or in the report file (DC-03 is unchanged); keeping counts after the page is closed.

## S-017 Local primary_key and datetime types

Builds:
- DC-01, DC-02: add `datetime` (`YYYY-MM-DDTHH:MM:SS`) to `TYPE_CHECKS` and `primary_key` to `SCHEMA_TYPES` via shared `validate_fields()`.
- R-002: reject multiple `primary_key` fields or a schema containing only `primary_key` fields, naming the offending field.
- R-034: omit `primary_key` fields from model requests, schema validation, repairs, and comic rejected-row displays; number `primary_key` values locally in `append_rows()` starting at `totals["delivered"] + 1`.
Touches: `core`, `model`, `comic`, `tests/`.
Interfaces: `SCHEMA_TYPES`, `validate_fields()`, `model_fields()`, `csv_values(..., primary_key=None)` in `core` (D-013).
Done check: Unit tests cover `datetime` validation, `primary_key` schema rules, contiguous numbering across batches (>50 rows), drops/repairs, non-first column position, quota stops, R-024 regenerations, and comic report display.
Not in this slice: multi-table foreign keys (F-12); custom starting offset or prefix.

## S-018 Web UI dynamic column builder

Builds:
- R-035: replace the schema `<textarea>` with repeatable column rows (`col_name` text input, `col_type` dropdown over `SCHEMA_TYPES`, `Remove` button), a `<template>`, `+ Add Column` button, and inline JS.
- R-019: parse form submissions with `parse_qs(..., keep_blank_values=True)` and `zip_longest`, validate via `check_inputs(..., columns=columns)`, and preserve escaped form values across submissions.
- R-027: style the column builder in `theme.css` using the existing yellow, red, black, and white-in-inputs comic book palette.
Touches: `web`, `theme.css`, `tests/`.
Interfaces: `render_form()`, `form_columns()`, `first_value()` in `web`; `check_inputs(..., columns=None)` in `core` (D-014).
Done check: Unit tests cover rendered inputs/options/buttons, blank column rejection (L-072), multi-column web runs with `primary_key` and `datetime` over 50 rows, and preserved/escaped values on invalid input.
Not in this slice: schema suggestion in the web UI (non_goals).

## Gate report (2026-11-29)

1. pass: R-001 to R-022 each appear in at least one slice.
2. pass: every slice traces to R-IDs; SP-001 also traces D-002, D-003, D-005.
3. pass: D-001 to D-010 have Basis ACTUAL and traces.
4. pass: the test-fixture question is resolved by D-004 (user answer 2b) and the repo boundary is answered; the SPEC still lists the fixture question as open, for the requirements stage to close.
5. pass: all 23 SPEC constraints are copied verbatim into CLAUDE.md.
6. pass: no slice is size L.
7. na: greenfield.
8. pass: docs/ENGINEERING_LOG.md opened with the header and L-001 to L-010 for D-001 to D-010; the SP-001 result is logged at build.
9. fixed: SP-001 Interfaces line now names the decisions it feeds.
Appetite: 5.5 sessions x 2 hours = 11 hours against 11 hours max (SPEC 0.3); passes with no margin.
Summary: Ten decisions fix a shared core pipeline behind an argparse CLI and a loopback-only stdlib web UI, with google-genai as the only runtime dependency, JSON string-valued rows parsed locally, a ModelService seam with a scripted FakeModel, batches of 50, a sample rate fixed after 100 schema-valid rows with deterministic selection, and incremental CSV writes with a report beside them. Nine slices: SP-001, then must slices S-001 to S-004, then should slices S-005 to S-008. SPEC moved to the project root and bumped to 0.3 to record google-genai; the 0.2 change-log text was corrected on user instruction. Nothing deferred. Open: PII collision guard (blocks nothing).

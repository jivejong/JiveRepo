# Engineering log: synthetic-data-generator

Opened: 2026-11-29
SPEC version: 0.3
Lock: tier T1; situation greenfield; style minimalist_surgeon
Standard: engineering-log-standard log_standard@2

## L-001 One core pipeline, two thin front ends

Date: 2026-11-29
Stage: design
Type: DECISION
What: The CLI and the web UI both call one core run() and one input checker (D-001).
Why: R-019 needs identical validation and R-021 needs the same values as the report file.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-001; SPEC R-019, R-021.
Traces: D-001, R-001, R-002, R-003, R-019, R-020, R-021
Status: active

## L-002 Model client is google-genai with key from GEMINI_API_KEY

Date: 2026-11-29
Stage: design
Type: DECISION
What: Call gemini-3.1-flash-lite through the google-genai SDK, key read from GEMINI_API_KEY (D-002); recorded in SPEC 0.3 as a chosen constraint.
Why: It is the only dependency the constraints allow, and the key never touches a file.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-002; SPEC 0.3 constraints (model, deps, API key, google-genai).
Traces: D-002, R-004
Status: active

## L-003 JSON mode with all values as strings

Date: 2026-11-29
Stage: design
Type: DECISION
What: Requests use JSON output with a response schema of string-valued objects; all type parsing is local (D-003).
Why: Local parsing makes R-005 uniform across all five DC-01 types.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-003; SPEC R-005 criterion examples.
Traces: D-003, R-004, R-005
Status: active

## L-004 ModelService seam with a scripted stand-in

Date: 2026-11-29
Stage: design
Type: DECISION
What: The core takes a ModelService; tests pass a scripted FakeModel that counts calls, plus live smoke tests skipped without a key (D-004).
Why: It resolves the SPEC open question on test fixtures and makes the R-013 repair count testable.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-004; user answer 2b, 2026-11-29.
Traces: D-004, R-009, R-011, R-012, R-013
Status: active

## L-005 Batched pipeline with deterministic sampling

Date: 2026-11-29
Stage: design
Type: DECISION
What: Batches of 50 for generation and judging; first 100 schema-valid rows all judged, then a fixed rate applied with a floor accumulator (D-005).
Why: It gives an exact, repeatable rate for the R-009 and R-010 checks without seeding (F-15, later).
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-005; SPEC R-009 rate table.
Traces: D-005, R-008, R-009, R-010, R-011, R-013, R-014
Status: active

## L-006 Write the CSV as rows are accepted, report beside it

Date: 2026-11-29
Stage: design
Type: DECISION
What: Truncate the CSV and write the header before any model call, append accepted rows, and write the report to <csv stem>.report.txt (D-006).
Why: R-007 catches a bad path before model calls, and R-006 partial output falls out naturally.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-006; SPEC DC-02, DC-03.
Traces: D-006, R-006, R-007, R-010, R-015, R-016
Status: active

## L-007 Schema text format

Date: 2026-11-29
Stage: design
Type: DECISION
What: Inline schema is name:type pairs separated by commas; a file holds the same text, separated by commas or newlines (D-007).
Why: One form serves R-002, R-017, and R-018, so a printed suggestion pastes back unchanged.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-007; SPEC DC-01.
Traces: D-007, R-002, R-017, R-018
Status: active

## L-008 CLI flags via argparse

Date: 2026-11-29
Stage: design
Type: DECISION
What: Flags --description, --schema or --schema-file (mutually exclusive), --rows, and --out, with non-zero exit on every failure (D-008).
Why: Stdlib only, and argparse enforces the R-002 both-schemas rejection.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-008; SPEC R-001 to R-003, R-007, R-017.
Traces: D-008, R-001, R-002, R-003, R-007, R-017
Status: active

## L-009 Web UI on stdlib http.server, loopback only

Date: 2026-11-29
Stage: design
Type: DECISION
What: ThreadingHTTPServer bound to 127.0.0.1:8765 with a form, a synchronous run route, and a download route (D-009).
Why: Meets R-019 to R-022 with no added dependency; binding to loopback refuses other machines.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-009; SPEC R-022 and the deps constraint.
Traces: D-009, R-019, R-020, R-021, R-022
Status: active

## L-010 uv project with stdlib unittest

Date: 2026-11-29
Stage: design
Type: DECISION
What: pyproject.toml managed by uv, Python >=3.10, tests run with uv run python -m unittest (D-010).
Why: Fewest dependencies and one repeatable command for every done check.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-010; Python 3.10.6 and uv 0.12.13 present on the workstation, 2026-11-29.
Traces: D-010, R-013
Status: active

## L-011 SP-001 done check supplies the SDK and key on the command

Date: 2026-11-29
Stage: build
Type: PLAN_CHANGE
What: The SP-001 done check is now `uv run --env-file .env --with google-genai python spikes/sp001_gemini.py`; later live checks also load the key from .env.
Why: The old command could not run, because no pyproject.toml exists until S-001 and uv's Python lacks google-genai.
Basis: ACTUAL
Evidence: Importing google.genai under `uv run python` raised ModuleNotFoundError; user instruction "approve", 2026-11-29.
Traces: SP-001, D-002, D-010
Status: active

## L-012 SP-001 google-genai drives gemini-3.1-flash-lite as designed

Date: 2026-11-29
Stage: build
Type: SPIKE
What: JSON mode returned 50 string-valued rows. A 429 raises google.genai.errors.ClientError (code 429, status RESOURCE_EXHAUSTED), and the client does not retry by default.
Why: R-006 and D-002, D-003, and D-005 depend on these behaviors; all three decisions stand.
Basis: ACTUAL
Evidence: `uv run --env-file .env --with google-genai python spikes/sp001_gemini.py` printed row count 50 with 50 conforming rows (google-genai 3.6.1); a local 429 stub received 1 request, matching errors.py raise_error and _api_client.py retry_args.
Traces: SP-001, R-006, D-002, D-003, D-005
Status: active

## L-013 Ignore Python bytecode caches

Date: 2026-11-29
Stage: build
Type: PROPOSAL
What: Add `__pycache__/` to .gitignore in S-001, beside the `out/` and `.venv/` lines PLAN already lists.
Why: Test runs create bytecode caches that git would show as new files in a public repo.
Basis: SPECULATIVE
Evidence: `git check-ignore` on a tests/__pycache__ path exited 1 on 2026-11-29, so no rule ignores it.
Traces: SP-001, S-001
Status: accepted

## L-014 S-001 also ignores bytecode caches

Date: 2026-11-29
Stage: build
Type: PLAN_CHANGE
What: The S-001 Builds line now adds `__pycache__/` to .gitignore, accepting L-013.
Why: Test runs create bytecode caches that must stay out of the public repo.
Basis: ACTUAL
Evidence: User instruction "next, accept L-013", 2026-11-29.
Traces: S-001, L-013
Status: active

## L-015 Python floor raised to 3.11

Date: 2026-11-29
Stage: build
Type: DEVIATION
What: The project requires Python >=3.11 instead of >=3.10; D-010 and the S-001 Builds line are updated to match.
Why: google-genai 3.6.1, the version SP-001 verified, requires Python >=3.11, and 3.10 would resolve the unverified 2.33.0.
Basis: ACTUAL
Evidence: `uv run python -m unittest` failed to resolve with requires-python >=3.10, and `uv pip compile --python-version 3.10` chose google-genai 2.33.0; user answer "Require 3.11", 2026-11-29.
Traces: S-001, D-010, D-002, L-012
Status: active

## L-016 google-genai added as the runtime dependency

Date: 2026-11-29
Stage: build
Type: DECISION
What: pyproject.toml declares google-genai>=3.6.1 as the only direct dependency, and uv.lock pins 3.6.1.
Why: It is the approved model client, and the floor is the version SP-001 verified.
Basis: ACTUAL
Evidence: SPEC 0.3 constraint "Model client library is google-genai"; pyproject.toml dependencies; D-002.
Traces: S-001, D-002, R-004
Status: active

## L-017 Missing output folders are created

Date: 2026-11-29
Stage: build
Type: DECISION
What: When --out points into a folder that does not exist, the CLI creates it before writing the CSV.
Why: R-007 does not say whether such a path is writable, and out/ is absent on a fresh clone.
Basis: ACTUAL
Evidence: User answer "Create it", 2026-11-29; test_r007_file_holds_only_the_latest_run writes into a missing folder.
Traces: S-001, R-007
Status: active

## L-018 S-001 walking skeleton writes model rows to CSV

Date: 2026-11-29
Stage: build
Type: SLICE
What: The CLI turns a description, inline schema, and row count into a CSV holding only schema-valid rows from the model.
Why: First end-to-end path for R-004, R-005, and R-007 criteria 1 and 2.
Basis: ACTUAL
Evidence: `uv run python -m unittest` ran 3 tests, OK; `uv run --env-file .env python -m data_maker --description "adult residents of Ohio" --schema "name:string, age:integer, city:string, registered:boolean, birth_date:date" --rows 20 --out out/residents.csv` exited 0 with that header and 20 data rows.
Traces: S-001, R-004, R-005, R-007
Status: active

## L-019 Clear error for model service failures

Date: 2026-11-29
Stage: build
Type: PROPOSAL
What: In S-004, report non-quota model failures (rejected key, server or network error, blocked or truncated response) as a one-line error naming the cause, with a non-zero exit.
Why: No requirement criterion or slice covers them, so they end in a Python traceback.
Basis: SPECULATIVE
Evidence: data_maker/cli.py has no handler around run(), and data_maker/model.py parses response.text unguarded.
Traces: S-001, S-004, R-004
Status: accepted

## L-020 Give the prompts today's date

Date: 2026-11-29
Stage: build
Type: PROPOSAL
What: In S-003, include today's date in the generation and judge prompts.
Why: The model appears to compute ages against an earlier year, which breaks consistency between age and birth date.
Basis: SPECULATIVE
Evidence: The S-001 live run on 2026-11-29 returned age 45 with birth_date 1979-03-12, a person aged 47 on that date.
Traces: S-001, S-003, R-008, R-009
Status: accepted

## L-021 S-004 reports every model service failure

Date: 2026-11-30
Stage: build
Type: PLAN_CHANGE
What: The S-004 Builds list now includes a one-line error and non-zero exit for non-quota model failures, accepting L-019.
Why: These failures would otherwise end in a Python traceback.
Basis: ACTUAL
Evidence: User instruction "next accept 1-019 and L-020", where "1-019" is read as L-019, 2026-11-30.
Traces: S-004, L-019, R-004
Status: active

## L-022 S-003 puts today's date in the prompts

Date: 2026-11-30
Stage: build
Type: PLAN_CHANGE
What: The S-003 Builds list now includes today's date in the generation and judge prompts, accepting L-020.
Why: Without it the model appears to compute ages against an earlier year.
Basis: ACTUAL
Evidence: User instruction "next accept 1-019 and L-020", 2026-11-30.
Traces: S-003, L-020, R-008, R-009
Status: active

## L-023 Input edge cases the SPEC does not name

Date: 2026-11-30
Stage: build
Type: DECISION
What: A whitespace-only description, a schema with no fields or an unnamed field, and a type not in lowercase DC-01 form are rejected. Field names are compared exactly, so `age` and `Age` are distinct.
Why: R-001, R-002, and DC-01 do not name these cases, so the build takes their plain reading pending user review.
Basis: ACTUAL
Evidence: test_r001_empty_or_missing_description_is_rejected, test_r002_bad_schema_is_rejected_naming_the_problem, and parse_schema in data_maker/core.py.
Traces: S-002, R-001, R-002
Status: active

## L-024 S-002 rejects bad inputs before any model call

Date: 2026-11-30
Stage: build
Type: SLICE
What: The CLI accepts --schema-file and rejects a bad description, schema, row count, or output path with a non-zero exit and no CSV.
Why: Completes R-001, R-002, R-003, and R-007 criterion 3.
Basis: ACTUAL
Evidence: `uv run python -m unittest` ran 12 tests, OK, on 2026-11-30.
Traces: S-002, R-001, R-002, R-003, R-007
Status: active

## L-025 Judge verdicts carry row numbers and can be None

Date: 2026-11-30
Stage: build
Type: DEVIATION
What: The judge response is an array of {row, failed_checks} objects, not string values keyed by field name (D-003), and judge() returns list[list[str] | None] instead of list[list[str]] (S-003 Interfaces).
Why: Matching by row number stops a skipped row from shifting later verdicts, and None marks a row with no verdict, which the DESIGN assumption drops.
Basis: ACTUAL
Evidence: GeminiService.judge in data_maker/model.py; DESIGN Assumptions, "A row the judge returns no verdict for".
Traces: S-003, D-003, D-004, R-008, R-011
Status: active

## L-026 S-003 also changes the CLI

Date: 2026-11-30
Stage: build
Type: DEVIATION
What: S-003 prints the summary line from data_maker/cli.py, which its Touches line does not list.
Why: Printing in core would put terminal output into the pipeline the web UI also calls, and S-004 already assigns this line to the CLI.
Basis: ACTUAL
Evidence: data_maker/cli.py main(); PLAN S-004 Builds, "The CLI prints"; DESIGN D-001.
Traces: S-003, S-004, D-001, R-010
Status: active

## L-027 S-003 judges rows, samples above 100, and prints the summary line

Date: 2026-11-30
Stage: build
Type: SLICE
What: Schema-valid rows are judged (all of the first 100, then at the R-009 rate), rejected rows are left out of the CSV, and each run ends with the judging summary line. This completes R-008, R-009, R-011, R-012, and R-010 criteria 1 and 2.
Why: Adds the realism checks to the walking skeleton.
Basis: ACTUAL
Evidence: `uv run python -m unittest` ran 17 tests, OK with the live test skipped, and `uv run --env-file .env python -m unittest tests.test_live -v` ran 1 test, OK, on 2026-11-30.
Traces: S-003, R-008, R-009, R-010, R-011, R-012, L-020
Status: active

## L-028 Ages are one year high before the birthday

Date: 2026-11-30
Stage: build
Type: PROPOSAL
What: Tell the generation and judge prompts that an age counts only birthdays already reached by today's date.
Why: The model appears to subtract years only, and the judge passes the result under check (b).
Basis: SPECULATIVE
Evidence: A live 150-row Ohio run on 2026-11-30 had 10 rows, all with December birth dates, whose age was one year high; the judge saw 8 of them and rejected none.
Traces: S-003, L-020, R-008
Status: accepted

## L-029 Settle which rows survive a refusal during judging

Date: 2026-11-30
Stage: build
Type: PROPOSAL
What: Before S-004, decide whether schema-valid rows still awaiting a verdict are written or dropped when the judge request is refused.
Why: R-006 keeps rows that "passed validation", PLAN S-004 keeps rows "accepted so far", and R-008 requires judging every row at 100 or fewer.
Basis: SPECULATIVE
Evidence: SPEC R-006 and R-008; PLAN S-004 Builds; run() in data_maker/core.py writes a part only after its verdicts return.
Traces: S-004, R-006, R-008
Status: accepted

## L-030 S-004 writes rows awaiting a verdict on a quota stop

Date: 2026-11-30
Stage: build
Type: PLAN_CHANGE
What: The S-004 Builds list now says a quota refusal during judging writes the schema-valid rows still awaiting a verdict, accepting L-029 with its recommended option.
Why: R-006 keeps the rows that passed validation, and a refused judge request cannot judge them.
Basis: ACTUAL
Evidence: User instruction "L29 accept recommended", 2026-11-30.
Traces: S-004, L-029, R-006, R-008
Status: active

## L-031 S-004 tells the prompts how to count age

Date: 2026-11-30
Stage: build
Type: PLAN_CHANGE
What: The S-004 Builds list now says both prompts state that an age counts only the birthdays reached by today's date, accepting L-028.
Why: A live run showed ages one year high that the judge passed.
Basis: ACTUAL
Evidence: User instruction "Accept l28", 2026-11-30.
Traces: S-004, L-028, R-008
Status: active

## L-032 The caller closes the output stream

Date: 2026-11-30
Stage: build
Type: DEVIATION
What: run() does not close the stream as the S-004 Builds line says; the CLI's with block closes it after run() returns.
Why: S-008 runs into an in-memory stream and reads it afterwards, which closing inside run() would prevent.
Basis: ACTUAL
Evidence: data_maker/cli.py main(); PLAN S-008 Builds, "calls run() into an in-memory stream".
Traces: S-004, S-008, D-001, D-006
Status: active

## L-033 Other model failures return through RunResult

Date: 2026-11-30
Stage: build
Type: DEVIATION
What: RunResult also gains model_failure, so a non-quota failure returns the counts and the CLI prints the summary line after the error. Rows still awaiting a verdict are not written, since D-006 appends only accepted rows.
Why: R-010 requires the summary line at the end of every run, and the S-004 Interfaces line names only stopped_by_quota.
Basis: ACTUAL
Evidence: SPEC R-010 statement; run() in data_maker/core.py; a stub 503 on the judge request on 2026-11-30 exited 1 with the error, the summary line, and no data rows.
Traces: S-004, L-019, R-010, D-006
Status: active

## L-034 S-004 keeps validated rows on a quota stop

Date: 2026-11-30
Stage: build
Type: SLICE
What: A rate-limit or quota refusal now writes every schema-valid row, prints the cause and the summary line, and exits 1; other model failures exit 1 with a one-line error. This completes R-006 and R-010 criterion 3.
Why: A cut-short run must still deliver its rows.
Basis: ACTUAL
Evidence: `uv run python -m unittest` ran 18 tests, OK with the live test skipped, and `uv run --env-file .env python -m unittest tests.test_live -v` ran 1 test, OK, on 2026-11-30. The CLI against a local stub on 429, 400, 503, blocked, truncated, and unreachable responses exited 1 each time with the expected message.
Traces: S-004, R-006, R-010, L-019, L-028, L-029
Status: active

## L-035 Age arithmetic is still wrong in both prompts

Date: 2026-11-30
Stage: build
Type: PROPOSAL
What: Replace the L-028 sentence with a stronger instruction, such as a worked example of an age before the birthday, and measure it live before keeping it.
Why: The generator still writes December-born ages one year high, and the judge still passes wrong rows in full runs and rejects correct ones in a probe.
Basis: SPECULATIVE
Evidence: Two live 150-row runs on 2026-11-30 delivered 15 December-born rows, all one year high, including at least 7 the judge saw and passed; in 20 judgments of each probe group the judge rejected 20 wrong, 15 correct December, and 0 correct March rows, against 0, 20, and 10 without the sentence.
Traces: S-004, L-028, L-031, R-008
Status: rejected

## L-036 Rows lost on a non-quota failure during judging

Date: 2026-11-30
Stage: build
Type: PROPOSAL
What: Decide whether a non-quota failure during judging should also write the schema-valid rows awaiting a verdict.
Why: Up to 50 generated rows are lost today, and R-006 covers only rate-limit and quota refusals.
Basis: SPECULATIVE
Evidence: SPEC R-006; the stub 503 run in L-033 delivered no data rows from 10 schema-valid rows.
Traces: S-004, R-006, L-033
Status: accepted

## L-037 An unchanged repair is not written

Date: 2026-11-30
Stage: build
Type: DEVIATION
What: A repair that passes the schema check but writes the same CSV line as the rejected row is dropped, although the S-005 Builds line says a passing repair is written.
Why: R-011 is a must and forbids writing a row in the rejected form; a repair that changes other values but keeps the rejected one cannot be detected without re-judging, a non-goal.
Basis: ACTUAL
Evidence: SPEC R-011 statement; append_repairs in data_maker/core.py; test_r011_r013_r014_a_repair_is_written_only_if_changed_and_schema_valid.
Traces: S-005, R-011, R-014
Status: active

## L-038 RunResult counts failed repairs as schema failures

Date: 2026-11-30
Stage: build
Type: DEVIATION
What: RunResult gains fail_schema, which the S-005 Interfaces line does not name and which counts only failed repairs. S-006 must add the generated rows that fail the schema check.
Why: S-005 counts a failed repair as a schema failure, and DC-03 reporting of generated rows belongs to S-006.
Basis: ACTUAL
Evidence: append_repairs and run() in data_maker/core.py; PLAN S-005 and S-006 Builds; DESIGN Assumptions, "A repaired row that fails the schema check".
Traces: S-005, S-006, R-014, R-015
Status: superseded by L-040

## L-039 S-005 repairs each rejected row once

Date: 2026-11-30
Stage: build
Type: SLICE
What: Each row the judge rejects gets one repair request, and a changed repair that passes the schema check is written; a row with no verdict is dropped without a request. On a quota stop during repair, rejected rows stay out and every other validated row is written.
Why: Rejected rows come back repaired where possible, without re-judging.
Basis: ACTUAL
Evidence: `uv run python -m unittest` ran 21 tests, OK with 2 live tests skipped, and `uv run --env-file .env python -m unittest tests.test_live` ran 2 tests, OK, on 2026-11-30. A live 100-row run with five injected age -5 rows rejected 7, wrote all 7 repaired, and had no age -5 in the CSV.
Traces: S-005, R-006, R-011, R-013, R-014
Status: active

## L-040 S-006 reports every run on the terminal and in a file

Date: 2026-11-30
Stage: build
Type: SLICE
What: Every run prints the DC-03 report and writes the same text beside the CSV, with the judging summary still last on stdout and an error naming the report path if it cannot be written. Schema failures now count generated rows as well as failed repairs.
Why: A user can see what a run delivered and what failed.
Basis: ACTUAL
Evidence: `uv run python -m unittest` ran 23 tests, OK with 2 live tests skipped, on 2026-11-30. A live 120-row run the same day wrote a report file identical to the terminal report.
Traces: S-006, R-010, R-015, R-016, L-038
Status: active

## L-041 S-007 also changes the input checker

Date: 2026-11-30
Stage: build
Type: DEVIATION
What: S-007 changes data_maker/core.py, which its Touches line does not list: the description and row-count checks became check_request, and the "schema required" error was removed. check_inputs now expects a schema text or file, so S-008 must pass the form's schema text even when it is empty.
Why: Suggestion mode needs those two checks without a schema, and the error became unreachable.
Basis: ACTUAL
Evidence: check_request and load_schema in data_maker/core.py; PLAN S-002 Builds, "until S-007 replaces it".
Traces: S-007, S-002, S-008, D-001, R-001, R-003, R-017
Status: active

## L-042 A suggestion prints only the schema line

Date: 2026-11-30
Stage: build
Type: DECISION
What: Suggestion mode prints one schema line with no report or judging summary, ignores --out, and ends a quota refusal or other model failure with a one-line error and a non-zero exit.
Why: No rows are generated or judged, so R-010 and R-015 are read as covering generation runs, and the line must paste back cleanly.
Basis: ACTUAL
Evidence: PLAN S-007 done check, "stdout is that line"; DESIGN D-008; print_suggested_schema in data_maker/cli.py.
Traces: S-007, D-008, R-010, R-015, R-017, R-018
Status: active

## L-043 S-007 suggests a schema that pastes back

Date: 2026-11-30
Stage: build
Type: SLICE
What: With a description, a row count, and no schema, the CLI prints a suggested inline schema and writes no CSV; the line works as --schema.
Why: A user with no schema can start from the model's suggestion.
Basis: ACTUAL
Evidence: `uv run python -m unittest` ran 27 tests, OK with 3 live tests skipped, and `uv run --env-file .env python -m unittest tests.test_live` ran 3 tests, OK, on 2026-11-30. A live Minas Tirith suggestion pasted back the same day delivered 20 rows under its field names.
Traces: S-007, R-017, R-018
Status: active

## L-044 S-008 also changes the command-line module

Date: 2026-11-30
Stage: build
Type: DEVIATION
What: S-008 changes data_maker/cli.py, which its Touches line does not list: the one-line error formatting became one_line, and the web module imports it with connect_model and QUOTA_REFUSAL.
Why: The web UI needs the same key check and messages, and the formatting would otherwise appear a third time.
Basis: ACTUAL
Evidence: one_line in data_maker/cli.py; imports in data_maker/web.py.
Traces: S-008, D-001, R-020
Status: active

## L-045 Web behavior that PLAN does not state

Date: 2026-11-30
Stage: build
Type: DECISION
What: A non-quota model failure shows a one-line error above the report and download, a download before any run returns 404, and the key is checked when the server starts. A web run writes no report file and adds no separate judging line.
Why: The error and key check follow the command line, and the report on the page already holds rows judged, rows rejected, and sample rate.
Basis: ACTUAL
Evidence: do_GET, render_result, and main in data_maker/web.py; L-019. A run against a local stub on 2026-11-30 showed the one-line error for a 503.
Traces: S-008, R-010, R-016, R-020, R-021
Status: active

## L-046 Check where a web request comes from

Date: 2026-11-30
Stage: build
Type: PROPOSAL
What: Propose rejecting requests whose Host or Origin header is not the server's own loopback address.
Why: Another web page open in a browser on this machine may be able to submit the form and spend model calls, which R-022 does not cover.
Basis: SPECULATIVE
Evidence: WebHandler in data_maker/web.py reads neither header; not tried from a browser.
Traces: S-008, R-022, D-009
Status: rejected

## L-047 A second web server starts without an error on Windows

Date: 2026-11-30
Stage: build
Type: PROPOSAL
What: Propose that starting the web UI on a port already in use ends with an error naming the address.
Why: A second server binds the same port without complaint, so it is unclear which one answers.
Basis: SPECULATIVE
Evidence: Two create_server calls on one port both succeeded on this Windows workstation on 2026-11-30.
Traces: S-008, D-009
Status: accepted

## L-048 S-008 serves the tool as a local web UI

Date: 2026-11-30
Stage: build
Type: SLICE
What: A web page at 127.0.0.1:8765 takes a description, schema text, and row count, shows input errors or the run report, and serves the last run's CSV as a download.
Why: A developer on this machine can run the tool from a browser under the same input checks as the command line.
Basis: ACTUAL
Evidence: `uv run python -m unittest` ran 32 tests, OK with 3 live tests skipped, and the 3 live tests passed on 2026-11-30. The user reported the manual browser check as "pass" on 2026-11-30, and connections to this machine's network addresses were refused the same day.
Traces: S-008, R-019, R-020, R-021, R-022, D-009
Status: active

## L-049 Accept ages one year high as a known limitation

Date: 2026-11-30
Stage: design
Type: DECISION
What: L-035 is rejected, so the age wording stays as built, and SPEC 0.4 records that an age may be one year high before the birthday.
Why: The user accepted the limitation instead of trying a stronger prompt.
Basis: ACTUAL
Evidence: User answer "Accept limitation (Recommended)" on L-035, 2026-11-30; SPEC 0.4 assumptions.
Traces: L-035, L-031, R-026
Status: active

## L-050 The origin of a web request is not checked

Date: 2026-11-30
Stage: design
Type: DECISION
What: L-046 is rejected and SPEC 0.4 lists the check under non_goals. Another page open in a browser on this machine may still be able to submit the form and spend model calls.
Why: The user judged that a UI running only locally does not need the check.
Basis: ACTUAL
Evidence: User instruction "L46 - Since it only runs local now, not an issue", 2026-11-30; SPEC 0.4 non_goals.
Traces: L-046, R-022
Status: active

## L-051 Regenerate once after a failed judging request

Date: 2026-11-30
Stage: design
Type: PLAN_CHANGE
What: L-036 is accepted as regeneration: SPEC 0.4 adds R-024 with a T1 deviation and a non-goal exception, D-005 is amended, and slice S-009 is added.
Why: Rows awaiting a verdict are lost today when a judging request fails.
Basis: ACTUAL
Evidence: User instruction "L36 - regenerate the rows" and answer "Once, same run (Recommended)", 2026-11-30.
Traces: L-036, R-023, R-024, D-005, S-009
Status: active

## L-052 Only one web server may run

Date: 2026-11-30
Stage: design
Type: PLAN_CHANGE
What: L-047 is accepted: SPEC 0.4 adds R-025, D-009 is amended, and slice S-010 is added.
Why: A second server binds the same port without complaint on Windows.
Basis: ACTUAL
Evidence: User instruction "L47 - Only one webserver should run", 2026-11-30.
Traces: L-047, R-025, D-009, S-010
Status: active

## L-053 SPEC 0.4 states behavior already built

Date: 2026-11-30
Stage: design
Type: PLAN_CHANGE
What: SPEC 0.4 amends requirements and adds R-023 and R-026 to match built behavior it did not state, including the L-023 input cases. Slice S-011 adds the missing tests for new Must cases, outside the unchanged 11-hour appetite.
Why: The trim review found the SPEC silent on this behavior or worded more broadly than the code.
Basis: ACTUAL
Evidence: User instruction "Spec gaps - Address the gaps", 2026-11-30; docs/trim/TRIM-REPORT.md sections 3 and 4.
Traces: R-001, R-002, R-006, R-007, R-010, R-011, R-013, R-014, R-015, R-016, R-017, R-019, R-020, R-021, R-023, R-026, L-023, S-011
Status: active

## L-054 A failed judging request replaces every unwritten row of its batch

Date: 2026-11-30
Stage: build
Type: DECISION
What: Regeneration replaces every row of the batch not yet written, whether or not it was sent to the judge, including rows after row 100 when the request up to row 100 fails.
Why: R-024 does not settle either case, and these are the rows the failure would otherwise lose.
Basis: ACTUAL
Evidence: User answers "All unwritten rows (Recommended)" and "Replace them too (Recommended)", 2026-11-30; judge_next_part in data_maker/core.py.
Traces: S-009, R-024, D-005, L-036
Status: active

## L-055 S-009 states which rows a quota refusal keeps

Date: 2026-11-30
Stage: build
Type: PLAN_CHANGE
What: The S-009 Builds line now says a quota refusal of the further generation request writes the old rows without a verdict, and a refusal of the further judge request writes the new ones.
Why: R-006 keeps every row validated before a refusal, and until new rows exist nothing has replaced the old ones.
Basis: ACTUAL
Evidence: User answer "Write them (Recommended)", 2026-11-30; SPEC R-006 and R-024 criterion 3.
Traces: S-009, R-006, R-024, L-054
Status: active

## L-056 S-009 regenerates once after a failed judging request

Date: 2026-11-30
Stage: build
Type: SLICE
What: A failed judging request now gets one further attempt on newly generated rows, and a failure in that attempt stops the run. This completes R-024 and adds tests for R-023 criterion 1.
Why: One failed judging request no longer ends the run.
Basis: ACTUAL
Evidence: `uv run python -m unittest` ran 35 tests, OK with 3 live tests skipped, on 2026-11-30. The R-024 tests failed against the previous data_maker/core.py.
Traces: S-009, R-006, R-023, R-024
Status: active

## L-057 Say when rows were regenerated

Date: 2026-11-30
Stage: build
Type: PROPOSAL
What: Propose telling the user, on the terminal and the web page, that a judging request failed and its rows were generated again.
Why: A recovered failure leaves no trace, so its cause is never seen.
Basis: SPECULATIVE
Evidence: judge_next_part in data_maker/core.py discards the first ModelFailure; SPEC R-024 and DC-03 name no such message.
Traces: S-009, R-024
Status: open

## L-058 An unreadable model response is not a model failure

Date: 2026-11-30
Stage: build
Type: PROPOSAL
What: Propose treating a response that is not the expected JSON as a model-service failure, so it follows R-023 and R-024.
Why: It would end the run in a Python traceback, with no further attempt for a judging request.
Basis: SPECULATIVE
Evidence: request_json_array in data_maker/model.py calls json.loads outside its try block, and judge reads verdict["row"] unguarded; no such response has been observed.
Traces: S-009, R-023, R-024
Status: accepted

## L-059 S-010 allows one web server at a time

Date: 2026-11-30
Stage: build
Type: SLICE
What: Starting the web UI while another holds 127.0.0.1:8765 now exits non-zero with a one-line error naming the address, and the first keeps serving. This completes R-025.
Why: A second server bound the same port without complaint on Windows.
Basis: ACTUAL
Evidence: `uv run python -m unittest` ran 36 tests, OK with 3 live tests skipped, on 2026-11-30. Running `uv run python -m data_maker.web` twice with a placeholder key the same day made the second exit 1 naming the address, and a restart right after use served the form.
Traces: S-010, R-025, D-009, L-047
Status: active

## L-060 S-011 tests the new R-002 cases

Date: 2026-11-30
Stage: build
Type: SLICE
What: A type not written in lowercase and field names differing only in letter case now have tests, with no code change.
Why: SPEC 0.4 added these Must criteria, and no test covered them.
Basis: ACTUAL
Evidence: `uv run python -m unittest` ran 37 tests, OK with 3 live tests skipped, on 2026-11-30. Both new checks failed against a scratch copy of data_maker/core.py changed to ignore letter case in types and names.
Traces: S-011, R-002, L-053
Status: active

## L-061 T-001 deletes the SP-001 spike script

Date: 2026-11-30
Stage: trim
Type: CHANGE
What: spikes/sp001_gemini.py is deleted; its result stays in DESIGN SP-001 and L-012.
Why: The spike is complete and nothing imported the script (B7), and the user answered "delete the spike script" to U-003.
Basis: ACTUAL
Evidence: Commit 1147d77 removed 42 lines; `uv run python -m unittest` ran 37 tests, OK with 3 live tests skipped, on 2026-11-30. The file remains in history at 5b9a496.
Traces: R-006, L-012
Status: active

## L-062 TT-002 folds the inline-header test into the file test

Date: 2026-11-30
Stage: trim
Type: CHANGE
What: One test now checks the CSV header for both the file and the inline schema, and the separate inline test is removed.
Why: Its assertion repeated one made elsewhere (B11).
Basis: ACTUAL
Evidence: Commit a6de2a4 changed tests/test_cli.py (3 lines added, 3 removed); `uv run python -m unittest` ran 36 tests, OK with 3 live tests skipped, on 2026-11-30.
Traces: R-002
Status: active

## L-063 TT-003 drops the extra quota-refusal cases

Date: 2026-11-30
Stage: trim
Type: CHANGE
What: The R-006 quota-stop test now has two cases, a refused repair request and a refused judging request.
Why: The user asked to remove test cases that go beyond the Must acceptance criteria (B11).
Basis: ACTUAL
Evidence: Commit 0cd520f changed tests/test_cli.py (3 lines added, 7 removed); `uv run python -m unittest` ran 36 tests, OK with 3 live tests skipped, on 2026-11-30.
Traces: R-006, R-010
Status: active

## L-064 TT-004 drops the missing --out test case

Date: 2026-11-30
Stage: trim
Type: CHANGE
What: The R-007 path test no longer checks a missing --out flag, and its name no longer says "missing".
Why: No acceptance criterion names the case (B11), and the user asked to remove such cases.
Basis: ACTUAL
Evidence: Commit 69c607a changed tests/test_cli.py (2 lines added, 2 removed); `uv run python -m unittest` ran 36 tests, OK with 3 live tests skipped, on 2026-11-30.
Traces: R-007
Status: active

## L-065 TT-005 drops the row-100 regeneration case

Date: 2026-11-30
Stage: trim
Type: CHANGE
What: The R-024 test no longer checks that rows after row 100 are replaced; the sampled regeneration case stays.
Why: The SPEC does not state that behavior (L-054), and the user answered "Keep" for the sampled case, which checks R-024 criterion 1.
Basis: ACTUAL
Evidence: Commit 01e3cdc removed 4 lines from tests/test_cli.py; `uv run python -m unittest` ran 36 tests, OK with 3 live tests skipped, on 2026-11-30.
Traces: R-024, L-054
Status: active

## L-066 TT-006 drops the empty web schema case

Date: 2026-11-30
Stage: trim
Type: CHANGE
What: The R-019 web test now checks only a row count of 9.
Why: No acceptance criterion names the empty-schema case (B11), and the user asked to remove such cases.
Basis: ACTUAL
Evidence: Commit f95d233 changed tests/test_web.py (2 lines added, 8 removed); `uv run python -m unittest` ran 36 tests, OK with 3 live tests skipped, on 2026-11-30.
Traces: R-019
Status: active

## L-067 TC-006 moves the batch loop into run

Date: 2026-11-30
Stage: trim
Type: CHANGE
What: The batch loop now sits in run and RunResult is built in run_result; judge_next_part still replaces rows in place, as the user chose (answer "A").
Why: The re-yielded shared list was hard to follow (CL6), and judging replacement rows in run would have nested four levels (CL3).
Basis: ACTUAL
Evidence: Commit ae44523 changed data_maker/core.py (39 lines added, 38 removed); the suite ran 36 tests, OK with 3 skipped, the tests from 71f5f5a ran 37, OK with 3 skipped, and 20,000 random model scripts gave identical output from the old and new run, on 2026-11-30.
Traces: R-006, R-009, R-024, L-054, L-056
Status: active

## L-068 TC-007 splits the verdict tally out of judge_part

Date: 2026-11-30
Stage: trim
Type: CHANGE
What: The lines that add verdicts to the totals are now the function tally_verdicts, called by judge_part.
Why: judge_part judged, counted and partitioned in one body (CL2).
Basis: ACTUAL
Evidence: Commit a7ac041 changed data_maker/core.py (12 lines added, 4 removed); the suite ran 36 tests, OK with 3 skipped, on 2026-11-30, and 20,000 random model scripts gave identical output before and after.
Traces: R-008, R-011, R-013, R-015
Status: active

## L-069 TC-008 renames the two sample-rate functions

Date: 2026-11-30
Stage: trim
Type: CHANGE
What: sample_rate_for is now rate_for_rejections and sample_rate_from is now rate_after_part.
Why: The two names differed by one preposition and did not say what each does (CL1).
Basis: ACTUAL
Evidence: Commit bf89934 changed data_maker/core.py (4 lines added, 4 removed); `uv run python -m unittest` ran 36 tests, OK with 3 live tests skipped, on 2026-11-30.
Traces: R-009
Status: active

## L-070 TC-009 formats input errors in one function

Date: 2026-11-30
Stage: trim
Type: CHANGE
What: The command-line run, schema suggestion and the web form now prefix input errors through error_lines in cli.py.
Why: The same formatting was written three times (CL5).
Basis: ACTUAL
Evidence: Commit 4ebf550 changed data_maker/cli.py and web.py (8 lines added, 4 removed); the suite ran 36 tests, OK with 3 skipped, on 2026-11-30, and 186 bad-input cases gave identical output before and after.
Traces: R-001, R-003, R-017, R-019
Status: active

## L-071 TC-010 renames the quota-stop verdict variable

Date: 2026-11-30
Stage: trim
Type: CHANGE
What: The variable row_1 in the quota-stop test is now rejects_row_1.
Why: The name read as a row but held verdicts that reject row 1 (CL1).
Basis: ACTUAL
Evidence: Commit 9097554 changed tests/test_cli.py (3 lines added, 3 removed); `uv run python -m unittest` ran 36 tests, OK with 3 live tests skipped, on 2026-11-30.
Traces: R-006
Status: active

## L-072 Test a blank schema in the web form

Date: 2026-11-30
Stage: trim
Type: PROPOSAL
What: Propose restoring a test that submits a blank schema through the web form.
Why: Without the empty-text default in run_form such a request would crash, and no test has covered it since TT-006.
Basis: ACTUAL
Evidence: On 2026-11-30 a scratch copy with the default removed from data_maker/web.py passed the suite (36 tests, 3 skipped), and a blank schema raised TypeError there.
Traces: R-019, L-066
Status: accepted

## L-073 State a tier deviation for Should-item tests

Date: 2026-11-30
Stage: trim
Type: PROPOSAL
What: Propose a SPEC tier deviation that allows tests of Should items.
Why: The user chose to keep those tests, and tier T1 tests Must criteria only.
Basis: ACTUAL
Evidence: The SPEC 0.4 tier element names only the R-024 deviation; user answer "Keep the tests for should", 2026-11-30.
Traces: R-013, R-014, R-015, R-016, R-017, R-018, R-019, R-020, R-021, R-022, R-023, R-024, R-025
Status: open

## L-074 Close-out of the SPEC 0.4 trim

Date: 2026-11-30
Stage: close
Type: CLOSE
What: SPEC 0.4 is closed out with 11 of 11 findings in TRIM-REPORT.md applied, TT-005 as amended and TC-006 in part.
Why: The user asked to close out after the approved findings were applied.
Basis: ACTUAL
Evidence: docs/CLOSE-OUT.md; on 2026-11-30 at 535538f `uv run python -m unittest` ran 36 tests, OK with 3 skipped, and `uv run --env-file .env python -m unittest tests.test_live -v` ran those 3, OK.
Traces: L-073
Status: active

## L-075 SPEC 0.5 adds a comic book web UI

Date: 2026-11-30
Stage: design
Type: PLAN_CHANGE
What: SPEC 0.5 adds R-027 to R-030 (theme, characters during a run, data quality report, retcon report), DESIGN adds D-011, and slices S-012 to S-014 are added outside the unchanged 11-hour appetite. The remarks are written in the code, and the retcon report lists the first 20 rejected rows.
Why: The user asked for an action comic book web UI, which the SPEC did not cover and PLAN S-008 left without progress display.
Basis: ACTUAL
Evidence: User request, answers "Live per batch (Recommended)", "Written in code (Recommended)" and "Before and after (Recommended)", and approval "go" of the proposed requirements, 2026-11-30.
Traces: R-027, R-028, R-029, R-030, D-011, S-012, S-013, S-014
Status: active

## L-076 Stream the web page as the run progresses

Date: 2026-11-30
Stage: design
Type: DECISION
What: The web run stays one synchronous request whose page is written in parts, with a ModelService wrapper in the web module seeing each step (D-011).
Why: R-028 needs each step shown as it happens, with no new dependency, thread, or script.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-011; SPEC R-028; user answer "Live per batch (Recommended)", 2026-11-30.
Traces: D-011, D-004, D-009, R-027, R-028, R-029, R-030
Status: active

## L-077 Commit the character images

Date: 2026-11-30
Stage: design
Type: DECISION
What: The images of Stan Lee and Comic Book Guy in images/ are committed to the public repository.
Why: The user wants a clone of the repository to have the full look, having been told the art is likely copyrighted.
Basis: ACTUAL
Evidence: User answer "Commit them", 2026-11-30.
Traces: S-012, R-027, R-028
Status: active

## L-078 S-012 gives the web UI a comic book theme

Date: 2026-11-30
Stage: build
Type: SLICE
What: The web page is titled Canonical Data Maker, with a yellow background, red and black elements, and comic fonts, and the two character images are served for S-013. This completes R-027.
Why: The user asked for an action comic book style web UI.
Basis: ACTUAL
Evidence: `uv run python -m unittest` ran 38 tests, OK with 3 live tests skipped, on 2026-11-30, and headless Edge screenshots the same day showed the theme, with installed fonts when Google Fonts was blocked. The user reported on the manual browser check that "the page looks right" on 2026-11-30.
Traces: S-012, R-027, R-028, D-011
Status: active

## L-079 S-013 shows the characters during a web run

Date: 2026-11-30
Stage: build
Type: SLICE
What: A web run shows Stan Lee while rows are generated and Comic Book Guy while they are judged and repaired, in a panel covering the window, and a closed browser does not stop the run. This completes R-028.
Why: The user asked for the characters to appear as the data is generated, judged, and fixed.
Basis: ACTUAL
Evidence: `uv run python -m unittest` ran 41 tests, OK with 3 live tests skipped, on 2026-11-30; the new tests failed against scratch copies of data_maker/web.py with the ignored write or the panel order broken; headless Edge screenshots showed each panel during a run. The user reported on the manual live run "It works" on 2026-11-30, and that the characters pass too quickly to read.
Traces: S-013, R-028, D-011
Status: active

## L-080 SPEC 0.6 keeps the characters on the page

Date: 2026-11-30
Stage: design
Type: PLAN_CHANGE
What: SPEC 0.6 amends R-028 so each character stays on the page during a run, has the reports of R-029 and R-030 show Comic Book Guy, and adds R-031, Stan Lee's generation report. D-011 is amended, and S-014 takes the new layout.
Why: In a live run the panels passed too quickly to read.
Basis: ACTUAL
Evidence: User request "Can we place them inline of the main page as part of the generation report, and just add their remarks?" and answer "Panels stack up (Recommended)", 2026-11-30.
Traces: R-028, R-029, R-030, R-031, D-011, S-014, L-079
Status: active

## L-081 A script scrolls to the panels as a run starts

Date: 2026-11-30
Stage: build
Type: DECISION
What: A one-line script at the start of the live panels scrolls the page to them, which D-011 and the S-014 Builds line now state.
Why: The browser follows the #report fragment only once the whole page has arrived, so the panels stayed below the window during a run.
Basis: ACTUAL
Evidence: In headless Edge on 2026-11-30, six seconds into a run the page had not scrolled without the script, and with it had scrolled to #report.
Traces: S-014, D-011, R-028
Status: active

## L-082 S-014 puts the characters and their reports on the page

Date: 2026-11-30
Stage: build
Type: SLICE
What: During a web run each character's panel is added below the form and stays, and a finished run shows Stan Lee's generation report and Comic Book Guy's data quality and retcon reports, each with a remark. This completes R-028 as amended, R-029, R-030, and R-031.
Why: The user asked for the characters on the main page as part of the report, with their remarks.
Basis: ACTUAL
Evidence: `uv run python -m unittest` ran 55 tests, OK with 3 live tests skipped, on 2026-11-30. The same day, 5,000 random model scripts gave the same CSV and result from the old and new data_maker/core.py, and headless Edge showed the panels during a run and the three reports after it. The user answered "pass" to the manual browser check on 2026-11-30.
Traces: S-014, R-028, R-029, R-030, R-031, D-011, L-080, L-081
Status: active

## L-083 Unreadable responses become failures, and errors get a voice

Date: 2026-11-30
Stage: design
Type: PLAN_CHANGE
What: L-058 is accepted: SPEC 0.7 makes an unreadable model response a model-service failure under R-023 and adds R-032, a character's error message for any stopped web run. D-003 and D-011 are amended, and slice S-015 is added outside the unchanged 11-hour appetite. The command line keeps its plain one-line error.
Why: Such a response ends the run in a traceback, and on the web it leaves the progress panels with no report.
Basis: ACTUAL
Evidence: User instruction "L58 - write an error message in the character's voice" and answer "Any error (Recommended)", 2026-11-30.
Traces: L-058, R-023, R-024, R-032, D-003, D-011, S-015
Status: active

## L-084 S-015 reports stopped runs in a character's voice

Date: 2026-11-30
Stage: build
Type: SLICE
What: An unreadable model response now stops a run like any other model failure instead of ending it in a traceback, and a stopped web run opens its results with an error message from Stan Lee or Comic Book Guy above the plain cause. This completes R-023 as amended and R-032.
Why: A run ended by such a response left no report, and on the web it left the progress panels on the page.
Basis: ACTUAL
Evidence: `uv run python -m unittest` ran 63 tests, OK with 3 live tests skipped, on 2026-11-30, and headless Edge screenshots with stand-in models the same day showed both characters' messages. The user answered "pass" on 2026-11-30 to a request to reply once the live tests and the manual browser check looked right.
Traces: S-015, R-023, R-024, R-032, D-003, D-011, L-058, L-083
Status: active

## L-085 SPEC 0.8 adds a token usage report

Date: 2026-11-30
Stage: design
Type: PLAN_CHANGE
What: SPEC 0.8 adds R-033, a web report of the run's tokens by step delivered by Mr. Burns, DESIGN adds D-012, and slice S-016 is added outside the unchanged 11-hour appetite. The command line and DC-03 are unchanged, and there is no cost estimate.
Why: The user wants telemetry on what a run uses.
Basis: ACTUAL
Evidence: User instruction "Let's add a token usage report at the end delivered by Mr Burns" and answers "Web page only (Recommended)" and "By step (Recommended)", 2026-11-30.
Traces: R-033, D-012, S-016
Status: active

## L-086 Meter the model service once per run

Date: 2026-11-30
Stage: design
Type: DECISION
What: ModelService gains metered(on_usage), which returns a service reporting each reply's token counts to that run alone (D-012).
Why: The web server shares one service between runs, so totals kept on it would mix.
Basis: ACTUAL
Evidence: create_server in data_maker/web.py holds one model for a ThreadingHTTPServer; google-genai 3.6.1 replies carry usage_metadata with prompt, candidates, thoughts, and total token counts.
Traces: D-012, D-011, D-004, R-033
Status: active

## L-087 S-016 reports the tokens each web run uses

Date: 2026-12-01
Stage: build
Type: SLICE
What: A finished web run now ends with Mr. Burns' token usage report: a remark and the requests and input, output, thinking, and total tokens for generating, judging, repairing, and the run. This completes R-033.
Why: The user wants telemetry on what a run uses.
Basis: ACTUAL
Evidence: `uv run python -m unittest` ran 74 tests, OK with 4 live tests skipped, on 2026-12-01, and a headless Edge screenshot with a stand-in model showed the report on 2026-11-30. The user answered "Pass" on 2026-12-01 to a request to reply once the live tests and the manual browser check looked right.
Traces: S-016, R-033, D-012, L-085, L-086
Status: active

## L-088 SPEC 0.9 states the page scrolling

Date: 2026-12-01
Stage: close
Type: PLAN_CHANGE
What: SPEC 0.9 adds two R-028 criteria for scrolling built in S-014: to the characters as a run starts, and to the results or input errors once the page has loaded. D-011 now speaks of the character images rather than two of them (DD-004). No code changed.
Why: The close-out draft found the scrolling built but not stated (P-013), and D-011 out of date.
Basis: ACTUAL
Evidence: User instructions of 2026-12-01 to add the page scrolling to the SPEC and to fix the doc drift. Headless Edge showed the scroll to the panels on 2026-11-30 (L-081), and an input error in view after submitting on 2026-12-01.
Traces: P-013, DD-004, R-028, D-011, S-014, L-081
Status: active

## L-089 Record the character image changes of cd98524

Date: 2026-12-01
Stage: close
Type: DECISION
What: Commit cd98524 added images/Mr_Burns.png, replaced stanLee.png and comicBookGuy.png with versions facing the other way, and removed lionel.png, which 7e312b6 had added and nothing used. This entry records the change after the fact.
Why: No entry covered it (DD-005), and no reason was recorded at the time.
Basis: ACTUAL
Evidence: `git log --name-status` on images/ shows the changes in 7e312b6 and cd98524; the images were viewed on 2026-11-30; user instruction to fix DD-005, 2026-12-01.
Traces: DD-005, L-077, R-028, R-033, S-015, S-016
Status: active

## L-090 Close-out of SPEC 0.9

Date: 2026-12-01
Stage: close
Type: CLOSE
What: SPEC 0.9 is closed out with slices S-012 to S-016 built, every gate check passed or not applicable, and no trim review of the new code.
Why: The user asked for an updated close-out and approved the draft.
Basis: ACTUAL
Evidence: docs/CLOSE-OUT.md; on 2026-12-01, with code and tests matching ac0a113, `uv run python -m unittest` ran 74 tests, OK with 4 skipped, and `uv run --env-file .env python -m unittest tests.test_live -v` ran those 4, OK. The user answered "approve", 2026-12-01.
Traces: S-012, S-013, S-014, S-015, S-016, L-057, L-072, L-073, L-088, L-089
Status: active

## L-091 SPEC 0.10 adds primary_key, datetime, and the web column builder

Date: 2026-12-23
Stage: design
Type: PLAN_CHANGE
What: SPEC 0.10 updates DC-01 and DC-02 to include datetime (YYYY-MM-DDTHH:MM:SS) and primary_key (sequential integers starting at 1 across delivered rows, at most one per table, with at least one non-primary_key field), adds R-034 and R-035, and adds slices S-017 and S-018 outside the unchanged 11-hour appetite.
Why: The user asked to fix ID fields resetting back to 1 after each 50-row batch and to replace the confusing name:type schema syntax in the web UI with column name inputs, type dropdowns, and an add-column button.
Basis: ACTUAL
Evidence: User request and design answers of 2026-12-23; SPEC.md 0.10; docs/KICKOFF/PLAN.md S-017 and S-018.
Traces: R-002, R-005, R-019, R-027, R-034, R-035, S-017, S-018
Status: active

## L-092 Generate primary_key values locally in append_rows

Date: 2026-12-23
Stage: design
Type: DECISION
What: Strip primary_key fields via model_fields() before model calls, schema validation, repairs, and comic rejected-row displays; assign contiguous 1..delivered primary_key values inside append_rows() using totals["delivered"] + 1 (D-013). Add datetime validation via exact ASCII regex and datetime.fromisoformat.
Why: Prevents duplicate, skipped, or batch-resetting IDs across 50-row batches, dropped/repaired rows, R-024 regenerations, and R-006 quota stops without depending on model arithmetic.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-013; data_maker/core.py; data_maker/model.py; data_maker/comic.py.
Traces: D-013, R-002, R-005, R-034
Status: active

## L-093 Replace web schema textarea with a dynamic column builder

Date: 2026-12-23
Stage: design
Type: DECISION
What: render_form() renders repeatable column rows (col_name input, col_type select over SCHEMA_TYPES, Remove button), a template, + Add Column button, and minimal inline JS, styled in theme.css within the R-027 comic book palette (D-014). Submissions parse via parse_qs(..., keep_blank_values=True) and zip_longest, validate through check_inputs(..., columns=columns) and validate_fields(), and preserve escaped values across submissions.
Why: Removes confusing name:type syntax while sharing field validation with the CLI and adding no dependencies.
Basis: ACTUAL
Evidence: docs/KICKOFF/DESIGN.md D-014; data_maker/web.py; data_maker/theme.css.
Traces: D-014, R-019, R-027, R-035
Status: active

## L-094 S-017 adds primary_key and datetime support

Date: 2026-12-23
Stage: build
Type: SLICE
What: Added datetime validation and locally numbered contiguous primary_key columns across core, model, and comic modules, including schema rejection of multiple or sole primary_key fields.
Why: Delivers R-034 so generated datasets can include a reliable primary key across any row count and batch count, and supports datetime values.
Basis: ACTUAL
Evidence: `uv run python -m unittest -v` ran 84 tests in 7.956s, OK (skipped=4 live tests without GEMINI_API_KEY), covering datetime validation, multi-batch 1..120 numbering, drops/repairs, non-first column position, quota stops, R-024 regeneration, suggest_schema acceptance, VALUE_FORMAT prompt, and comic report display without primary_key.
Traces: S-017, D-013, R-002, R-005, R-034
Status: active

## L-095 S-018 adds the web UI dynamic column builder

Date: 2026-12-23
Stage: build
Type: SLICE
What: Replaced the web UI schema textarea with repeatable column name/type rows, Add Column and Remove controls, preserved escaped form state on submission, and added blank-column rejection testing (accepting L-072).
Why: Delivers R-035 so web UI users no longer need to type name:type schema syntax.
Basis: ACTUAL
Evidence: `uv run python -m unittest -v` ran 84 tests in 7.956s, OK (skipped=4 live tests without GEMINI_API_KEY), covering rendered controls/options, blank-column rejection with zero model calls, 120-row web download with contiguous primary_key and datetime, and preserved/escaped invalid form values.
Traces: S-018, D-014, L-072, R-019, R-027, R-035
Status: active

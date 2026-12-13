# Plan: implementing the remaining SPEC.audit decisions

Decided 2026-12-12. Source: the open questions in `docs/KICKOFF/SPEC.audit.md`. Each step below is
one commit. Do them in order: step 2 depends on step 1, and step 3 reads step 1's snapshot filter.

## Ground rules for whoever implements this

- **The user runs every git write** (add, commit, push, stash). Read-only git is fine. Draft a commit
  message only when asked: a `git add --` line with explicit paths, then the message in its own
  code block, wrapped at 72, with no emoji and no Co-Authored-By or Claude attribution.
- **No Docker and no Gemini calls without the user's go-ahead.** Step 7 needs Docker to verify; ask
  first. No step needs Gemini. Re-measuring the LLM under the new prompt is the user's call.
- **Never edit the real warehouse** (`data/warehouse.duckdb`). Verify dbt changes on a copy in
  your session's scratchpad (`<S>` below):
  1. Copy `data/warehouse.duckdb` to `<S>/data/warehouse.duckdb`.
  2. Write `<S>/prof/profiles.yml`: the same as `transform/profiles.yml`, with `path:` set to the
     copy's absolute path.
  3. From `transform/`, run `../.venv/Scripts/dbt.exe build --profiles-dir <S>/prof
     --target-path <S>/target --log-path <S>/logs --vars "{data_root: <absolute path to
     Batcave_IDS/data>}"`.

  Keep `--target-path` in the scratchpad so `transform/target/` is untouched. Re-copy the
  warehouse whenever the user has run `make transform` since your last copy. If the user has the
  warehouse open (dashboard, Dagster, a finale), the copy can fail on the lock: ask them to close
  it.
- **Published numbers stay as measured.** Do not edit any existing results table. New figures go in
  a dated "Re-measured" note or a new section, next to the old ones.
- **Windows:** ad-hoc patch scripts write with `newline=''` or binary mode. Run tools as
  `.venv/Scripts/<tool>.exe` with `PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1`, and pytest with
  `-p no:cacheprovider`. sqlfluff runs from `transform/`. Ruff line length is 100.
- **Every step ends with:** pytest green, `ruff check` and `ruff format --check` clean, sqlfluff
  clean on changed SQL, dbt build green on the scratch copy (for SQL steps), a dated entry in
  `docs/09-engineering-log.md`, and a one-line mirror in `docs/Master_Engineering_Log.md` Part 11.
- Steps 5 and 6 change Track B code. The user approved them in these decisions, so no further
  flag is needed, but name it in the log entry.

---

## Step 0 - Record the decisions (docs only)

- `docs/KICKOFF/SPEC.audit.md`: after `</open_questions>`, add a `<decisions date="2026-12-12">`
  block with one `<decision question="FR-xxx">` per answered question (all 18), naming the option
  chosen and the commit or step that implements it. Do not delete the questions.
- docs/09: entry listing the 11 decisions and this plan's path.

## Step 1 - Snapshot identity for predictions (Q FR-048, docs/06 Phase 12)

**Goal:** a triage run never mixes with an earlier one, and `make eval` scores exactly one named
run.

1. `services/triage/store.py`
   - Add `snapshot_id varchar` to `_SCHEMA`.
   - `ensure_table`: after `create table if not exists`, run
     `alter table raw_triage_predictions add column if not exists snapshot_id varchar`, then
     `update raw_triage_predictions set snapshot_id = 'legacy' where snapshot_id is null`.
     DuckDB may refuse `ALTER` on a table with a primary key. Check on the scratch copy first. If it
     refuses, migrate by creating the new table, copying the rows across and swapping the names
     inside one transaction.
   - `_order_id(snapshot_id, session_id, source)` returns `f"{snapshot_id}:{session_id}:{source}"`.
     Re-triaging the same session in the same snapshot still overwrites. A new snapshot adds rows.
   - New `new_snapshot_id(kind: str) -> str` returns `f"{utc:%Y%m%dT%H%M%SZ}-{kind}"`.
   - Both `write_*_order` functions take `snapshot_id` and **insert with an explicit column list**.
     The current inserts are positional and would break silently when a column is added.
2. `services/triage/__main__.py`
   - `run_triage` creates one snapshot id per call: kind `top<limit>` or `strat<N>`. It passes the
     id to every write and prints it.
   - `eval` gets `--snapshot <id>`. With no flag, it uses the snapshot the dbt models chose (below).
     It prints the snapshot id and its n per source first.
   - Orphans (orders in the chosen snapshot with no `fct_attack_runs` row) make `eval` exit
     nonzero with the count and the snapshot id. `--allow-orphans` downgrades this to a warning.
     This is the n=36 to n=28 case, which currently passes silently.
3. `services/triage/console_triage.py` writes with snapshot id `console`.
4. `orchestration/definitions.py`: no change beyond what `run_triage` does. Check that the asset
   still materializes in the existing Dagster test.
5. dbt
   - `sources.yml`: document `snapshot_id`. Fix the stale "Groq API" wording at the same time
     (audit X-26).
   - `fct_intervention_orders.sql`: carry `snapshot_id`. Update the header: one row per
     (snapshot, session, source).
   - New model `models/marts/int_eval_snapshot.sql` (no tag; it holds no data from either side of
     the boundary) returning exactly one row, `snapshot_id`:
     `var('eval_snapshot')` if set, else the non-`console` snapshot with the latest
     `max(issued_at)`. Add a test that it returns exactly one row when predictions exist.
   - `fct_triage_evaluations.sql` and `fct_technique_evaluations.sql` filter to that snapshot.
     `mart_detection_coverage` and `mart_remediation` inherit the filter.
6. `Makefile`: `eval` runs `dbt run --select int_eval_snapshot+ --vars '{eval_snapshot: $(SNAPSHOT)}'`
   when `SNAPSHOT` is set, then `python -m services.triage eval`. Without `SNAPSHOT`, it behaves as
   now. Keep the Windows quoting working (test it under PowerShell and Git Bash).
7. Tests
   - store: two snapshots for the same session give two rows. The same snapshot twice gives one
     row. Legacy rows are backfilled. Inserts survive a reordered schema.
   - dbt (pytest, in the `test_dbt_villain_names.py` style): the evaluation models see only the
     chosen snapshot, and the var overrides the default.
   - eval: orphans give a nonzero exit, and `--allow-orphans` gives a warning.
8. Docs: docs/02 (the table and its key), docs/04 (how to reproduce a published table: name the
   snapshot), docs/06 Phase 12 marked done with a pointer to docs/09, and the README if it mentions
   `make eval`'s n.

## Step 2 - Triage trigger matches the code (Q FR-047)

Docs only, because step 1 made re-triage safe.
- docs/04 "Trigger": the asset is `triage/raw_triage_predictions`. `make triage` takes up to
  `LIMIT` (default 60) sessions at or above the threshold, highest score first, re-triaging into a
  new snapshot. `make triage-eval-sample` takes the stratified per-villain selection that the
  published evaluation uses. Reference sessions are always skipped.
- Remove the "limit 10, skip already-triaged" description. Note the change in docs/09 as a doc
  correction.

## Step 3 - The four missing evaluation metrics (Q FR-055)

All computed from predictions already stored. **No new Gemini calls.** Each metric reports n per
source. The baseline writes `identified_tactics = '[]'` and no stage, so it gets "n/a" where a
field doesn't exist. Do not invent values.

1. **Calibration:** per source, mean `confidence` on exact-correct versus incorrect orders, with
   counts and the difference. Print "confidence is uninformative" when the difference is under
   0.05 (docs/04's wording: "if equal, say so"). Note in the output that the baseline's confidence
   is `1/(1+distance)`, not a probability, so compare within a source, not across sources.
2. **Tactic-level recall:** new model `fct_tactic_evaluations` (tag `ground_truth`), one row per
   order per distinct `attack_tactic_id` in `dim_techniques`, carrying `predicted` and `actual`.
   - `actual`: the tactic of any technique attempted in the run.
   - `predicted`: the tactic is in `identified_tactics`, OR it is the tactic of a predicted
     technique. Using both sources is what lets the baseline earn tactic credit.
   - Recall = sum(predicted and actual) / sum(actual), per source, filtered to the eval snapshot.
3. **Stage reconstruction:** add to `fct_triage_evaluations` the columns `true_max_stage`
   (`fct_attack_runs.max_stage_reached`), `reconstructed_stage_reached`, `stage_exact` and
   `stage_within_one` (null when the prediction has no stage). Report the exact and within-one
   rates over the non-null rows, with n.
4. **Named but never attempted:** per source, false positives / all predicted in-catalog
   techniques, from `fct_technique_evaluations`. Rename the column `make eval` currently prints as
   `hallucination_rate` to `unknown_ids_per_order`, which is what it measures. Note in docs/04
   that the new rate equals 1 - precision.

- `make eval` prints a new "Reconstruction" block after the technique table.
- Tests: pytest over small DuckDB fixtures for each metric, including the baseline's empty tactics
  and null stage, plus dbt schema tests (not_null on keys, accepted values on booleans).
- docs/04: the definitions as built. Then run `make eval` on the scratch copy and put the figures
  in a new dated "Reconstruction metrics" section, labeled with the snapshot id.
- The "Evidence quality" row stays a manual spot-check. Say so in docs/04 rather than building it.

## Step 4 - Prompt v2: villain notes that match the simulator (Q FR-016)

1. Move `SIGNATURE_NOTES` out of `prompt.py` into `prompts/v1/signature_notes.json`, verbatim, so
   v1 stays reproducible. `prompt.py` loads the notes from `prompts/<PROMPT_VERSION>/`.
2. **Check every note against the code and the data, not only the three the audit named.** For
   each claim, check `services/simulator/signatures.py` and `session.py`, then measure it per
   villain on headless sessions in the scratch warehouse (`int_session_features_observed`,
   `stg_attack_events`). Known wrong:
   - Joker's path abandonment and nonsense payloads: the code only sends absurd methods, at 25%.
   - Two-Face's 50/50 path choice: the code only sends every request twice.
   - Catwoman's "exactly one tier-4 touch": the code only sets a clean-exit flag.

   Also verify Riddler's and Two-Face's "stops on the first error", Bane's "large repeated
   bodies", Poison Ivy's "body size grows" and Scarecrow's "gives up quickly". Record each check's
   result (claim, code path, measured value) in the docs/09 entry.
3. Write `prompts/v2/` (template copied, plus the corrected `signature_notes.json`). Every note
   states only what the code produces and the data shows. Set `PROMPT_VERSION = "v2"`.
4. docs/03 Layer 2 is rewritten to match the code as well (Joker, Two-Face, Catwoman, and anything
   step 2 finds). Fix `machine.py`'s docstring claiming Ra's al Ghul leads pivot_ratio (audit X-25).
5. Tests: v1 and v2 both load, and each covers all 12 villains. The rendered v1 prompt is
   byte-identical to the current one (snapshot it before moving).
6. docs/04: v2 exists and is **not yet measured**. The current LLM numbers belong to v1. Measuring
   v2 is `make triage-eval-sample` with a key, which now lands in its own snapshot. That is the
   user's decision.

## Step 5 - Detection formula: the code is authoritative (Q FR-012)

Docs only. docs/07 "What makes an attempt detected" gets the code's formula:
`min(0.85, 0.05 x noise_generated x (1 - 0.7 x intelligence/100))`, with why: the Phase 3 change to
intelligence-aware detection, see docs/09's entry starting "the Phase 2 detection formula ...
detected roughly 48%". Grep docs/03, docs/07 and the README for any other statement or number
derived from `noise/10` or the 0.9 cap, and list each one in the log entry before changing it.

## Step 6 - Console: consent in the backend, and pathologies stay on (Q FR-075, FR-056) - Track B

1. `services/console/app.py`: `/batbot/start` takes a body `{"acknowledged": true}` (a Pydantic
   model). If it is missing or false, return 400 and create no conversation. On success, record
   `consent_acknowledged_at` (UTC) on the session and include it in the session payload. Fix the
   docstring that says reaching the endpoint is the acknowledgment.
2. `console/app.js` (the `batbot/start` call): send the body.
3. Tests: no body gives 400, `false` gives 400, and in both cases `session.batbot` stays `None`.
   `true` starts the chat and sets the timestamp. The existing 409 test still passes.
4. Pathologies: add a comment at `SessionRegistry.create` that pathologies are on by decision,
   with the reason (observed stream only; console sessions are excluded from evaluation and the
   reference), plus a test pinning it. docs/08 gets the same sentence.
5. Docs: docs/06 Phase 9 checkpoint (now true), docs/08 consent section, and the console API
   contract in docs/01 if it lists the endpoint.

## Step 7 - Remove unused dependencies (Q unnamed) - needs Docker go-ahead to verify

1. `pyproject.toml`: drop `dagster-duckdb`. Then `uv lock` (this rewrites `uv.lock`; tell the user)
   and run the tests under the new lock.
2. `docker-compose.yml`: drop `--schema-registry-addr` and its argument, and the `18081` port
   mapping. Redpanda's dev-container mode may still start a registry listener inside the
   container. That is acceptable, since it is no longer published. Say so in docs/05.
3. Docs: docs/05 (the dependency list and "DuckDB resource configured" at about line 189), and
   CLAUDE.md's Stack line (gitignored, but keep it true).
4. Verification needs the stack up (`make dev-up`, one `make attack`, `make landing-check`). **Ask
   the user before running it.** Without a go-ahead, leave the compose change verified only by
   `docker compose config` and say so.

## Step 8 - Dagster stays manual, plus small doc corrections (Q FR-065, FR-074, Track C)

1. `orchestration/definitions.py`: set `default_status=DefaultScheduleStatus.STOPPED` and
   `DefaultSensorStatus.STOPPED` explicitly, with a comment giving the reasons: up to 60 Gemini
   calls every 15 minutes, and the sensor's `hash()` fingerprint changes between processes.
   docs/05's Dagster section says the same.
2. akabab: README Attribution and CLAUDE.md say the 12-row `transform/seeds/villains.csv` is the
   subset taken from akabab. Keep the credit. Remove `data/villains/` from CLAUDE.md's layout, or
   say it holds only `.gitkeep`.
3. Track C: in the step 0 decisions block, mark it out of scope for this spec, with its spec living
   in `k8s-data-platform/HANDOFF.md`.
4. Small items from the audit's discrepancy list: the Makefile "Stubs - not yet implemented" header
   and the `.pre-commit-config.yaml` "Add in Phase 5" comment (X-26), and the docs/02
   relationships-test location (X-27).

## Step 9 - Nothing silently dropped (bugs #1, #3, #4)

1. **Consumer: a bad field quarantines one row, not the whole batch (#1).** Today one bad value
   (for example a non-integer `path_tier`) makes `build_table` (`services/consumer/writer.py:79`)
   raise out of `run()`. The consumer exits without committing, then replays the same batch and
   fails again on restart.
   - In the flush path, catch the type error from building a kind's table. Rebuild that kind row by
     row. Write the rows that convert, and quarantine the rows that don't, with the error text.
   - Quarantine to `data/quarantine/invalid_fields/`, with the same file naming (offset in the
     name), content and replay idempotence as `undeserializable/`.
   - Offsets then commit as normal, because quarantining is the successful handling.
   - The fast path (one `build_table` per kind) stays as it is when nothing fails.
2. **Consumer: an empty message (tombstone) is quarantined, not a crash (#4).** `json.loads(None)`
   raises `TypeError`, which `handle()` doesn't catch (`consumer.py:131`). Treat a `None` value
   before parsing as undeserializable, with reason `null message value`.
3. **Count the new quarantine category** wherever `undeserializable` is counted. Find every reader
   first (`landing_check.py`, and any model or source over `data/quarantine/`), so that
   reconciliation still balances.
4. **`assert_chat_features_excluded_from_threat_score` must not pass vacuously (#3).** It reads
   `information_schema` with no dependency on `mart_threat_scores`, so on a clean build it can
   run before the table exists and pass without checking anything.
   - Add `-- depends_on: {{ ref('mart_threat_scores') }}`.
   - Fail if `mart_threat_scores` is missing from `information_schema`, as the attempt_id guard
     now does.
5. Tests:
   - A batch with one bad `path_tier` row lands every other row, quarantines that one, and
     commits its offsets.
   - A tombstone is quarantined.
   - A replay of either case writes no duplicate quarantine files.
   - On the dbt side, show the chat test fails when a chat column is present and when the table is
     missing, in the style of the existing guard-test checks.
6. Docs: docs/02 (the quarantine categories), docs/03 or docs/exercises.md wherever the
   quarantine layout is described, and docs/01 if it lists them.

## Step 10 - Harden the console and the services (bugs #2, #5, #6, #7, #8, #11, #12; Track B for #2, #6, #7, #8, #12)

1. **Bat bot falls back when Gemini fails (#2).** `generate_bot_turn` (`services/console/batbot.py`)
   raises `RuntimeError` after its retries, and `/batbot/reply` turns that into an unhandled 500.
   - On failure, return a scripted turn for the same objective. A degraded script already exists
     for the finale (`build_degraded_script`), so follow that precedent.
   - Mark the chat_turn event so the failure stays countable: for example `latency_ms` null and a
     `fallback` flag, but only if the schema allows. If adding a field would change the
     `chat_turn` contract, ask the user first instead.
   - The conversation continues to the reveal as normal.
   - Test: a client that always raises still gets a full conversation, with no 500.
2. **Cap the honeypot request body (#5).** At `services/honeypot/app.py:173`:
   - Read at most `MAX_BODY_BYTES = 65536`.
   - Store the cut-off body and the real `body_bytes`, and add `body_truncated: bool` to the
     request event if the schema allows. If it doesn't, store only the cut-off body, and treat
     `body_bytes > 65536` as the flag.
   - The response stays the same canned one.
   - Read the body in chunks so a huge body is never held whole.
   - Test with a 1 MB body.
3. **Cap `user_text` (#6).** In `BatBotReplyRequest`, `Field(max_length=2000)`. Over the limit
   gives 422 from FastAPI. Show that limit in the SPA's input (`maxlength`). Test it.
4. **Lock the console API to the SPA (#7).**
   - `services/console/app.py:108`: set `allow_origins=["http://127.0.0.1:8091",
     "http://localhost:8091"]`. Do **not** allow the `null` origin.
   - Restrict `allow_methods` to GET and POST, and `allow_headers` to `Content-Type`.
   - Add `TrustedHostMiddleware(allowed_hosts=["127.0.0.1", "localhost"])` against DNS rebinding.
   - `console/app.js:18`: `API_BASE = "http://127.0.0.1:8090"`. This matches the loopback binding
     and avoids Windows' IPv6-first stall on `localhost`.
   - The SPA must now be served through `make console-web` and opened at
     `http://127.0.0.1:8091`. Opening `console/index.html` from disk no longer works. Update the
     comment at app.py:103-107, docs/08, docs/05 and the README run instructions to say so.
   - Tests:
     - a preflight from `http://evil.example` gets no `Access-Control-Allow-Origin`
     - one from `http://127.0.0.1:8091` does
     - a request with `Host: evil.example` gets 400
     - the existing console tests still pass (check their test client's host)
5. **Free finished console sessions (#8).** `SessionRegistry` (`services/console/state.py`)
   - Close and remove a session's httpx client and machine once its finale reaches a terminal
     state. Keep a small record (`state`, `lines`) so `/finale/status` still answers.
   - Also cap live sessions at 20, evicting the oldest finished ones first, then the oldest idle
     ones.
   - Test that the client is closed and status still answers.
6. **Simulator reports undelivered messages (#11).** At `services/simulator/machine.py:571`, read
   the return value of `flush(10)`. If it is above 0, log the count and make `make attack` exit
   nonzero. Count delivery-callback errors too, instead of only printing them. Test with a fake
   producer.
7. **Finale logs what failed (#12).** At `services/console/finale.py:262`, keep the broad catch
   and the degraded script, but add `log.exception(...)` with the session id, so the stack trace
   reaches the console backend's log.
8. **Accepted, no code change:**
   - #9: the finale lock is per process. Document in docs/05 that `make transform` and the
     dashboard can collide with a finale's dbt run, so don't run them during a finale.
   - #13: f-string SQL built only from internal values. Note it in the step 0 decisions block.
9. **Dagster sensor fingerprint (#10).** In `orchestration/definitions.py:_raw_dir_fingerprint`,
   replace `hash()` with `hashlib.sha256` over the sorted (path, size, mtime) entries. Test: same
   directory, same digest across two calls. Run the digest in a subprocess too, which proves it
   doesn't depend on per-process randomization.

## Step 11 - Freshness and future-timestamp checks that docs/02 promises (doc gap #14)

- `transform/models/staging/sources.yml` (wherever the raw sources live): source freshness on
  `received_at`, warn after 1 hour, error after 6 hours, as docs/02 says. Freshness is checked by
  `dbt source freshness`, not `dbt build`. Give it its own `make freshness` target and keep it
  out of `make test`, because a local corpus is usually hours old and would always fail. Say this
  in docs/02.
- `transform/tests/assert_no_future_timestamps.sql`: fail on any `received_at` more than 5
  minutes ahead of the build time. **Not `client_ts`**, which the clock-skew pathology makes
  deliberately future (CLAUDE.md hard constraint).
- Verify on the scratch copy. The committed sample partition must pass from a clean clone.

## Finish

- Update CLAUDE.md CURRENT POSITION: what landed, the pytest count, and that v2 is unmeasured.
- A docs/09 closing entry with each step's result and anything that went differently from this
  plan.

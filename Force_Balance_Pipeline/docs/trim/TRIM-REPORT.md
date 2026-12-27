Repo HEAD: 433b547cf7bc06b1f15c6e24d5d33a38df7dfa40
Scope: full
Tier: T2 (SPEC.md & AGENTS.md)
SPEC version: 1.0
Log: present (docs/ENGINEERING-LOG.md)
Lines: source 19426, tests 29809, ratio 153.4%

# Trim Review Report: Force_Balance_Pipeline

## 1. Summary

**Inputs used:** `SPEC.md` (v1.0), `AGENTS.md`, `README.md`, `docs/KICKOFF/DESIGN.md`, `docs/KICKOFF/PLAN.md`, `docs/KICKOFF/SPEC.audit.md`, `docs/ENGINEERING-LOG.md` (`L-001`–`L-063`), `docs/trim/BASELINE.md`, `docs/trim/TRIM-REPORT-7a271c8.md`, `docs/00`–`docs/09`, `Makefile`, `.gitignore`, `databricks.yml`, `resources/force_pipeline.job.yml`, `resources/rebuild_baseline.job.yml`, `.github/workflows/ci.yml`, `.github/workflows/docs.yml`, `warehouse/dbt/dbt_project.yml`, `warehouse/dbt/profiles.yml.example`, `dashboard/package.json`, `intake/web/package.json`, `edge/requirements.txt`, `serving/requirements.txt`, `warehouse/dbt/requirements.txt`, `agent/eval_results.md`, git log, and tracked source/test files (`git ls-files`).
**Skipped:** `.venv/`, `serving/.venv/`, `warehouse/dbt/.venv/`, `node_modules/`, `dashboard/dist/`, `warehouse/dbt/target/`, `.databricks/`, `__pycache__/`, `logs/`, `probe-desktop-state/`, `dashboard/package-lock.json`, `.env*`, `sensitive-strings.txt`, `docs/KICKOFF/BRAINSTORM.md`.
**Missing tools (TR2):** `vulture`, `knip`, `ts-prune`, `depcheck`, and `ruff` are not installed (not installed per TR2). Evidence comes from Python `ast` import/reference/parameter/nesting scans, JS/JSX export/import/function scans, and regex/grep scans over `git ls-files`.
**Tier:** T2 (shared/public showcase per `SPEC.md` and `AGENTS.md`).
**Pass 1 index:** `78` active R-IDs (`71` must, `7` should), `11` non_goals, `1` later, `9` data_contracts, `11` to_build (all completed in `S-008`–`S-014`), `12` to_delete (all deleted in prior trim and closed in `S-005`–`S-007`), `76` invariants_to_preserve; `3` active DESIGN decisions (`0` SPECULATIVE), `3` completed spikes; `14/14` PLAN slices complete; `63` structured log entries (`58` active `ACTUAL`, `1` accepted `PROPOSAL` `L-034`, `4` open `PROPOSAL`s `L-033`/`L-035`/`L-045`/`L-063`). All `9` declared direct dependencies (`7` runtime, `2` dev) are referenced and used (`0` B8 findings).

### Classification counts

| Classification | Source files / units | Test files / units | Estimated removable lines |
| --- | --- | --- | --- |
| REQUIRED | 139 source files (`17,585` lines) | 127 test files (`28,028` lines) | 0 (`5` clarity refactors `TC-012`–`TC-016`, `~270` lines changed) |
| EVIDENCED | 14 source files (`1,841` lines: 3 README-linked checkpoint SQL + 11 user-kept operator/analysis/checkpoint files from prior `U-001`–`U-005`) | 10 test files (`1,781` lines: `scripts/tests/test_http_path.py` + 9 suites covering README-linked SQL and user-kept tools) | 0 (see Section 3) |
| SUSPECT | 8 code/config findings (`T-026`–`T-033`; `0` remaining `SPEC.md` `to_delete` items) | 6 test findings (`TT-019`–`TT-024`: 2 `ORPHAN`, 3 `COUPLED`, 1 `UNCLEAR`/budget) | `23` source/config lines + `71` direct test lines (`TT-019`–`TT-023`) |
| UNKNOWN | 0 | 0 | 0 |

**Test budget (B12):** `29,809` test lines / `19,426` source lines = `153.4%` (exceeds the `35%` B12 cap by `23,010` lines; rose from `138.4%` at `7a271c8` because prior trim cut `2,349` net source lines while `S-004`–`S-014` added new `R-xxx` acceptance tests). `12` of `137` test files now cite an `R-xxx` ID. Per B12 and `test_budget`, `ACCEPTANCE` tests are not flagged on the ratio alone. Test depth matches T2 (Should items and failure modes are permitted).

## 2. Code findings

Ordered by `lines removed / risk` (Low = 1, Medium = 2, High = 3). Continues after `T-025` from `TRIM-REPORT-7a271c8.md`.

### T-026 Remove unused and redundant boilerplate entries from `.gitignore`

Location: `.gitignore:17-23,28`
What: Three redundant path rules (`serving/.venv/`, `dashboard/node_modules/`, `dashboard/dist/` already covered by `.venv/`, `node_modules/`, `dist/`) and five unused generic tool/build rules (`venv/`, `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`, `build/`).
Rule: B1, B7
Why suspect: Grep over `git ls-files` finds 0 references to `pytest`, `mypy`, `ruff`, root `venv/`, or a `build/` output directory (project uses stdlib `unittest`, `.venv/`, `.demo/venv`, and `dashboard/dist/`). Unanchored `.venv/`, `node_modules/`, and `dist/` on lines 16, 26, and 27 already match the subdirectory copies on lines 17–19.
Created by: `93a6ed71f` (initial scaffold) and `1872` / Phase 7 `.gitignore` additions
Blast radius: `.gitignore` only; all active ignore targets remain matched by `.venv/`, `node_modules/`, and `dist/`.
Risk: Low: Removing duplicates and unused tool patterns does not untrack or expose any project artifact.
Action: delete
If wrongly removed: none (all active local artifacts remain ignored).
Orphan tests: none
Lines: 8

### T-027 Remove dead `POSTGRES_PASSWORD` exports and guard from dbt Make targets and CI/docs workflows

Location: `Makefile:69,77,81`, `.github/workflows/ci.yml:107`, `.github/workflows/docs.yml:41,48,53`
What: Unused dummy `POSTGRES_PASSWORD` exports and static-page password guard left over in `check-dbt`, `docs-dbt`, `ci.yml`'s `dbt` job, and `docs.yml`'s `build` job after the dbt `local` Postgres target was removed.
Rule: B1 (`SPEC.md` `non_goals`: "Whole pipeline on local Postgres"), B5, B7
Why suspect: `T-004` (`L-021`) deleted the `local` Postgres target from `warehouse/dbt/profiles.yml.example`; grep for `POSTGRES_PASSWORD` across `warehouse/dbt/` returns 0 matches.
Created by: `cd0c4dffd`, `920cb06b7`, `f6c580817` (orphaned by `L-021` / `cb00c3d8`)
Blast radius: `scripts/tests/test_ops_invariants.py:98` asserts `"fbp-docs-dummy-password"` appears in `docs.yml` and `Makefile` (must be updated together); update `docs/05-platform-setup.md:776,789` prose mentioning the 4th dummy var.
Risk: Low: `dbt parse` and `dbt docs generate` read only `DATABRICKS_HOST`, `DATABRICKS_HTTP_PATH`, and `DATABRICKS_TOKEN` from `profiles.yml.example`.
Action: delete
If wrongly removed: `R-069` CI dbt/docs jobs (only if `scripts/tests/test_ops_invariants.py:98` is not updated in the same commit).
Orphan tests: `scripts/tests/test_ops_invariants.py:98` (`TT-020`)
Lines: 5

### T-028 Inline pure pass-through ULID wrappers `new_ulid` and `ulid_timestamp_ms` in `intake/intake_core.py`

Location: `intake/intake_core.py:136-142`
What: Two one-line pass-through functions forwarding arguments unchanged to `ulid_codec.encode_ulid` and `ulid_codec.decode_ulid_time`.
Rule: B3
Why suspect: Read in full (`intake/intake_core.py:136-142`): bodies are strictly `return encode_ulid(timestamp_ms, randomness)` and `return decode_ulid_time(ulid)`. Grep shows only 2 production call sites (`intake/intake_core.py:155`, `intake/run_fixtures.py:155`) and 4 test call sites (`intake/tests/_support.py:107`, `intake/tests/test_request.py:195,205,209`).
Created by: `46cd7939c`, `9f300945c` (`L-043`)
Blast radius: Replace calls with `encode_ulid` / `decode_ulid_time` in `intake/intake_core.py:155`, `intake/run_fixtures.py:155`, `intake/tests/_support.py:107`, `intake/tests/test_request.py:195,205,209` (and update comment at `intake/web/tests/ulid_identity_api.test.js:14`).
Risk: Low: Identical signatures and return values.
Action: inline
If wrongly removed: `R-051` / `DC-01` (only if callers are not updated to `encode_ulid` / `decode_ulid_time`).
Orphan tests: none
Lines: 5

### T-029 Remove unused `_CROCKFORD` import alias in `ingest/bridge/bridge.py`

Location: `ingest/bridge/bridge.py:72`
What: Unused import alias `CROCKFORD as _CROCKFORD` retained only for a private-attribute test read.
Rule: B7
Why suspect: Python AST unused-import scan and `git grep _CROCKFORD` find 0 production references across the repository — only `ingest/tests/test_batching.py:52` (`bridge._CROCKFORD.index(c)`). Already logged as open proposal `L-045`.
Created by: `9f300945c` (`L-043`, tracked in `L-045`)
Blast radius: Update `ingest/tests/test_batching.py:50-53` to use `ulid_codec.decode_ulid_time` or `ulid_codec.CROCKFORD` (`TT-019`).
Risk: Low: Zero production callers.
Action: delete
If wrongly removed: none (`R-018` landing filename ULID encoding uses `encode_ulid`).
Orphan tests: `ingest/tests/test_batching.py:50-53` (`TT-019`)
Lines: 1

### T-030 Remove unused `CallBudget` re-export in `agent/loop.py`

Location: `agent/loop.py:10`
What: Dead `CallBudget` re-export (`# noqa: F401 (re-exported)`) imported from `agent.loop` by zero files.
Rule: B7
Why suspect: Python AST unused-import scan and grep for `from agent.loop` / `loop.CallBudget` find 0 references to `agent.loop.CallBudget` in source or tests; every caller (`agent/eval.py`, `agent/run.py`, and all 4 agent test files) imports `CallBudget` directly from `agent.budget`.
Created by: `cdf3ac39c`
Blast radius: None (`agent/loop.py:10` keeps `from agent.budget import BudgetExhausted`).
Risk: Low: Zero callers in source or tests.
Action: delete
If wrongly removed: none (`R-044` call budgets come from `agent.budget`).
Orphan tests: none
Lines: 1

### T-031 Remove four unused parameters from `edge/mqtt_check.py:delivered()`

Location: `edge/mqtt_check.py:100,153-162`
What: `delivered(mqtt, host, port, timeout, listener, topic, sender, payload, wait)` accepts four unused arguments (`mqtt`, `host`, `port`, `timeout`) passed at all 5 internal call sites.
Rule: B7
Why suspect: Python AST unused-parameter scan and inspection of `edge/mqtt_check.py:100-106` confirm `mqtt`, `host`, `port`, and `timeout` are never read; grep finds 0 callers outside lines `153–162` of the same file.
Created by: `1550bd485`
Blast radius: Signature and 5 internal call sites in `edge/mqtt_check.py:100,153-162` (no test calls `delivered()` directly).
Risk: Low: File-local helper with zero external callers.
Action: simplify
If wrongly removed: none (`edge/mqtt_check.py` is an EVIDENCED operator check kept per user decision `U-001`).
Orphan tests: none
Lines: 1

### T-032 Remove unused `now` parameter from `edge/probe/runtime.py:_process_acks()`

Location: `edge/probe/runtime.py:78,112`
What: Dead `now` parameter on private method `_process_acks(self, now)` left over after `T-008` (`L-008`) removed `self.trace`.
Rule: B7
Why suspect: Python AST unused-parameter scan and inspection of `edge/probe/runtime.py:112-118` confirm `now` is never read; grep finds only one call site (`edge/probe/runtime.py:78`) and zero test callers.
Created by: `1550bd485` (became unused in `6fbf7bc9` / `L-008`)
Blast radius: Single internal call site at `edge/probe/runtime.py:78`.
Risk: Low: Private method with one internal caller.
Action: simplify
If wrongly removed: none (`R-003` PUBACK deletion is unchanged).
Orphan tests: none
Lines: 1

### T-033 Remove unused `day` parameter from `intake/intake_server.py:_assess_and_publish()`

Location: `intake/intake_server.py:245,249`
What: Dead `day` parameter on private method `_assess_and_publish(self, body, request, now, day)`.
Rule: B7
Why suspect: Python AST unused-parameter scan and inspection of `intake/intake_server.py:249-280` confirm `day` is never read inside the method; grep finds only one call site (`intake/intake_server.py:245`) and zero test callers.
Created by: `106f76ea4`
Blast radius: Single internal call site at `intake/intake_server.py:245`.
Risk: Low: Private method with one internal caller.
Action: simplify
If wrongly removed: none (`R-050`/`R-052` cap accounting uses `day` in `handle_report`).
Orphan tests: none
Lines: 1

## 3. Promotion candidates

All six `EVIDENCED` groups remain outside `SPEC.md` v1.0; recommend promoting via `/clean-code-req-chat` rather than deleting:

- **README-linked outage proof queries (`ingest/phase3_checkpoint.sql`, `ingest/phase4_checkpoint.sql`, `ingest/phase8_outage_check.sql` — `413` lines):** Linked directly from `README.md` as portfolio evidence for outage-survival claims, with tests in `ingest/tests/test_phase{3,4}_checkpoint.py` and `test_phase8_outage_check.py`.
- **Single outbound HTTP/TLS path guard (`scripts/tests/test_http_path.py` — `80` lines):** Enforces `ingest/bridge/files_api.py` routing (User-Agent + `VERIFY_X509_PARTIAL_CHAIN`; after `L-004`/`L-044` only `scripts/fetch_swapi.py` remains exempted). `R-067` states only the User-Agent half; promote the TLS/single-path invariant into `R-067`.
- **Live-start operator verification tools (`edge/mqtt_check.py`, `ingest/workspace_check.py`, `intake/acl_check.py` — `439` source lines; kept per user decision 2026-12-26 on `U-001`/`U-002`):** Now referenced directly in `docs/09-live-runbook.md` Steps 2 and 4; promote under `R-077`.
- **Intake prompt fixture runner (`intake/run_fixtures.py` — `354` source lines; kept per user decision 2026-12-26 on `U-002`):** Runs Gemini prompt fixtures for web intake; promote alongside `R-046`/`R-049`.
- **Threshold-tuning provenance (`edge/analyze_thresholds.py`, `edge/forcesim/thresholds.py` — `191` source lines; kept per user decision 2026-12-26 on `U-003`):** Reproduces doc 03's `4.0` / `5.75` threshold derivation.
- **Historical checkpoint & quota-watch SQL (`ingest/phase2_checkpoint.sql`, `phase5_checkpoint.sql`, `phase6_checkpoint.sql`, `phase7_checkpoint.sql`, `job1_quota_watch.sql` — `444` source lines; kept per user decision 2026-12-26 on `U-005`):** Cited by docs 03/05/07 and phase results.

## 4. Doc drift

All 11 `SPEC.md` `<to_build>` items (`R-046`, `R-068`, `R-077`–`R-085`) are built at HEAD `433b547c`. Six residual doc/comment mismatches remain:

- **`docs/05-platform-setup.md:379-394` (`R-080`, `SPEC.md` `non_goals`):** Still prints the deleted `local` (`type: postgres`) dbt target in the `profiles.yml` block and claims *"The `local` target is what makes `make demo` work."* Contradicts `warehouse/dbt/profiles.yml.example` (`L-021`), `docs/05-platform-setup.md:475,1921`, and `SPEC.md` `non_goals`.
- **`docs/05-platform-setup.md:185` (`R-080`, `L-033`):** Still tells operators to confirm landed files with `ingest/verify_landing.py`, deleted in `T-023` (`L-019`).
- **`docs/07-implementation-plan.md:284,292` (`R-046`, logged in `L-063`):** Still states `R-046` is open at `23 of 24 passed, 1 flaky`, whereas `S-014` (`L-062`) recorded `24 of 24 passed, 0 flaky, 0 failed` in `agent/eval_results.md`.
- **`README.md:144-151` (`R-080`, logged in `L-063`):** Test-count table still reflects `S-009` (`2,400` total, `1 skipped`: `agent` 579, `edge` 546 (1 skipped), `ingest` 354, `serving` 235, `dashboard` 48) rather than HEAD (`2,415` total, `0 skipped`: `agent` 584, `edge` 548, `ingest` 355, `serving` 238, `dashboard` 52).
- **`Makefile:61` and `docs/05-platform-setup.md:776,789`:** `Makefile:61` comment cites `47` dashboard tests (now `52`); `docs/05-platform-setup.md:776,789` still lists `POSTGRES_PASSWORD` / `fbp-docs-dummy-password` among dbt dummy vars (align with `T-027`).
- **Stale code comments (`R-080`):** `agent/jobs.py:2` still references deleted `serving.jobs` (`T-012` / `L-023`); `agent/budget.py:3` still names deleted constant `MAX_MODEL_CALLS_PER_RUN` (`T-016` / `L-013`).

## 5. Test findings

Continues after `TT-018` from `TRIM-REPORT-7a271c8.md`.

### TT-019 Orphan/coupled private `_CROCKFORD` read in `ingest/tests/test_batching.py`

Location: `ingest/tests/test_batching.py:50-53`
Class: ORPHAN
Rule: B10, B11
Tied to: T-029
Action: rewrite to test behavior
Lines: 3

### TT-020 Orphan `fbp-docs-dummy-password` assertion in `scripts/tests/test_ops_invariants.py`

Location: `scripts/tests/test_ops_invariants.py:98`
Class: ORPHAN
Rule: B11
Tied to: T-027
Action: delete with its code
Lines: 1

### TT-021 Coupled internal-wiring mock tests in `serving/tests/test_deploy.py` (`OneHttpPath`)

Location: `serving/tests/test_deploy.py:146-166`
Class: COUPLED
Rule: B10, B12
Tied to: none
Action: rewrite to test behavior
Lines: 21

### TT-022 Coupled internal-wiring mock tests in `serving/tests/test_logrotate.py` and `serving/tests/test_publish.py`

Location: `serving/tests/test_logrotate.py:76-82`, `serving/tests/test_publish.py:239-247,355-360,379-386`
Class: COUPLED
Rule: B10, B12
Tied to: none
Action: rewrite to test behavior
Lines: 28

### TT-023 Coupled internal-dispatch mock tests in `edge/tests/test_probe_main.py` and `serving/tests/test_pull.py`

Location: `edge/tests/test_probe_main.py:143-154`, `serving/tests/test_pull.py:263-270,331-334`
Class: COUPLED
Rule: B10, B12
Tied to: none
Action: rewrite to test behavior
Lines: 18

### TT-024 Pre-SPEC test files missing R-ID naming and B12 test-budget overrun (`153.4%` vs `35%`)

Location: `agent/tests/`, `edge/tests/`, `ingest/tests/`, `intake/tests/`, `intake/web/tests/`, `serving/tests/`, `dashboard/tests/`, `scripts/tests/`, `infra/desktop/*.Tests.ps1`, `warehouse/dbt/tests/` (`125` of `137` test files without an R-ID; `29,809` total test lines)
Class: UNCLEAR
Rule: B11, B12
Tied to: none
Action: rewrite to test behavior
Lines: 0

*(Note on `TT-024`: `12` of `137` test files now name an `R-xxx` ID (`S-004`–`S-014`); the remaining `125` predate `SPEC.md` v1.0. Ratio is `153.4%` (`29,809 / 19,426`), `23,010` lines above the `35%` B12 cap, up from `138.4%` after prior trim removed `2,349` net source lines. Per B12 and `test_budget`, `ACCEPTANCE` tests are not flagged for deletion on the ratio alone; test depth matches T2.)*

## 6. Clarity findings

REQUIRED and EVIDENCED code only. Continues after `TC-011` from `TRIM-REPORT-7a271c8.md`.

### TC-012 Split `serving/fixtures.py:build()`

Location: `serving/fixtures.py:84-214`
Rule: CL2, CL3
What: `build()` spans 131 lines (over 3x the ~40-line CL3 ceiling), assembling dimensions, baselines, 72h readings/probes, disturbances, deployments, rejects, and source-health snapshots in one function.
Serves: R-064
Action: split
Risk: Low: Pure deterministic fixture generator fully covered by `serving/tests/test_fixtures.py`.
Lines: 70

### TC-013 Split `edge/forcesim/backfill.py:report()`

Location: `edge/forcesim/backfill.py:343-434`
Rule: CL2, CL3
What: `report()` spans 92 lines, combining emergency hold summaries, riser trend metrics, ambient noise/episode statistics, and outage gap reporting in one method.
Serves: R-013
Action: split
Risk: Low: Pure summary builder covered by `edge/tests/test_backfill.py`.
Lines: 55

### TC-014 Flatten `serving/statements.py:_scrub()`

Location: `serving/statements.py:41-71`
Rule: CL3
What: `_scrub()` reaches nesting depth 5 inside its quote-scanning loop, making SQL comment and string-literal stripping harder to audit at the read-only guard boundary.
Serves: R-058
Action: flatten
Risk: Medium: Security-relevant read-only SQL guard; preserve exact `'`, `"`, and `` ` `` escaping covered by `serving/tests/test_statements.py`.
Lines: 20

### TC-015 Split `agent/run.py:run_guarded()`

Location: `agent/run.py:352-413`
Rule: CL2, CL3
What: `run_guarded()` spans 62 lines across lock retry acquisition, debounce check, quota window skip, Job 1 wait, poll gate, cycle execution, and S4 ping dispatch.
Serves: R-039, R-047
Action: split
Risk: Medium: Production agent cycle guard; preserve lock teardown, debounce, and S4 `/fail` ping behavior verified in `agent/tests/test_run.py`.
Lines: 40

### TC-016 Split oversized EVIDENCED operator and fixture CLI functions

Location: `ingest/workspace_check.py:71-151` (`run_checks`, 81 lines), `intake/run_fixtures.py:288-350` (`main`, 63 lines), `intake/acl_check.py:30-86` (`main`, 57 lines, depth 4), `edge/mqtt_check.py:109-166` (`run`, 58 lines)
Rule: CL2, CL3
What: Four EVIDENCED CLI runners span 57–81 lines (with `acl_check.py:main` at depth 4), combining credential/argument checks, step execution, and summary formatting inline.
Serves: R-077
Action: split
Risk: Low: Offline-tested operator and fixture utilities with full unit coverage.
Lines: 85

## 7. Log entries that failed TR4 and SPECULATIVE decisions

- **Structured log (`docs/ENGINEERING-LOG.md`, `L-001`–`L-063`):**
  - `58` non-PROPOSAL entries (`L-001`–`L-032`, `L-036`–`L-044`, `L-046`–`L-062`) all have `Status: active`, `Basis: ACTUAL`, and verified commit/file/test evidence (`0` failed TR4).
  - **`L-034` (`PROPOSAL`, `Status: accepted`, `Basis: ACTUAL`):** Fails TR4/L9 citation completeness because its own `Evidence` field lists only the failed test names and omits the user's approval instruction and date. The resulting changes (`L-036` / `aa0dc843` and `L-037` / `b1bad448`, deleting `upload_tree` and 6 unused imports) independently cite `user-approved Option A (2026-12-26)` and trace to `SPEC.md` `<to_delete>` / `B7`, so no unjustified code was produced.
  - **`L-033`, `L-035`, `L-045`, `L-063` (`PROPOSAL`, `Status: open`, `Basis: ACTUAL`):** Open proposals justify nothing (as expected). Status note: `L-033` was mostly resolved in `S-009` (`L-056`) except `docs/05-platform-setup.md:185`; `L-035`'s serving half was fixed in `L-049`; `L-045` is now tracked as `T-029`/`TT-019`; `L-063` is tracked in Section 4.
- **DESIGN decisions (`D-001`–`D-003`):** `0` SPECULATIVE decisions (all trace to active R-IDs).
- **Pre-standard narrative log (`docs/ENGINEERING-LOG.md:1-3124`, Phases 0–8):** Predates `engineering-log-standard 2` and was not counted as standalone TR4 justification without an active `SPEC.md` R-ID.

## 8. UNKNOWN items

None. Every unit traces to an active `SPEC.md` R-ID, a verified `L-xxx` entry / dated user decision (`U-001`–`U-005`), or a proven `SUSPECT` finding (`T-026`–`T-033`).

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-26">
  <check n="1" result="pass">Every T-026..T-033, TT-019..TT-024, and TC-012..TC-016 entry includes all required fields, continues IDs after T-025/TT-018/TC-011, and names a baseline, tier, or readability rule.</check>
  <check n="2" result="pass">Every SUSPECT finding cites exact AST/grep scan output and commit or L-xxx provenance.</check>
  <check n="3" result="pass">No unit was classified REQUIRED solely because it exists or has tests; all 14 EVIDENCED source files rely on README/commit proof or user decisions on U-001..U-005.</check>
  <check n="4" result="pass">Every ORPHAN test finding (TT-019, TT-020) is listed under the Orphan tests field of its tied T-xxx code finding (T-029, T-027).</check>
  <check n="5" result="pass">Test ratio computed (29,809 / 19,426 = 153.4% vs 35% B12 cap), checked against T2 depth, and no ACCEPTANCE test is flagged for deletion on ratio alone.</check>
  <check n="6" result="pass">git status confirms only Force_Balance_Pipeline/docs/trim/TRIM-REPORT.md and TRIM-REPORT-7a271c8.md changed; no source, test, or build files were modified.</check>
  <summary>Post-build full read-only trim review at HEAD 433b547c against SPEC v1.0 (T2) after prior trim (L-004..L-045) and all 14 PLAN slices (S-001..S-014, L-046..L-062). All 12 SPEC to_delete items are gone and all 11 to_build items are built. Found 8 small SUSPECT items (T-026..T-033, 23 removable lines: unused .gitignore boilerplate, dead dbt POSTGRES_PASSWORD exports/guard, 2 pass-through ULID wrappers, 2 dead imports/re-exports, and 3 unused parameters), 6 test findings (TT-019..TT-024: 2 orphan assertions, 3 internal-mock coupling groups, plus 153.4% test ratio and 125/137 pre-SPEC test files without R-IDs), 5 clarity findings (TC-012..TC-016), 6 residual doc-drift items (including the deleted dbt local target still in docs/05-platform-setup.md), and 1 TR4/L9 citation gap on L-034. Zero UNKNOWN items.</summary>
</gate_report>

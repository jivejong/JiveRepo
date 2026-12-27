Repo HEAD: 3d4e0921b221fcf240a604cd28f441ca72b58a97
Tier: T2
SPEC version: 1.0
Open items: 19 (5 proposals, 1 log hygiene note, 6 promotion candidates, 5 doc-drift items, 2 questions), merged and split into 17 FU entries
Dispositions: hygiene 3, spec 7, doc 4, cleanup 2, small_fix 1, route_to_2a 0

# Follow-up plan: Force_Balance_Pipeline

## 1. Summary

| Type | hygiene | spec | doc | cleanup | small_fix | route_to_2a | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PROPOSAL | 2 | 0 | 0 | 0 | 1 | 0 | 3 |
| PROMOTE | 0 | 6 | 0 | 0 | 0 | 0 | 6 |
| DOC_DRIFT | 0 | 0 | 4 | 2 | 0 | 0 | 6 |
| QUESTION | 1 | 1 | 0 | 0 | 0 | 0 | 2 |

- Estimated lines changed: about 150 (SPEC.md 105, docs 35, comments 7, source 3), excluding log and close-out records.
- SPEC version bump: 1.0 to 1.1 if any of FU-004 to FU-010 or FU-017 is approved. Make one bump for all approved items: set `version="1.1"` on line 1, and add one `<entry version="1.1" ...>` to `<change_log>` that names the approved R-IDs and FU-IDs. Add each new R-ID (R-086 to R-089) to `<invariants_to_preserve>`.
- `docs/ENGINEERING-LOG.md` (hyphen) is the project's log, per the SPEC.md constraint. The execute stage must not create `docs/ENGINEERING_LOG.md`.

How the 19 open items map to FU entries:

| CLOSE-OUT.md open item | FU |
| --- | --- |
| L-033; drift 2 | FU-011 |
| L-034 log hygiene note | FU-002 |
| L-035 | FU-017 |
| L-045 | FU-001 |
| L-063; drift 3 | FU-012 |
| L-075; drift 1, 4, 5 | FU-013, FU-014, FU-015, FU-016 |
| Promotion candidates 1 to 6 | FU-005, FU-006, FU-007, FU-008, FU-009, FU-010 |
| Questions 1 and 2 | FU-003, FU-004 |

L-075 can be set to accepted only when FU-013 to FU-016 are all approved. If only some are, it stays open with the remainder.

## 2. Follow-up items

### FU-001 Close the `_CROCKFORD` proposal

Source: L-045
Type: PROPOSAL
Disposition: hygiene
What: The proposal asks for `test_batching.py` to stop reading `bridge._CROCKFORD` and for the alias to be deleted.
Current state: Already satisfied by commit `5ec8edb4` (L-066, T-029/TT-019). `git grep _CROCKFORD` finds no match outside the log, the trim and kickoff records and CLOSE-OUT.md.
Recommended action: close (set L-045 Status to accepted, citing the user's instruction)
Proposed SPEC change: none
Target files: docs/ENGINEERING-LOG.md, docs/CLOSE-OUT.md
Risk: Low: a status line only
Lines: 1

### FU-002 Close the L-034 citation note

Source: CLOSE-OUT.md log hygiene note on L-034
Type: PROPOSAL
Disposition: hygiene
What: L-034 is accepted, but its Evidence field does not cite the user's dated instruction.
Current state: L-034 is `Status: accepted` with no instruction cited. L-036 and L-037 both trace to L-034 and record "user-approved Option A (2026-12-26)", so the approval is on record. Rule L1 forbids editing any field of a past entry except Status.
Recommended action: close (record that L-036 and L-037 carry the citation; leave L-034 as it is)
Proposed SPEC change: none
Target files: docs/CLOSE-OUT.md
Risk: Low: no log entry is changed
Lines: 1

### FU-003 Databricks token and bridge OAuth secret status

Source: CLOSE-OUT.md unanswered question 1; SPEC.md:924
Type: QUESTION
Disposition: hygiene
What: Has the Databricks token been rotated, and is the bridge's OAuth secret still valid?
Current state: Token: not working. `logs/serve.log` records HTTP 403 from the Jobs API as late as 2026-12-27T00:12:02Z, and `.env.agent` and `.env.serving` were last modified on 2026-10-14 and 2026-10-20. OAuth secret: not proven, but `.env.bridge` was last modified on 2026-10-11 and the documented expiry (2026-12-25 13:59Z) has passed, so it has probably lapsed. Only file dates and log lines were read, no env file content. `docs/09-live-runbook.md` Steps 1 and 2 already block a live start until both are fixed.
Recommended action: answer (record the status above in CLOSE-OUT.md; keep the rotation as an operator task for the next live start)
Proposed SPEC change: none (the SPEC.md question stays open until the rotation is done)
Target files: docs/CLOSE-OUT.md
Risk: Low: a record only
Lines: 2

### FU-004 Answer the Gemini http_400 question in SPEC.md

Source: CLOSE-OUT.md unanswered question 2; SPEC.md:925
Type: QUESTION
Disposition: spec
What: SPEC.md still asks what caused the permanent http_400 errors on 2026-12-22 and 2026-12-23.
Current state: The cause is known: `.env.agent` and `.env.intake` share an invalid API key (SP-003 in docs/KICKOFF/DESIGN.md; L-048). The rotation is still outstanding: both files were last modified before those errors (2026-10-14 and 2026-10-11). `docs/09-live-runbook.md` Step 3 checks both keys.
Recommended action: answer (replace the question with the outstanding operator action)
Proposed SPEC change: in `<open_questions>`, replace the second question with:
`<question blocks="nothing">Has the Gemini key in .env.agent and .env.intake been replaced? SP-003 found that an invalid key caused the http_400 errors of 2026-12-22 and 2026-12-23. Resolve at the next live start (R-077).</question>`
Target files: SPEC.md, docs/CLOSE-OUT.md
Risk: Low: no behavior is changed
Lines: 2

### FU-005 Promote the outage proof queries

Source: CLOSE-OUT.md promotion candidate 1
Type: PROMOTE
Disposition: spec
What: The three SQL files that back the README's outage claims have no requirement.
Current state: `ingest/phase3_checkpoint.sql`, `ingest/phase4_checkpoint.sql` and `ingest/phase8_outage_check.sql` exist and are linked from the README's "Outage survival" section. `ingest/tests/test_phase3_checkpoint.py`, `test_phase4_checkpoint.py` and `test_phase8_outage_check.py` cover them. SPEC.md names none of them.
Recommended action: promote to SPEC
Proposed SPEC change: add after R-085:
```xml
<requirement id="R-086" priority="must" source="user: FU-005" origin="code" status="active">
  <title>Outage proof queries</title>
  <statement>The repository MUST keep read-only queries that reproduce the README's outage evidence.</statement>
  <verification>
    <criterion>Given the Phase 3, Phase 4 and Phase 8 outage query files, when their statements are read, then every one is read-only and no file holds a credential or a workspace host.</criterion>
    <criterion>Given the Phase 3 and Phase 8 files, when their queries are read, then they check for missing scans and for duplicate event ids.</criterion>
    <criterion>Given query p4-8 in the Phase 4 file, when it is read, then it checks that a replay left no duplicate event_id.</criterion>
  </verification>
  <evidence kind="code" ref="ingest/phase3_checkpoint.sql"/>
  <evidence kind="code" ref="ingest/phase4_checkpoint.sql"/>
  <evidence kind="code" ref="ingest/phase8_outage_check.sql"/>
  <evidence kind="test" ref="ingest/tests/test_phase3_checkpoint.py:ClaimTests"/>
  <evidence kind="test" ref="ingest/tests/test_phase4_checkpoint.py:ClaimTests"/>
  <evidence kind="test" ref="ingest/tests/test_phase8_outage_check.py:ClaimTests"/>
</requirement>
```
Target files: SPEC.md
Risk: Low: existing tests already check every criterion
Lines: 19

### FU-006 Add the single HTTP path and TLS context to R-067

Source: CLOSE-OUT.md promotion candidate 2
Type: PROMOTE
Disposition: spec
What: R-067 covers the User-Agent only, but the code also enforces one outbound HTTP path with one TLS context.
Current state: `scripts/tests/test_http_path.py` fails if any scanned module except `ingest/bridge/files_api.py` names `urlopen`; its one exception is `scripts/fetch_swapi.py`. `ingest/tests/test_files_api.py:SslContextTests` checks the TLS context. SPEC.md:686-696 states only the User-Agent half.
Recommended action: promote to SPEC
Proposed SPEC change: amend R-067. Change the title to "One identified outbound path" and the statement to: "Files API, monitoring, agent and intake requests MUST carry the project User-Agent, and runtime HTTP requests MUST go through ingest/bridge/files_api.py with its TLS context." Keep the existing criterion and evidence, and add:
```xml
<criterion>Given the Python sources outside tests, when they are scanned, then only ingest/bridge/files_api.py names urlopen, except the standalone setup script scripts/fetch_swapi.py.</criterion>
<criterion>Given the project TLS context, when it is built, then partial chains are accepted, and certificate and hostname verification stay on.</criterion>
<evidence kind="test" ref="scripts/tests/test_http_path.py:HttpPath"/>
<evidence kind="test" ref="ingest/tests/test_files_api.py:SslContextTests"/>
```
Target files: SPEC.md
Risk: Low: existing tests already check both criteria
Lines: 6

### FU-007 Promote the live-start check tools

Source: CLOSE-OUT.md promotion candidate 3
Type: PROMOTE
Disposition: spec
What: The runbook relies on three check tools that have no requirement.
Current state: `ingest/workspace_check.py` is required by `docs/09-live-runbook.md` Step 2; `edge/mqtt_check.py` and `intake/acl_check.py` are optional checks in Step 4. All three have tests. SPEC.md names none of them. CLOSE-OUT.md suggests R-077, but R-077 covers the written procedure only, so a separate R-ID is cleaner.
Recommended action: promote to SPEC
Proposed SPEC change: add after R-086:
```xml
<requirement id="R-087" priority="must" source="user: FU-007" origin="code" status="active">
  <title>Live-start check tools</title>
  <statement>The credential and broker check tools MUST exit non-zero when a check fails, and MUST NOT print a secret.</statement>
  <verification>
    <criterion>Given the bridge's credential, when workspace_check.py runs, then it fails if the token exchange, the test upload or its cleanup fails, or if the checkpoints volume is readable.</criterion>
    <criterion>Given a broker that accepts an anonymous client, or an ACL that is too wide, when mqtt_check.py runs, then it fails.</criterion>
    <criterion>Given an ACL that lets web-intake publish outside its own topic, when acl_check.py runs, then it fails.</criterion>
    <criterion>Given any run of the three tools, when the output is read, then it holds no password, token or client secret.</criterion>
  </verification>
  <evidence kind="code" ref="ingest/workspace_check.py"/>
  <evidence kind="code" ref="edge/mqtt_check.py"/>
  <evidence kind="code" ref="intake/acl_check.py"/>
  <evidence kind="doc" ref="docs/09-live-runbook.md"/>
  <evidence kind="test" ref="ingest/tests/test_workspace_check.py"/>
  <evidence kind="test" ref="edge/tests/test_probe_tools.py:MqttCheckTests"/>
  <evidence kind="test" ref="intake/tests/test_acl_check.py:AclCheckTests"/>
</requirement>
```
Target files: SPEC.md
Risk: Low: existing tests already check every criterion
Lines: 21

### FU-008 Promote the intake fixture runner

Source: CLOSE-OUT.md promotion candidate 4
Type: PROMOTE
Disposition: spec
What: The manual runner that evaluates the intake model has no requirement.
Current state: `intake/run_fixtures.py` exists, is documented at `docs/04-edge-simulators.md:413` and in `intake/fixtures/README.md`, and is tested by `intake/tests/test_runner.py`. SPEC.md does not name it.
Recommended action: promote to SPEC
Proposed SPEC change: add after R-087:
```xml
<requirement id="R-088" priority="should" source="user: FU-008" origin="code" status="active">
  <title>Intake model evaluation</title>
  <statement>The intake fixture runner SHOULD score the live intake model against the committed fixtures, on explicit request only.</statement>
  <verification>
    <criterion>Given no --live flag, when the runner starts, then it makes no model call and writes nothing.</criterion>
    <criterion>Given --live, when a fixture misses its expected outcome, then the runner exits 1.</criterion>
    <criterion>Given a completed live run, when it ends, then one record is appended to intake/eval_results.md without the key or the submitted text.</criterion>
  </verification>
  <evidence kind="code" ref="intake/run_fixtures.py"/>
  <evidence kind="doc" ref="docs/04-edge-simulators.md:413"/>
  <evidence kind="test" ref="intake/tests/test_runner.py:MainTests"/>
</requirement>
```
Target files: SPEC.md
Risk: Low: existing tests already check every criterion
Lines: 13

### FU-009 Promote the threshold analysis

Source: CLOSE-OUT.md promotion candidate 5
Type: PROMOTE
Disposition: spec
What: The analysis behind the 4.0 and 5.75 thresholds has no requirement.
Current state: `edge/analyze_thresholds.py` and `edge/forcesim/thresholds.py` exist. `docs/03-data-model.md:304` says that retuning requires rerunning the analysis. `edge/tests/test_thresholds.py` covers both files. SPEC.md does not name them.
Recommended action: promote to SPEC
Proposed SPEC change: add after R-088:
```xml
<requirement id="R-089" priority="should" source="user: FU-009" origin="code" status="active">
  <title>Threshold analysis</title>
  <statement>The threshold analysis SHOULD reproduce the noise and detection counts behind the anomaly and emergency thresholds.</statement>
  <verification>
    <criterion>Given a backfill run, when the analysis runs, then its rows at the current anomaly and emergency thresholds match the backfill report.</criterion>
    <criterion>Given a rising threshold, when the tables are read, then the noise and detection counts never increase.</criterion>
    <criterion>Given --out, when the tool runs, then it prints the tables and writes the same tables to that file.</criterion>
  </verification>
  <evidence kind="code" ref="edge/analyze_thresholds.py"/>
  <evidence kind="code" ref="edge/forcesim/thresholds.py"/>
  <evidence kind="doc" ref="docs/03-data-model.md:304"/>
  <evidence kind="test" ref="edge/tests/test_thresholds.py"/>
</requirement>
```
Target files: SPEC.md
Risk: Low: existing tests already check every criterion
Lines: 14

### FU-010 Record the historical SQL as kept evidence

Source: CLOSE-OUT.md promotion candidate 6
Type: PROMOTE
Disposition: spec
What: Five historical SQL files are kept by the user's decision, but SPEC.md does not say so.
Current state: `ingest/phase2_checkpoint.sql`, `phase5_checkpoint.sql`, `phase6_checkpoint.sql`, `phase7_checkpoint.sql` and `job1_quota_watch.sql` exist and are cited by docs 03, 05 and 07 or the phase results. Only the Phase 7 file has its own test file. A requirement at T2 would need new tests for one-time evidence, so a constraint fits better.
Recommended action: promote to SPEC (as a constraint, not a requirement)
Proposed SPEC change: in `<constraints>`, after the "user runs every git command" constraint, add:
`<constraint basis="given" area="working">Keep ingest/phase2_checkpoint.sql, phase5_checkpoint.sql, phase6_checkpoint.sql, phase7_checkpoint.sql and job1_quota_watch.sql as historical evidence (user decision, 2026-12-26). They are run by hand and are not dead code.</constraint>`
Target files: SPEC.md
Risk: Low: no behavior and no new test obligation
Lines: 1

### FU-011 Replace the deleted landing check in doc 05

Source: L-033; CLOSE-OUT.md drift item 2
Type: DOC_DRIFT
Disposition: doc
What: Doc 05 tells the operator to confirm landed files with a deleted script.
Current state: `docs/05-platform-setup.md:185-186` still names `ingest/verify_landing.py`. The other locations in L-033 are fixed. The remaining mentions of deleted scripts are accurate history (`docs/05-platform-setup.md:727`, `docs/PHASE2-RESULTS.md`) or a test that forbids the old text.
Recommended action: fix doc (replace the parenthesis with "(`logs\bridge.log` shows a `bridge: landed ...` line for each file)"), then set L-033 to accepted
Proposed SPEC change: none
Target files: docs/05-platform-setup.md, docs/ENGINEERING-LOG.md
Risk: Low: one sentence
Lines: 3

### FU-012 Update the R-046 status in doc 07

Source: L-063; CLOSE-OUT.md drift item 3
Type: DOC_DRIFT
Disposition: doc
What: Doc 07 says that R-046 is still open.
Current state: `docs/07-implementation-plan.md:284,292` still says 23 passed, 1 flaky and open. `agent/eval_results.md:72` records 24 of 24 passed, 0 flaky, 0 failed (L-062). The README half of L-063 is done: its table adds up to 2,415.
Recommended action: fix doc. Line 284: keep the 2026-10-14 result as history and add that 24 of 24 passed with 0 flaky on 2026-12-26. Line 292: change the status to say that both checks passed, the fixture suite on 2026-12-26. Then set L-063 to accepted.
Proposed SPEC change: none
Target files: docs/07-implementation-plan.md, docs/ENGINEERING-LOG.md
Risk: Low: two sentences; result counts change (question 2)
Lines: 5

### FU-013 Remove the deleted `local` dbt target from doc 05

Source: L-075; CLOSE-OUT.md drift item 1
Type: DOC_DRIFT
Disposition: doc
What: Doc 05 still shows a Postgres dbt target that no longer exists.
Current state: `docs/05-platform-setup.md:379-388` has the `local` block, line 391 says that it makes `make demo` work, and lines 393-394 describe its password. This contradicts `warehouse/dbt/profiles.yml.example` (dev and prod only), line 475 of the same document, and the SPEC.md non-goals.
Recommended action: fix doc (delete the `local` block, the sentence on line 391 and the paragraph on lines 393-394)
Proposed SPEC change: none
Target files: docs/05-platform-setup.md, docs/ENGINEERING-LOG.md
Risk: Low: deletes about 14 lines and shifts later line numbers; the doc 05 line references in SPEC.md were already out of date before this change
Lines: 16

### FU-014 Correct the dbt dummy variables in doc 05

Source: L-075; CLOSE-OUT.md drift item 4 (doc 05 part)
Type: DOC_DRIFT
Disposition: doc
What: Doc 05 lists a dummy Postgres password that the dbt targets no longer set.
Current state: `docs/05-platform-setup.md:776` says that `check-dbt` exports `POSTGRES_PASSWORD`, and line 789 says that the docs guard checks four values including `fbp-docs-dummy-password`. The Makefile exports only the three Databricks variables, and `.github/workflows/docs.yml:52` checks three values.
Recommended action: fix doc (line 776: drop `POSTGRES_PASSWORD`; line 789: "four" becomes "three", drop `fbp-docs-dummy-password`, and say that only the token is distinctive on purpose)
Proposed SPEC change: none
Target files: docs/05-platform-setup.md, docs/ENGINEERING-LOG.md
Risk: Low: two sentences; a count changes (question 2)
Lines: 4

### FU-015 Correct the dashboard test counts in the Makefile comment

Source: L-075; CLOSE-OUT.md drift item 4 (Makefile part)
Type: DOC_DRIFT
Disposition: cleanup
What: The Makefile comment gives wrong counts for the tests that are skipped without a build.
Current state: `Makefile:60-61` says "3 of the 47 tests". The suite has 52 tests. Five of them need `dist/`: 3 in `guards.test.js` ("built page") and 2 in `bundle.test.js` ("built bundle"). CLOSE-OUT.md caught the 47 but not the 3.
Recommended action: cleanup (say that the "built page" and "built bundle" tests are silently skipped, and give no counts, so that the comment cannot go stale again)
Proposed SPEC change: none
Target files: Makefile, docs/ENGINEERING-LOG.md
Risk: Low: a comment only
Lines: 2

### FU-016 Correct two stale agent docstrings

Source: L-075; CLOSE-OUT.md drift item 5
Type: DOC_DRIFT
Disposition: cleanup
What: Two module docstrings name code that was deleted.
Current state: `agent/jobs.py:2` names `serving.jobs`, but `serving/publish.py:22` now imports `agent.jobs` directly. `agent/budget.py:3` names `MAX_MODEL_CALLS_PER_RUN`; the cap is now the literal 20 at `agent/run.py:482`, and doc 06 states it under "Evaluation fixtures" (line 297).
Recommended action: cleanup (`agent/jobs.py`: "shared with serving/publish.py, the publish gate"; `agent/budget.py`: "Implements the per-run cap and the eval suite cap (doc 06, "Evaluation fixtures").")
Proposed SPEC change: none
Target files: agent/jobs.py, agent/budget.py, docs/ENGINEERING-LOG.md
Risk: Low: docstrings only
Lines: 3

### FU-017 Fix the intake flake under simultaneous reports

Source: L-035
Type: PROPOSAL
Disposition: small_fix
What: `test_many_reports_at_once_are_all_filed` sometimes gets 7 answers instead of 8 when the machine is busy.
Current state: The serving half is fixed (L-049). The intake half is open; the log mentions intake loopback flakes in four other entries. Likely cause, not yet reproduced: `IntakeHTTPServer` (`intake/intake_server.py:329-331`) inherits Python's default listen backlog of 5, and the test opens 8 connections at once. A missing answer, rather than a status 0, means that the client thread failed while connecting, because `raw_request` turns later socket errors into status 0 (`intake/tests/test_server_http.py:41-55`). That fits a full backlog.
Recommended action: implement small_fix (first reproduce the failure by repeating the test under CPU load; if a full backlog is the cause, set `request_queue_size` on `IntakeHTTPServer` with a one-line reason; if it is not, stop, change nothing and leave L-035 open)
Proposed SPEC change: add to R-050's `<verification>`:
`<criterion>Given 8 valid reports from 8 reporters sent at the same moment, when the intake handles them, then each one is answered 200 and published once.</criterion>`
and add `<evidence kind="test" ref="intake/tests/test_server_http.py:RobustnessTests"/>`.
Target files: SPEC.md, intake/intake_server.py, intake/tests/test_server_http.py, docs/ENGINEERING-LOG.md
Risk: Medium: the cause is inferred from the code and an intermittent failure is hard to prove fixed; the change itself is one attribute
Lines: 6

small_fix_boundary for FU-017: (1) no dependency; (2) no new component or data contract; (3) about 6 lines, one commit; (4) one amended criterion on R-050. All four hold.

## 3. Out of scope

Trim items (including TT-014, TT-021 to TT-024, TC-014 and TC-015) were excluded; run /clean-code-trim-review and /clean-code-trim-execute for trimming.

## 4. Questions for the user

1. FU-005 to FU-010: do you want these files in SPEC.md? Approving an item approves its drafted text. A rejected item stays in the repository without a requirement.
2. FU-012 and FU-014 change numbers in the docs: the evaluation result (23 of 24 with 1 flaky becomes 24 of 24 with 0 flaky) and the number of dummy values checked (four becomes three). Are both changes approved?
3. FU-017: fix it, or reject L-035 as test-load noise? The recommendation is to fix it if the cause can be reproduced.

No answer is needed for FU-001 to FU-004, FU-011, FU-013, FU-015 and FU-016 beyond approval.

## 5. Gate report

<gate_report stage="followup_review" date="2026-12-26">
  <check n="1" result="pass">All 19 open items map to FU-001 to FU-017 (table in section 1). No trim finding was pulled in.</check>
  <check n="2" result="pass">Every entry has every required field and a Current state checked at HEAD 3d4e0921.</check>
  <check n="3" result="pass">FU-005 to FU-010 and FU-017 have exact SPEC text. FU-010 is a constraint, so it has no Given/When/Then criterion.</check>
  <check n="4" result="pass">FU-017 meets all four conditions. No item needs route_to_2a.</check>
  <check n="5" result="pass">Decisions on FU-005 to FU-010, FU-012, FU-014 and FU-017 are listed in section 4.</check>
  <check n="6" result="pass">git status shows only docs/followup/ as changed in this project.</check>
  <summary>Triaged 19 open items into 17 entries. L-045 is already satisfied, and the L-034 note needs no change. The Databricks token still fails with HTTP 403, and the bridge secret and Gemini key files are unchanged since October, so all three need rotation before a live start. Six promotions are drafted: one amended requirement (R-067), four new ones (R-086 to R-089) and one constraint. Six drift fixes cover doc 05, doc 07, the Makefile and two docstrings. One small_fix covers the intake test flake; its cause is inferred and must be reproduced first. Nothing exceeds the small-fix boundary. No tests or builds were run in this review.</summary>
</gate_report>

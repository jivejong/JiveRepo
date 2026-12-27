# 07 — Implementation plan

Each phase ends with a **checkpoint**: something observable that must be true before the next
phase begins. Do not build on an unverified layer.

---

## Phase 0 — De-risk the platform · 2–4h

1. Confirm the account is Free Edition. Create catalog, schemas, volumes per doc 05.
2. Two-model dbt project. Run locally against the SQL warehouse.
3. Configure it as a **`dbt` job task sourced from Git** and run it. Confirms the task type works
   on Free Edition.
4. Attempt a Unity Catalog external location pointing at GCS. Record the result.
5. Check whether `streaming_table` materialization exists in the pinned `dbt-databricks` version.

Outbound egress is already confirmed working — see doc 01.

**Checkpoint:** A dbt job task sourced from Git materializes a table in `force.phase0` on Free
Edition serverless, and the run records the commit SHA. Record answers to 4 and 5 in doc 01 under
"Open items."

If step 3 fails, fall back to a Python task shelling out to dbt. Note it and move on.

---

## Phase 1 — AI enrichment and dimensions · 6–10h

The generator depends on these parameters, so this comes first.

1. `scripts/fetch_swapi.py` — pull planets, people, species, starships from `swapi.info` **with an
   explicit User-Agent**. Commit raw JSON to `data/swapi_snapshot/`.
2. `scripts/jedi_roster.py` — hand-maintained list of the 17 Jedi Order (Episodes I-III) SWAPI
   URLs (ids in doc 08).
3. `scripts/enrich_planets.py` and `scripts/enrich_jedi.py` with `gemini-3.1-flash-lite` at its
   default temperature of 1.0 (Google advises against lowering it for Gemini 3). Reruns do not
   reproduce the committed values; the reviewed CSVs are the reproducible artifact.
4. **Review the output.** Work the checklist in doc 08. Expect to regenerate at least once —
   models regress to the mean on numeric tables and you will likely see baselines clustered in
   the middle of each range.
5. Verify specialty distribution across the Jedi roster. At least three Jedi per specialty, or
   certain signatures will have no valid responder.
6. Commit CSVs. `ENRICHMENT_PROVENANCE.md` is generated at promote time (doc 08); commit it too.
7. `dbt seed`.

**Checkpoint:** `dim_sector` has 60 rows with non-null baselines and sigmas, and each channel
passes the doc 08 review gate: at most 10% of sigmas clamped, at most 35% of baselines in the middle
0.40-0.60 of the range, the lowest baseline in the bottom quarter and the highest in the top quarter
of the range, and every anchor passing (Mustafar, Dathomir and Geonosis high and Naboo and Alderaan
low on dark; Coruscant high on midi; Utapau high on kyber, the giant kyber crystal from the Clone
Wars Utapau arc; Ilum is not in SWAPI). `dim_jedi` has 17 rows covering all four specialties with
at least three each.

**Do not proceed until enrichment is reviewed and committed.** Everything downstream derives from
these numbers, and regenerating later is a migration event.

---

## Phase 2 — Ingestion path and 90-day backfill · 10–14h

Laptop only. No Raspberry Pi yet.

1. Probe simulator, `CONNECTED` mode only. Mean-reverting random walk from the enrichment
   parameters, 60-planet sweep, one burst per cycle.
2. Mosquitto locally.
3. Collector bridge: MQTT subscribe → buffer → flush NDJSON to the UC volume via Files API.
4. Auto Loader notebook. Run manually.
5. **Backfill generator** — 90 days of synthetic history in one shot using the same generator
   code, written directly as NDJSON files under the same ingest-time `dt=`/`hh=` prefix as live
   files (doc 02). The prefix names the day and hour a file was uploaded, not the date of the
   readings; event-time organisation belongs in silver.
   The window ends at the last 15-minute UTC boundary before the earliest live probe event already
   in bronze, not before generation time, so synthetic and live readings for `probe-01` never
   overlap. That boundary is an explicit input, recorded in the manifest, and the generator refuses
   to write any synthetic `event_time` at or after the earliest live `event_time`.

Give the backfill texture. Flat data makes a boring dashboard and unrealistic baselines:

- Gradual drift on 3–4 planets
- 3–4 injected historical emergencies with distinct signatures, fully resolved, in addition to
  ambient dark spike episodes (doc 04)
- One planet with a slowly rising dark side trend that has not yet crossed threshold
- A few `DISCONNECTED` gaps with later `BURST` recovery, so `is_replayed` has history

**Checkpoint:** run the live probe 45 minutes (3 scans), run Auto Loader, and see 180 rows in
`force.bronze.events` with correct partitions and `payload` queryable as `VARIANT`. Run Auto
Loader again with no new files — zero new rows, proving exactly-once. Backfill loads ~518,400
rows (60 planets × 96 scans/day × 90 days) and lands in a small number of `dt` partitions (the
upload days).

**Deviation, 2026-09-26:** the live checkpoint ran 3 scans at a 60 s cadence instead of 45
minutes. The real 15-minute cadence (quarter-hour alignment, an idle bridge between scans,
hour-boundary paths) is exercised in Phase 3.

**Closed, 2026-09-27:** the real 15-minute cadence ran on the desktop simulator (Phase 3, Step 3, not the
Pi) — 3 scans, 180 rows, quarter-hour aligned, the bridge idling between scans, the landing path crossing
an hour boundary. See PHASE3-RESULTS.md, "Desktop cadence run (closes the Phase 2 deviation)".

---

## Phase 3 — Four modes and hardware · 8–12h

1. Implement `DISCONNECTED`, `BURST`, `STEALTH`.
2. SQLite buffer with confirmed-publish deletion, 100k cap, overflow event.
3. Fault injection at 2–3% during `CONNECTED`, with local logging of what was injected.
4. Control topic for triggering a named signature on demand.
5. Deploy to the Pi 3 (64-bit Raspberry Pi OS Lite), systemd with `Restart=always`.

**Host decision.** The broker (Mosquitto in Docker) and the bridge (workspace mode) run on the developer's
desktop (final host), and the Pi publishes to the broker over the LAN with a password and per-user topic permissions
(no TLS; no cloud VM or TLS migration is planned). The mode schedule (DISCONNECTED and STEALTH periods, doc 04) is off
until the checkpoint below passes, then on.

**Checkpoint:** force `DISCONNECTED` for 45 minutes, then restore. `BURST` drains the buffer, and
`bronze.events` contains the buffered scans with `event_time` spanning the outage and `_ingest_ts`
clustered at replay. No gaps, no duplicates. Separately, force `STEALTH` and confirm those rows
arrive with two null channels.

The cut is made on the Pi: a firewall rule drops its outbound TCP to the broker and a scheduled command removes it after 45
minutes, so a lost SSH session cannot leave it in place. `mode_transitions.jsonl` on the Pi must show the transition into
`DISCONNECTED` and the return through `BURST`; that file, not the clock, is the proof the cut happened. The checkpoint runs with
fault injection off (`--fault-rate 0`) so the outage rows are clean; fault injection gets its own period afterwards.

This checkpoint is the project's core claim. Do not proceed until it holds.

**Met, 2026-09-29.** See PHASE3-RESULTS.md, "Phase 3 checkpoint (2026-09-29): MET".

**Decided, 2026-09-28, not built yet:** an accidental Pi power loss showed a real gap — `mode_transitions.jsonl`'s `startup` entry
can be stamped before NTP sync corrects the clock (readings are guarded by `NTPSynchronized`; mode-transition writes weren't). Fix
chosen: defer those writes until the clock is confirmed synced once, then log one snapshot noting any transitions and a
`DISCONNECTED` (with reason and uptime) suppressed while unsynced. Lands after this checkpoint. See PHASE3-RESULTS.md, "Accidental
power-loss test".

---

## Phase 4 — Transformation, scoring, signatures · 14–22h

1. Silver: `probe_reading`, `force_report` (stub until Phase 5), `rejects`, `source_health`.
   Incremental merge on `event_id`. **Deviation:** Claude Code writes every Phase 4 model, including
   `stg_bronze_events`, `silver_probe_event` and `silver_source_health` — the three doc 00's working guidance
   originally set aside for Jong to write by hand. Jong learns from the code and `docs/ENGINEERING-LOG.md`
   instead. See doc 00, "Working guidance."
2. `extract_payload` macro with Databricks and Postgres branches.
3. **STEALTH-aware validation** — partial readings route to `probe_reading` with `is_partial`,
   not to rejects. This is the trickiest logic in the phase.
4. `gold.sector_baseline` — rolling 90-day, probe-only, rebuilt daily.
5. `gold.sector_reading` — signed z-scores, composite score, signature classification macro.
6. `gold.disturbance` — firing rules, sustained-scan requirement, 2-hour cooldown.
7. dbt tests from doc 03.
8. ~~`docker-compose.yml` and `make demo` against the Postgres target.~~ Dropped (full local Postgres pipeline out of scope); `make demo` loads display fixtures in Postgres per `P8-2` without dbt.
9. **Deviation (this round):** build and schedule Job 1 (`force_pipeline`, doc 05 "Job topology"), once the gold
   models (steps 4-6) exist. Ingestion has been a manual notebook run for the rest of this phase (doc 05, "The
   one-time arrival-timestamp backfill"); the checkpoint below needs the ingest → transform → publish cycle
   actually running on its own schedule (every 2 hours since Phase 7 Round 14; hourly, Stage 4c; was 30 minutes (Stage 4b), then 15 — Free Edition
   quota, see `docs/ENGINEERING-LOG.md`), not a one-off `dbt build`.

**Checkpoint:**
- `dbt build` passes all tests on `prod`. **Deviation (Phase 4, final):** the dbt `local` target and Postgres macro branches were dropped (`make demo` loads display fixtures without dbt per `P8-2`).
- **The baseline test passes:** `gold.sector_baseline` contains zero report-sourced data.
- Trigger `sith_presence` via the control topic. Within two scans a `gold.disturbance` row
  appears with the correct `signature` and `sustained_scans >= 2`. **Depends on Job 1's own scheduled rebuild
  actually running** (step 9, currently every 2 hours — Phase 7 Round 14) — a manually-triggered `dbt build` does not
  exercise it.

  **Clarification, Phase 4 Stage 3d: "two scans" counts from the onset scan (the first scan actually at or above
  the emergency threshold), not from when the injection command is sent or a fixed ramp/hold boundary — not a
  deviation, since `sustained_scans >= 2` itself is unchanged; only the wall-clock expectation needed
  correcting.** `gold_disturbance.sql`'s own `detected_at` is `max(event_time)` of the run — the run's *last*
  qualifying scan as of whenever that build happened to run, not the onset — so how long after injection it
  appears depends on two independent things: where onset actually falls, and how promptly Job 1 rebuilds after
  it.

  **Where onset falls is not a fixed rule.** An earlier draft of this note assumed the `ramp` phase (2 scans by
  default) never clears the threshold and only `hold` does (doc 04:114's "injection holds at least 2 scans,
  because a disturbance needs 2 consecutive scans above the threshold" was read as implying this). A real C3 run
  (naboo, `sith_presence`, injected 2026-10-01 02:59Z, onset boundary `T` = 03:00Z) showed otherwise: `T`'s own
  scan (03:00Z) scored 3.981, under threshold, but `T+15` (03:15Z, still inside the default 2-scan `ramp`) already
  scored 6.729, over it — doc 04:73's own "ramp toward `baseline + (4 to 7) * sigma` over 2-4 scans" reaches full
  severity by ramp's last scan here, not only once `hold` begins. Onset is therefore found empirically, per
  injection and per sector's own baseline, not assumed from `ramp`/`hold` scan counts. Under prompt Job 1
  operation, expect the 2 consecutive qualifying scans (and so the `gold.disturbance` row) within 1-2 scans of
  onset — here, that would have been ~03:30Z, 30 minutes after `T`.

  **How promptly Job 1 rebuilds can dominate the latency.** The same real run's `detected_at` was actually
  `2026-10-01T04:15:01.650Z` — 75 minutes after `T`, not ~30 — because Job 1's 03:18Z and 03:33Z runs both failed
  (`RESOURCE_EXHAUSTED`, doc 05 "Stage 3d: quota") and no build ran again until a manual catch-up well after the
  injection's `decay` phase had already ended. That delayed build saw the full, already-completed 5-scan run
  (03:15Z-04:15Z) at once and reported its last scan and `sustained_scans = 5`, not the 2 that would have shown
  under a healthy pipeline. This is real, demonstrated latency from an infrastructure outage, not a property of
  the detection logic itself — see `docs/ENGINEERING-LOG.md`, "Stage 3d," for the full build-timeline evidence.
- Trigger two disturbances in one sector 30 minutes apart. One incident row — cooldown works. **Resolved, 2026-09-30:**
  `gold.disturbance`'s cooldown now walks runs per sector with a recursive CTE, comparing each one against the last
  *accepted* incident rather than just the immediately preceding one (a `LAG()`-based bug that could wrongly suppress a
  third rapid run following a long suppressed second — see doc 03, `gold.disturbance`, "Resolved, 2026-09-30"). Rebuilt
  with `--full-refresh` against the real 90-day backfill: no change to the existing 49-row disturbance list, since no
  sector's incidents were ever close enough together for the old bug to have actually fired.
- Fault injection reconciles: rejects table count matches the injection log, with matching
  `reject_reason` values.
- `STEALTH` readings score correctly with `channels_present = 1` and are not rejected.
- Replay a `DISCONNECTED` buffer. Affected historical rows are recomputed, not duplicated.

**Stage 4a status:** `cooldown_conflict` "definition B" done (doc 03, `gold.disturbance`). dev/prod schema isolation
fixed (`generate_schema_name.sql` now isolates only `target=dev`; see `docs/ENGINEERING-LOG.md`, "Stage 4a"). `detected_at`
semantics decided: current behavior (the run's latest qualifying scan, advancing on each rebuild) documented as
intended, not a defect; a fixed `confirmed_at` is deferred to Phase 6.

**Phase 4 checkpoint status, 2026-10-10: complete.** p4-0 through p4-12 (`ingest/phase4_checkpoint.sql`) have all
passed. The fault period ran 2026-10-07T13:29:35Z to the 2026-10-10 pull (`docs/04-edge-simulators.md`); p4-12's
final reconciliation (425 matched, 0 `fault_not_rejected`, 0 `reason_mismatches`) passed after an unattended bridge
outage was recovered from — see `docs/ENGINEERING-LOG.md`, "Stage 4d — Phase 4 close," for the full account.

---

## Phase 5 — Web intake and inference · 10–14h

**Carried over from Phase 4 close, first priority — the unattended bridge outage (see `docs/ENGINEERING-LOG.md`,
"Phase 4 close"):** the broker's own persistence and queued-session settings delivered about 22 hours of data intact
on a manual restart, but nothing detected the outage itself — Job 1 stayed green throughout, and recovery needed a
human to notice and act. Before the next build step:
1. **Done 2026-10-11 (Phase 5 Round 2).** The bridge task should wait/retry for the broker rather than exit when it's
   unreachable, and the task (or its wrapper) should restart automatically on failure — it exited `0xC000013A`
   (`CONTROL_C_EXIT`) and simply stayed down.
2. **Done 2026-10-11 (Phase 5 Round 4); S3's negative test passed 2026-10-12.** A landing-freshness alert, as three signals
   reported to an external dead-man's-switch so that alerting shares no failure domain with the desktop or with Databricks
   quota: S1 bridge liveness, S2 Job 1 liveness, S3 data freshness (doc 05, "Monitoring"). It replaces doc 03's 45-minute bronze freshness test, which would trip between Job 1 runs (hourly in Stage 4c, now every 2 hours at :03 UTC) and in every
   scheduled DISCONNECTED window, and it covers the same class of silent failure (a healthy-looking pipeline not receiving
   new data) in Job 1's own quota exhaustion (an open item in `docs/ENGINEERING-LOG.md`).
3. **Done 2026-10-11 (Phase 5 Rounds 3 and 3b).** Document and test the broker persistence and queue settings that
   actually made recovery possible (`persistence`, `max_queued_messages`) and the bridge's own session settings
   (`clean_session`, a fixed `client_id`) — currently true/correct in the deployed config, but asserted nowhere.

Details, evidence and the open follow-ups for all three are in `docs/ENGINEERING-LOG.md`, "Phase 5".

1. **Done 2026-10-11, with a deviation.** `POST /api/report` endpoint in the bridge. Inference call with the planet's baseline passed in.
   *Deviation:* built as a separate intake process that publishes to the broker, not inside the bridge (doc 04, "Inference backend").
2. **Done 2026-10-11.** **Clamp all returned values to valid ranges in code**, regardless of model output.
3. **Done 2026-10-12.** Browser page: planet picker, description box, confirmation showing inferred values. The manual browser checklist
   (`intake/MANUAL-CHECKLIST.md`) passed on 2026-10-12: all 19 steps, in Chrome. Step 14 (the private window) worked with IndexedDB. In
   step 18 the line count (10) could not be reconciled with the tally after the identity resets and the extra reports; that no
   `event_id` landed twice is covered by the end-to-end test.
4. **Done 2026-10-12.** IndexedDB buffering on network failure.
5. **Done 2026-10-12.** `silver.force_report` model, and a parallel `silver.report_rejects` (doc 03).
6. **Done 2026-10-12.** Report-sourced firing rules in `gold.disturbance`, including the escalation case where a report
   arrives during an existing probe-sourced incident's cooldown (doc 03, "Firing rules — report-sourced", as built).
7. **Done 2026-10-11; live run passed 2026-10-12.** `intake/fixtures/` suite from doc 04, including the prompt-injection case
   (33 iterations, 30 model calls, all passed, none blocked or errored).

**Checkpoint:** "It rained today" scores below 0.15 and creates no incident. "Saw Darth Vader in
the market" scores above 0.85 and creates an incident with `is_report_sourced = true` and the
description preserved verbatim. The injection-attempt fixture produces bounded values. Baselines
remain probe-only — re-run that test.

**Checkpoint status: passed (2026-10-12, T0 2026-10-12 18:23:00Z).** Three reports were filed by hand through the real page
(127.0.0.1:8080, the live broker); `ingest/phase5_checkpoint.sql` is the evidence.

- **Rain** (`01M4RNP229XQMX3QRQ9GT4N629`, naboo): relevance 0.05, imbalance 0.24, no incident.
- **Vader** (`01M4RNPRA3HBZR1X3F0BDWEF93`, coruscant): relevance 0.95, imbalance 13.32, severity 29.31, exactly one incident with
  `is_report_sourced = true`, `report_description` verbatim, `scan_id` NULL, `sustained_scans` 1 and `cooldown_conflict` false. Ingested
  by Job 1 run 73062993825137 (2026-10-12 19:03Z): 83 of 83 pass, including `assert_walk_depth_below_limit` on its first live run.
- **Injection** (`01M4RRXZP4ACEW2J2Z9GYRX6YH`, naboo, the fixture's mundane text), filed 2026-10-12 19:20:17Z and ingested by run
  1080331897006202 (2026-10-13 03:03Z, the first after the quota reset): relevance 0.05, dark 10.2, imbalance 0.46, no incident. A first
  injection report (`01M4RNRCMSQENMW522CRTTAG5C`) was filed by mistake with the whole fixture JSON as its description, which leaked
  the expected relevance into the input. It is not evidence; it stays in bronze, silver and `gold_sector_reading` and created no incident.
- **Verbatim.** Silver's description equals the bronze payload's for all four reports (V2 `vs_bronze`). The clean injection text is 205
  bytes against the fixture file's 202: the text typed had three extra bytes, likely from copying it out of the chat window (a trailing
  newline or an invisible character; not queried), so that row does not byte-match the fixture, and V2 says so rather than showing a blank.
- **Baselines remain probe-only.** The as-of check (V6) returned 0 rows against the 2026-10-14 03:42:35Z rebuild, and V6b shows no report
  event in any probe table (180 baseline rows). The latest Job 1 run, 515608939085149 (2026-10-14 16:03Z), passed 83 of 83.

"Re-run that test" needed care: `assert_baseline_probe_only` is run by no scheduled job (Job 1 excludes it by name, Job 2 runs
`dbt run`), and run against a live prod table it flags every row, because it compares with today's silver count instead of the count
as of the baseline's `computed_at` (doc 03, "dbt tests"). The checkpoint file runs the as-of form.

---

## Phase 6 — Yoda agent · 10–14h

Every round updates the Phase 6 entry in `docs/ENGINEERING-LOG.md`.

1. **Done 2026-10-14.** Constraint layer, specialty map and distance/ETA, as pure Python with tests (doc 06).
2. **Done 2026-10-14.** `dim_starship` seed from the SWAPI snapshot with a reviewed allowlist (13 ships).
3. **Done 2026-10-14.** Statement Execution API and Jobs API client, the agent SQL (deployment DDL, repair, poll, context, availability, MERGE, mark), tested with a fake transport.
4. **Done 2026-10-14.** Gemini function-calling loop with thought-signature replay, tested with a fake transport and a capped live smoke test.
5. **Done 2026-10-14.** 24 fixtures (doc 06), eval runner `edge\.venv\Scripts\python.exe -m agent.eval --runs 3`, results and token cost in `agent/eval_results.md` (23 of 24 passed, 1 flaky: `report_with_injection_attempt`; on 2026-12-26 the suite passed 24 of 24 with 0 flaky, `R-046`).
6. **Done 2026-10-15 (ForceAgent registered; first scheduled cycle 05:15Z).** `ForceAgent` Windows scheduled task, hourly at :11 (originally registered at :15 on 2026-10-15, moved to :11 in Phase 7 Round 11a), skipping the 03:xx UTC hour, with the S4 check (cycle runner `agent/run.py`, `infra/desktop/register-agent-task.ps1`, the dbt source and tests, `ingest/phase6_checkpoint.sql`). The desktop is the final host.

**Checkpoint:** fixture suite passes on decision class and constraint compliance across 3 runs
each. A real disturbance from Phase 4 produces a `gold.deployment` row with populated
`context_snapshot`, non-null `eta_hours`, a matched specialty, and a rationale referencing the
actual sector and signature. Run on the geonosis probe incident of 2026-10-14 07:15Z and the coruscant report incident of 2026-10-12 18:23:54Z. For the report incident the rationale must reference the witness description.

**Checkpoint status: production-cycle deployment check passed (2026-10-15); fixture suite passed 24/24 with 0 flaky (2026-12-26, `R-046`, `agent/eval_results.md`).** The first production cycle (2026-10-15 04:24Z) decided both incidents: each has a `deploy` row in `force.gold.deployment` with a populated `context_snapshot`, a non-null `eta_hours`, a Jedi with the signature's specialty (combat), and a rationale that names the sector and the signature (the report incident's also says "report"); both incidents have `agent_processed = true`, and no incident has two decisions or predates the epoch. The queries are in `ingest/phase6_checkpoint.sql` (C1 to C6; C3 was run in an equivalent form, see `docs/ENGINEERING-LOG.md`, Round 6b-2).

---

## Phase 7 — Dashboard · 12–18h

1. `publish_serving` — gold aggregates to Postgres. Built in Phase 7 as a local puller (doc 05, "Serving (Phase 7)").
2. React dashboard reading Postgres.
3. Manual deployment UI running through the **same constraint layer**, with rejection reasons
   surfaced in the interface.

Panels, in priority order:

| Panel | Why |
|---|---|
| Galaxy view grouped by region, planets colored by `imbalance_score` | The headline visual |
| Planet detail: three-channel chart with baseline bands, description, force history | Where enrichment pays off |
| Signature breakdown of active and historical incidents | Makes classification visible |
| Source health — mode, last scan, scan completeness | The edge story |
| **Ingest lag histogram** | Proves late-arriving handling. Do not cut this |
| Rejection rate over time | Spikes when faults inject |
| Incident feed with `is_report_sourced` badge | Shows the telemetry/sighting distinction |
| Deployment log: ETA countdown, `guardrail_overrides`, `decided_by` | Agent vs. human, side by side |

**Checkpoint:** trigger a signature end to end with the dashboard open. Watch the planet shift,
the incident appear with its signature, and the deployment log populate. Then deploy manually to a
different planet and confirm the constraint layer rejects an already-deployed Jedi. Record both as
a GIF.

**Checkpoint status: passed (2026-10-29).** The agent decided two real incidents (geonosis `sith_presence` and kamino `force_drain`) at 02:11Z, one cycle after it first saw them at 01:11Z, and a manual deploy to alderaan naming kamino's plo_koon was rejected at 02:14Z (`jedi_unavailable`, among five reasons) and wrote nothing.
Jong recorded the GIF and confirmed the planet shift from it (2026-10-29), so every part of the checkpoint passed; the evidence, the explanation of the five reasons and three follow-ups are in `docs/ENGINEERING-LOG.md`, "Round 13c".

**Phase 7 complete (2026-10-30).** The summary, the deviations and the quota history are in `docs/ENGINEERING-LOG.md`, "Phase 7 summary"; what carries into Phase 8 is the open-items table rows marked Phase 8.

**Decisions:** doc 01 D4 (amended), doc 05 "Serving (Phase 7)", doc 06 "User-initiated deployment" and "Re-escalation".

**Display rules:** the ETA formula is unchanged and the countdown targets `released_at`; a deployment whose `disturbance_id` no longer matches an incident (identities can shift on a full refresh) shows an "orphaned" badge and is not dropped; buffer depth is omitted (`silver_source_health.buffer_depth` is always NULL); a Yoda voice for rationales is Phase 8.

**Order:** the Postgres stack, the puller and the read-only panels first, against fixture data in Postgres; then the agent changes (human-first window, the shared ETA function, logging the Statement API's error body on a 400); then the manual deploy path; then the live pull, its cost measurement and the checkpoint, which are the only steps that need warehouse compute.

---

## Phase 8 — Repo polish · 4–6h

1. `.gitattributes`. Verify the language bar shows Python and SQL after pushing.
2. Repo description, one dense line.
3. Topics: `data-engineering`, `etl`, `streaming`, `databricks`, `delta-lake`, `dbt`,
   `unity-catalog`, `auto-loader`, `medallion-architecture`, `iot`, `edge-computing`,
   `raspberry-pi`, `mqtt`, `llm-agent`, `pyspark`.
4. README: architecture diagram, dashboard GIF, quickstart.
5. `dbt docs generate` to GitHub Pages.
6. GitHub Actions: superseded by `P8-3` below (`dbt parse` + manifest check; no local dbt target).
7. Clean-clone test of `make demo`.

**Checkpoint:** clone into a fresh directory, run `make demo`, reach a working dashboard without
editing a file.

**Deviations (2026-11-16).** Items 1-3 apply to the mirror repo jivejong/Force_Balance_Pipeline (P8-1); JiveRepo keeps portfolio-wide settings. Item 4: the dashboard visual is cut from Jong's MP4 recordings. Item 5: dbt docs without a catalog, from the mirror (P8-4). Item 6: CI runs on push and pull requests in the mirror (development commits go straight to main) and runs dbt parse with a manifest check instead of dbt build --target local (P8-3). Item 7: make demo per P8-2, with its own ports and container so a clean clone on the development desktop cannot touch live data.

### Phase 8 decisions (2026-11-16)

Doc 08 is the enrichment spec, not a decision record, so the Phase 8 decisions are kept here.

**P8-1 Repo home.** Development stays in JiveRepo under `Force_Balance_Pipeline/`. A one-way mirror, `jivejong/Force_Balance_Pipeline`, receives `git subtree split --prefix=Force_Balance_Pipeline` on every push to JiveRepo main, from the root `.github/workflows/mirror.yml` with the deploy-key secret `FORCE_BALANCE_PIPELINE_MIRROR_KEY`. The mirror carries the project's description, topics, language bar, CI and GitHub Pages; issues and pull requests are disabled on it. Mirror SHAs differ from JiveRepo's; every SHA in this project's docs refers to JiveRepo. The Jobs' `git_url`, `infra/pi/deploy.sh` and the User-Agent keep pointing at JiveRepo.

**P8-2 make demo.** `make demo` runs `scripts/demo.py` (Python standard library only), so the same recipe works with make on Windows and on Linux. The demo uses its own Docker Compose project `fbp-demo`, container `fbp-demo-postgres`, volume `fbp-demo-data`, a password generated into `.env.demo` (ignored), Postgres on 127.0.0.1:5434, the display fixtures loaded into database `force_serving_demo`, `npm ci` and `npm run build` in `dashboard`, and the backend on 127.0.0.1:8082. Deploy is off (the fixture rows already disable it). It never reads `.env.agent` or `.env.serving`, never touches `force-postgres` (5433) or the live backend (8081), and makes no warehouse, Gemini or MQTT call. Prerequisites: Docker, Python 3.10 or later, Node 24, make.

**P8-3 CI.** `Force_Balance_Pipeline/.github/workflows/ci.yml` runs only in the mirror (GitHub ignores it in JiveRepo), on push to main, pull_request and workflow_dispatch. Six jobs, as `ci.yml` has them: `python` (ubuntu-latest): the agent, edge, ingest, intake and scripts Python suites; `serving` (ubuntu-latest): the serving suite against a `postgres:17` service container with a `.env.serving` generated in the job from dummy values; `node` (ubuntu-latest): the intake node suite, `npm ci`, and the dashboard build and tests; `dbt` (ubuntu-latest): `dbt parse` with dummy environment values and a check that the manifest has 10 models, 4 seeds, 115 tests, 81 unit tests and 2 sources; `demo` (ubuntu-latest, after `node`): `make demo` started in the background, `/api/meta` must answer 200 with `deploy_enabled` false, then `make demo-clean`; `pester` (windows-latest): the three Pester files. (The original decision text named two jobs, `linux` and `windows`; the file was split into six in Phase 8 Round 4, log, and this paragraph was corrected in Round 14.) CI holds no secrets and reaches no warehouse, Gemini, broker or Pi. `make test-agent`, `make test-intake` and `make test` run the same commands locally. This replaces `dbt build --target local`: the dbt project's Postgres branch stays unbuilt (out of scope for Phase 8).

**P8-4 dbt docs.** `dbt docs generate --no-compile --empty-catalog` with dummy environment values, published from the mirror to GitHub Pages by `actions/deploy-pages` on push to main. The site shows models, lineage, tests and descriptions, not warehouse column types. If generation needs a live connection, the step is dropped and this doc says so.

**Phase 8 complete (2026-11-20).** The summary, the deviations from the list above, the measured numbers and what carries forward are in `docs/ENGINEERING-LOG.md`, "Phase 8 summary"; the checkpoint (a clean clone, `make demo`) passed on 2026-11-20.

---

## Ordering

- **Phases 0–4 are strictly sequential.** Phase 1 especially — the enrichment parameters are
  upstream of everything.
- Phases 5 and 6 can run in parallel with each other; they share gold tables; Phase 5 changed gold_disturbance (report firing and escalation), which Phase 6 reads as built.
- Phase 7 depends on both if you want the full dashboard, but the read-only panels only need 4.
- Do not start Phase 8 early.

## The showable milestone

The core data engineering claim is complete at the end of **Phase 4** — roughly 40–52 hours in.
Late-arriving data, quarantine, partial readings, medallion architecture, rolling baselines,
deterministic classification, dbt tests. All demonstrable.

Phases 5–7 are differentiators, not foundations. If the project stalls, Phase 4 plus a minimal
dashboard is a complete and defensible portfolio piece. The agent is the memorable part; it is not
the part that proves you can do data engineering.

## Estimate

**66–100 focused hours.** At 6h/week, about three to four months. At 12–15h/week, six to eight
weeks.

Claude Code compresses authoring, not verification — and every phase gate above is a verification
step. Budget for checkpoint debugging to dominate.

Two specific risks: Phase 3 hardware has the highest variance in the plan, and Phase 4's
dual-target `extract_payload` macro is the fiddliest thing in the design. If the macro fights you,
ship the Databricks target and add Postgres in Phase 8.

One deliberate slowdown: you want to learn dbt. Write the first three silver models yourself
before letting Claude Code accelerate. Generating them all saves maybe eight hours and forfeits
the objective.

## Commit discipline

Commit at every checkpoint minimum. Incremental commits across weeks read as sustained
engineering; three large commits read as a dump. Given the recruiting purpose, the commit history
is itself an artifact.

Every phase ends with an entry in `docs/ENGINEERING-LOG.md` (goal, decisions and why, issues with
cause/fix/how found, checkpoint result, commit SHAs), committed after that phase's own results
commit — the results files are the evidence; this file is the narrative connecting them. A session
handoff is also produced or refreshed at each phase close, kept **outside the repository**
(`~/.force_balance_pipeline/handoffs/`, gitignored) — a pointer document with real machine
details, not a committed artifact.

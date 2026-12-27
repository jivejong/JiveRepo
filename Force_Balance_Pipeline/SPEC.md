<requirements_spec source="reconciled_truth" version="1.2" project="Force_Balance_Pipeline">
  <goal>
    <idea>A Star Wars-themed streaming ETL portfolio project: simulated Force telemetry for 60 planets flows from a Raspberry Pi through MQTT and Databricks to detected incidents, agent or user deployments, and a dashboard (README.md:7).</idea>
    <problem>A public portfolio project that shows an end-to-end data pipeline which includes an edge device. It is a finished showcase; the owner runs it live only on demand.</problem>
    <success>A visitor can understand the pipeline from the README, run make demo without credentials, and trust that every documented claim matches the code.</success>
    <actors>
      <actor>Portfolio visitor (README, dbt docs, make demo)</actor>
      <actor>Raspberry Pi probe (probe-01)</actor>
      <actor>Reporter using the browser intake page</actor>
      <actor>Dashboard user deploying Jedi by hand</actor>
      <actor>Yoda agent (ForceAgent scheduled task, Gemini)</actor>
      <actor>Operator (probe_ctl.py, deploy.sh, credential rotation)</actor>
      <actor>External services: Mosquitto, Databricks, Gemini, Healthchecks, SWAPI, GitHub Actions</actor>
    </actors>
  </goal>
  <tier visibility="public">T2; tier rules apply by reference. <deviation>none</deviation></tier>
  <!-- R-001 to R-069 keep the audit's numbers. R-070 to R-076 are unused: those audit entries are in non_goals. -->
  <requirements>
    <requirement id="R-001" priority="must" source="FR-001" origin="code" status="active">
      <title>Probe sweep</title>
      <statement>The probe MUST take one reading for each of the 60 planets at every scan boundary, with one scan_id shared by the whole scan.</statement>
      <verification>
        <criterion>Given a UTC 15-minute boundary (hourly in STEALTH), the probe takes one reading for each of 60 planets, all sharing one scan_id.</criterion>
      </verification>
      <evidence kind="code" ref="edge/probe/runtime.py:_scan"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:27"/>
      <evidence kind="test" ref="edge/tests/test_probe_runtime.py:SteadyStateTests"/>
    </requirement>
    <requirement id="R-002" priority="must" source="FR-002" origin="code" status="active">
      <title>Clock gate</title>
      <statement>The probe MUST skip a due scan when its clock is not synced or has moved backwards.</statement>
      <verification>
        <criterion>Given a clock that is not synced or has moved backwards, the probe skips the due scan and logs the skip.</criterion>
      </verification>
      <evidence kind="code" ref="edge/probe/clock.py:ClockGate"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:34"/>
      <evidence kind="test" ref="edge/tests/test_probe_runtime.py:ClockGateTests"/>
    </requirement>
    <requirement id="R-003" priority="must" source="FR-003" origin="code" status="active">
      <title>Write-ahead buffer</title>
      <statement>The probe MUST store each reading durably before publishing it, and MUST keep it until the broker acknowledges it.</statement>
      <verification>
        <criterion>Given a new reading, the probe stores it in SQLite before publishing and deletes it only after the broker acknowledges it.</criterion>
      </verification>
      <evidence kind="code" ref="edge/probe/buffer.py:delete"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:265"/>
      <evidence kind="test" ref="edge/tests/test_probe_runtime.py:WriteAheadTests"/>
    </requirement>
    <requirement id="R-004" priority="must" source="FR-004" origin="code" status="active">
      <title>Buffer overflow</title>
      <statement>The probe MUST drop its oldest buffered readings, and report the overflow, when the buffer reaches 100,000 rows.</statement>
      <verification>
        <criterion>Given 100,000 buffered rows, the probe drops the oldest rows and emits a buffer_overflow event.</criterion>
      </verification>
      <evidence kind="code" ref="edge/probe/buffer.py:DEFAULT_CAP"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:281"/>
      <evidence kind="test" ref="edge/tests/test_probe_runtime.py:OverflowTests"/>
    </requirement>
    <requirement id="R-005" priority="must" source="FR-005" origin="code" status="active">
      <title>Mode transitions</title>
      <statement>The probe MUST keep scanning into its buffer while the link is down, and drain the buffer when the link returns.</statement>
      <verification>
        <criterion>Given a lost link or no acknowledgement for 30 s, the probe enters DISCONNECTED and keeps scanning into its buffer; on return it enters BURST, then CONNECTED.</criterion>
      </verification>
      <evidence kind="code" ref="edge/probe/modes.py:ModeController"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:201"/>
      <evidence kind="test" ref="edge/tests/test_probe_modes.py:TransitionTests"/>
    </requirement>
    <requirement id="R-006" priority="must" source="FR-006" origin="code" status="active">
      <title>Burst drain</title>
      <statement>The probe MUST drain a backlog oldest first, in batches of 500 with a 10 s pause between batches.</statement>
      <verification>
        <criterion>Given a backlog and a restored link, the probe publishes oldest first in batches of 500 with a 10 s pause between batches.</criterion>
      </verification>
      <evidence kind="code" ref="edge/probe/runtime.py:_drain"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:227"/>
      <evidence kind="test" ref="edge/tests/test_probe_outage.py:DrainInBatchesOfFiveHundredTests"/>
    </requirement>
    <requirement id="R-007" priority="must" source="FR-007" origin="code" status="active">
      <title>Stealth readings</title>
      <statement>The probe MUST report only dark_side_activity and battery in STEALTH mode.</statement>
      <verification>
        <criterion>Given STEALTH mode, the probe reports only dark_side_activity and battery; the midichlorian and kyber channels are null.</criterion>
      </verification>
      <evidence kind="code" ref="edge/forcesim/envelope.py:stealth_payload"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:248"/>
      <evidence kind="test" ref="edge/tests/test_probe_runtime.py:StealthTests"/>
    </requirement>
    <requirement id="R-008" priority="should" source="FR-008" origin="code" status="active">
      <title>Scheduled outages</title>
      <statement>The probe SHOULD simulate two outage windows a day of 1 to 3 hours each when scheduled outages are enabled.</statement>
      <verification>
        <criterion>Given --mode-schedule, the probe simulates two DISCONNECTED windows a day of 1 to 3 hours each.</criterion>
      </verification>
      <evidence kind="code" ref="edge/probe/modes.py:ModeSchedule"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:210"/>
      <evidence kind="test" ref="edge/tests/test_probe_modes.py:ScheduleTests"/>
    </requirement>
    <requirement id="R-009" priority="must" source="FR-009" origin="code" status="active">
      <title>Fault injection</title>
      <statement>The probe MUST log every injected fault before sending the corrupted event.</statement>
      <verification>
        <criterion>Given a non-zero fault rate in CONNECTED mode, the probe corrupts a small share of events and logs each fault before sending it.</criterion>
      </verification>
      <evidence kind="code" ref="edge/probe/faults.py:FaultInjector"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:156"/>
      <evidence kind="test" ref="edge/tests/test_probe_faults.py:RateTests"/>
    </requirement>
    <requirement id="R-010" priority="must" source="FR-010" origin="code" status="active">
      <title>Remote control</title>
      <statement>The probe MUST act on valid control messages and reject invalid ones.</statement>
      <verification>
        <criterion>Given a valid control-topic message, the probe injects a named signature on a planet or forces a mode; it rejects an invalid message.</criterion>
      </verification>
      <evidence kind="code" ref="edge/probe/control.py:parse"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:1657"/>
      <evidence kind="test" ref="edge/tests/test_probe_control.py:InjectTests"/>
    </requirement>
    <requirement id="R-011" priority="must" source="FR-011" origin="code" status="active">
      <title>Mode override needs a duration</title>
      <statement>The operator tool MUST refuse a mode command that has neither a duration nor an explicit indefinite flag.</statement>
      <verification>
        <criterion>Given a mode command with neither --for-seconds nor --indefinite, probe_ctl.py refuses to send it.</criterion>
      </verification>
      <evidence kind="code" ref="edge/probe_ctl.py:build_message"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:107"/>
      <evidence kind="test" ref="edge/tests/test_probe_tools.py:ProbeCtlValidationTests"/>
    </requirement>
    <requirement id="R-012" priority="must" source="FR-012" origin="code" status="active">
      <title>Simulated readings</title>
      <statement>The simulator MUST produce a mean-reverting series per planet from its baseline and sigma, with spikes and optional injected signatures.</statement>
      <verification>
        <criterion>Given a planet's enrichment baseline and sigma, the simulator produces a mean-reverting series with spikes and optional injected signatures.</criterion>
      </verification>
      <evidence kind="code" ref="edge/forcesim/probe.py:sweep"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:44"/>
      <evidence kind="test" ref="edge/tests/test_walk.py:CalibrationTests"/>
    </requirement>
    <requirement id="R-013" priority="must" source="FR-013" origin="code" status="active">
      <title>Historical backfill</title>
      <statement>The backfill generator MUST be deterministic for a given seed and window, and MUST refuse a window that reaches live data.</statement>
      <verification>
        <criterion>Given a seed and a window, the generator produces the same backfill files and manifest every time, and refuses a window that reaches live data.</criterion>
      </verification>
      <evidence kind="code" ref="edge/forcesim/backfill.py:generate"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:142"/>
      <evidence kind="test" ref="edge/tests/test_backfill_window.py:GuardTests"/>
    </requirement>
    <requirement id="R-014" priority="must" source="FR-014" origin="code" status="active">
      <title>Pi deployment</title>
      <statement>The Pi deployment MUST install exactly the commit named by a full 40-character SHA.</statement>
      <verification>
        <criterion>Given a full 40-character commit SHA, deploy.sh installs that commit; if the probe is running, it restarts it and verifies the new process.</criterion>
      </verification>
      <evidence kind="code" ref="infra/pi/deploy.sh:19"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:1486"/>
      <evidence kind="test" ref="edge/tests/test_infra_phase3.py:DeployScriptTests"/>
    </requirement>
    <requirement id="R-015" priority="must" source="FR-015" origin="code" status="active">
      <title>Broker access control</title>
      <statement>The LAN broker MUST refuse anonymous clients and limit each user to its own topics.</statement>
      <verification>
        <criterion>Given the LAN broker config, the broker refuses anonymous clients and limits each user to its own topics.</criterion>
      </verification>
      <evidence kind="code" ref="infra/mosquitto/mosquitto.lan.conf:17"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:471"/>
      <evidence kind="test" ref="edge/tests/test_infra_phase3.py:AclTests"/>
    </requirement>
    <requirement id="R-016" priority="must" source="FR-016" origin="code" status="active">
      <title>Structural validation at the bridge</title>
      <statement>The bridge MUST send structurally invalid messages to the dead-letter file, and MUST NOT judge payload values.</statement>
      <verification>
        <criterion>Given a message that is not JSON or lacks a valid envelope, the bridge writes it to the dead-letter file; it does not judge payload values.</criterion>
      </verification>
      <evidence kind="code" ref="ingest/bridge/bridge.py:check_structure"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:457"/>
      <evidence kind="test" ref="ingest/tests/test_batching.py:StructureTests"/>
    </requirement>
    <requirement id="R-017" priority="must" source="FR-017" origin="code" status="active">
      <title>Batch flush</title>
      <statement>The bridge MUST flush a batch on a complete 60-event scan, at 4 MB, after 90 s, or at 120 pending events, whichever comes first.</statement>
      <verification>
        <criterion>Given buffered events, the bridge flushes on a complete 60-event scan, at 4 MB, after 90 s, or at 120 pending events.</criterion>
      </verification>
      <evidence kind="code" ref="ingest/bridge/bridge.py:handle_message"/>
      <evidence kind="doc" ref="docs/02-event-contract.md:165"/>
      <evidence kind="test" ref="ingest/tests/test_batching.py:CompleteScanTests"/>
      <evidence kind="test" ref="ingest/tests/test_bridge_ack.py:ValveTests"/>
    </requirement>
    <requirement id="R-018" priority="must" source="FR-018" origin="code" status="active">
      <title>Landing files</title>
      <statement>The bridge MUST NOT overwrite an existing landing file.</statement>
      <verification>
        <criterion>Given a batch, the bridge writes one NDJSON file per source under dt=/hh= and never overwrites an existing file; on a name conflict it retries under a new name.</criterion>
      </verification>
      <evidence kind="code" ref="ingest/bridge/upload.py:upload_file"/>
      <evidence kind="doc" ref="docs/02-event-contract.md:141"/>
      <evidence kind="test" ref="ingest/tests/test_upload.py:ConflictTests"/>
    </requirement>
    <requirement id="R-019" priority="must" source="FR-019" origin="code" status="active">
      <title>Late acknowledgement</title>
      <statement>The bridge MUST acknowledge a message only after its event has landed or is in the dead-letter file.</statement>
      <verification>
        <criterion>Given a received message, the bridge acknowledges it to the broker only after its file has landed or its line is in the dead-letter file.</criterion>
      </verification>
      <evidence kind="code" ref="ingest/bridge/bridge.py:AckTracker"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:238"/>
      <evidence kind="test" ref="ingest/tests/test_bridge_ack.py:AckAfterSafeTests"/>
    </requirement>
    <requirement id="R-020" priority="must" source="FR-020" origin="code" status="active">
      <title>Lasting upload failure</title>
      <statement>The bridge MUST write events to the local dead-letter file when their upload finally fails, before it acknowledges them.</statement>
      <verification>
        <criterion>Given an upload that still fails after its retries, or fails with a non-retryable status, when the bridge gives up, then every event of the batch is in the dead-letter file and is acknowledged.</criterion>
      </verification>
      <evidence kind="code" ref="ingest/bridge/bridge.py:_fail"/>
      <evidence kind="doc" ref="README.md:9"/>
      <evidence kind="doc" ref="docs/ENGINEERING-LOG.md:3011"/>
    </requirement>
    <requirement id="R-021" priority="must" source="FR-021" origin="code" status="active">
      <title>One bridge at a time</title>
      <statement>The bridge MUST refuse to start while another bridge is running.</statement>
      <verification>
        <criterion>Given a running bridge, a second one exits with code 3.</criterion>
      </verification>
      <evidence kind="code" ref="ingest/bridge/bridge.py:InstanceLock"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:1183"/>
      <evidence kind="test" ref="ingest/tests/test_bridge_resilience.py:SingleInstanceTests"/>
    </requirement>
    <requirement id="R-022" priority="must" source="FR-022" origin="code" status="active">
      <title>Broker unavailable at start</title>
      <statement>The bridge MUST keep running and retrying while the broker is unreachable.</statement>
      <verification>
        <criterion>Given an unreachable broker, the bridge keeps running and retries without limit.</criterion>
      </verification>
      <evidence kind="code" ref="ingest/bridge/bridge.py:make_on_connect_fail"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:1161"/>
      <evidence kind="test" ref="ingest/tests/test_bridge_resilience.py:StartupTests"/>
    </requirement>
    <requirement id="R-023" priority="should" source="FR-023" origin="code" status="active">
      <title>Bridge heartbeats</title>
      <statement>The bridge SHOULD send separate heartbeats for broker connection (S1) and landed data (S3).</statement>
      <verification>
        <criterion>Given a broker connection, the bridge pings S1 every 5 minutes; given a landed file, it pings S3 at most every 5 minutes. S1 continues when no data arrives.</criterion>
      </verification>
      <evidence kind="code" ref="ingest/bridge/monitor.py:Monitor"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:1263"/>
      <evidence kind="test" ref="ingest/tests/test_monitor.py:SignalRuleTests"/>
    </requirement>
    <requirement id="R-024" priority="must" source="FR-024" origin="code" status="active">
      <title>Bridge credential separation</title>
      <statement>The bridge MUST refuse to start when its env file contains DATABRICKS_TOKEN.</statement>
      <verification>
        <criterion>Given an env file containing DATABRICKS_TOKEN, the bridge refuses to start.</criterion>
      </verification>
      <evidence kind="code" ref="ingest/bridge/bridge.py:read_env_file"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:510"/>
      <evidence kind="test" ref="ingest/tests/test_cli.py:DATABRICKS_TOKEN"/>
    </requirement>
    <requirement id="R-025" priority="must" source="FR-025" origin="code" status="active">
      <title>Bronze ingestion</title>
      <statement>Bronze ingestion MUST append each landed file exactly once and keep unexpected fields.</statement>
      <verification>
        <criterion>Given new landed files, the notebook appends each once to force.bronze.events and stops; unexpected fields go to _rescued_data.</criterion>
      </verification>
      <evidence kind="code" ref="ingest/autoloader_bronze.py:57"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:122"/>
      <evidence kind="test" ref="ingest/tests/test_notebook.py:NotebookContentTests"/>
    </requirement>
    <requirement id="R-026" priority="must" source="FR-026" origin="code" status="active">
      <title>Job 1 cadence</title>
      <statement>Job 1 MUST run ingestion and then the transform every 2 hours at :03 UTC while its schedule is active.</statement>
      <verification>
        <criterion>Given an active schedule, when an even UTC hour reaches :03, then Job 1 ingests bronze and then runs the transform.</criterion>
      </verification>
      <evidence kind="code" ref="resources/force_pipeline.job.yml:66"/>
      <evidence kind="doc" ref="docs/01-architecture.md:63"/>
      <evidence kind="doc" ref="docs/03-data-model.md:169"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:521"/>
    </requirement>
    <requirement id="R-027" priority="must" source="FR-027" origin="code" status="active">
      <title>Job 2 baseline rebuild</title>
      <statement>Job 2 MUST rebuild the baseline daily at 03:40 UTC while its schedule is active.</statement>
      <verification>
        <criterion>Given an active schedule, when the time is 03:40 UTC, then Job 2 fully rebuilds gold_sector_baseline.</criterion>
      </verification>
      <evidence kind="code" ref="resources/rebuild_baseline.job.yml:47"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:556"/>
    </requirement>
    <requirement id="R-028" priority="must" source="FR-028" origin="code" status="active">
      <title>Rejects</title>
      <statement>Silver MUST route each invalid reading or report to a rejects table with the first matching reason.</statement>
      <verification>
        <criterion>Given an invalid probe reading or report, silver routes it to a rejects table with the first matching reason (schema version, timestamp, sector, null field, range).</criterion>
      </verification>
      <evidence kind="code" ref="warehouse/dbt/models/silver/silver_rejects.sql:65"/>
      <evidence kind="code" ref="warehouse/dbt/models/silver/silver_report_rejects.sql:69"/>
      <evidence kind="doc" ref="docs/03-data-model.md:174"/>
      <evidence kind="test" ref="warehouse/dbt/models/silver/_silver__unit_tests.yml:unit_test_report_reject_precedence_first_match_wins"/>
    </requirement>
    <requirement id="R-029" priority="must" source="FR-029" origin="code" status="active">
      <title>Deduplication</title>
      <statement>Silver MUST keep only the earliest arrival of an event_id.</statement>
      <verification>
        <criterion>Given the same event_id more than once, silver keeps the earliest arrival and never changes it afterwards.</criterion>
      </verification>
      <evidence kind="code" ref="warehouse/dbt/models/silver/silver_probe_reading.sql:92"/>
      <evidence kind="doc" ref="docs/02-event-contract.md:159"/>
      <evidence kind="test" ref="warehouse/dbt/models/silver/_silver__unit_tests.yml:unit_test_force_report_duplicate_event_id_earliest_arrival_wins"/>
    </requirement>
    <requirement id="R-030" priority="must" source="FR-030" origin="code" status="active">
      <title>Replay flag</title>
      <statement>Silver MUST flag a reading as replayed when it arrives more than 1,800 s after its event time.</statement>
      <verification>
        <criterion>Given a reading that arrives more than 1,800 s after its event time, silver marks it is_replayed.</criterion>
      </verification>
      <evidence kind="code" ref="warehouse/dbt/models/silver/silver_probe_reading.sql:59"/>
      <evidence kind="doc" ref="docs/03-data-model.md:95"/>
      <evidence kind="test" ref="warehouse/dbt/models/silver/_silver__unit_tests.yml:unit_test_is_replayed_1799_1800_1801_boundary"/>
    </requirement>
    <requirement id="R-031" priority="must" source="FR-031" origin="code" status="active">
      <title>Reports stay out of the baseline</title>
      <statement>Web reports MUST NOT enter the probe tables or the baseline, and their description MUST be kept verbatim.</statement>
      <verification>
        <criterion>Given a web report, silver and gold keep it out of the probe tables and the baseline, and preserve its description verbatim.</criterion>
      </verification>
      <evidence kind="code" ref="warehouse/dbt/models/silver/silver_force_report.sql"/>
      <evidence kind="doc" ref="docs/01-architecture.md:158"/>
      <evidence kind="test" ref="edge/tests/test_dbt_lineage.py:BaselineIsProbeOnlyTests"/>
      <evidence kind="test" ref="warehouse/dbt/models/silver/_silver__unit_tests.yml:unit_test_force_report_description_is_verbatim"/>
    </requirement>
    <requirement id="R-032" priority="must" source="FR-032" origin="code" status="active">
      <title>Rolling baseline</title>
      <statement>Gold MUST hold a 90-day mean and standard deviation per sector and channel, from probe readings.</statement>
      <verification>
        <criterion>Given 90 days of probe readings, gold holds a mean and standard deviation per sector and channel.</criterion>
      </verification>
      <evidence kind="code" ref="warehouse/dbt/models/gold/gold_sector_baseline.sql"/>
      <evidence kind="doc" ref="docs/03-data-model.md:224"/>
      <evidence kind="test" ref="warehouse/dbt/tests/assert_baseline_probe_only.sql"/>
    </requirement>
    <requirement id="R-033" priority="must" source="FR-033" origin="code" status="active">
      <title>Imbalance score</title>
      <statement>Gold MUST compute signed z-scores and one composite score per reading, scaled for missing channels.</statement>
      <verification>
        <criterion>Given a reading and its baseline, gold computes signed z-scores and one composite score, scaled for missing channels.</criterion>
      </verification>
      <evidence kind="code" ref="warehouse/dbt/macros/imbalance_score.sql"/>
      <evidence kind="doc" ref="docs/03-data-model.md:247"/>
      <evidence kind="test" ref="warehouse/dbt/models/gold/_gold__unit_tests.yml:unit_test_imbalance_score_full_row"/>
      <evidence kind="test" ref="edge/tests/test_dbt_doc_parity.py:ImbalanceScoreMacroParityTests"/>
    </requirement>
    <requirement id="R-034" priority="must" source="FR-034" origin="code" status="active">
      <title>Signature classification</title>
      <statement>Gold MUST assign exactly one signature, or unclassified, to each scored reading by fixed rules.</statement>
      <verification>
        <criterion>Given a scored reading, gold assigns one named signature by fixed rules, or unclassified.</criterion>
      </verification>
      <evidence kind="code" ref="warehouse/dbt/macros/classify_signature.sql"/>
      <evidence kind="doc" ref="docs/03-data-model.md:307"/>
      <evidence kind="test" ref="edge/tests/test_dbt_doc_parity.py:ClassifySignatureMacroParityTests"/>
    </requirement>
    <requirement id="R-035" priority="must" source="FR-035" origin="code" status="active">
      <title>Probe incidents</title>
      <statement>Gold MUST open one probe incident after two consecutive scans above 5.75 for a sector, subject to a 2-hour cooldown.</statement>
      <verification>
        <criterion>Given two consecutive probe scans above 5.75 for a sector, gold opens one incident, then opens no other within 2 hours of the last accepted one.</criterion>
      </verification>
      <evidence kind="code" ref="warehouse/dbt/models/gold/gold_disturbance.sql"/>
      <evidence kind="doc" ref="docs/03-data-model.md:336"/>
      <evidence kind="test" ref="warehouse/dbt/models/gold/_gold__unit_tests.yml:unit_test_disturbance_two_sustained_scans_fire"/>
    </requirement>
    <requirement id="R-036" priority="must" source="FR-036" origin="code" status="active">
      <title>Report incidents</title>
      <statement>Gold MUST open or raise an incident for a report with relevance of at least 0.7 and a score above 5.75.</statement>
      <verification>
        <criterion>Given a report with relevance of at least 0.7 and a score above 5.75, gold opens an incident, or raises an active probe incident for that sector.</criterion>
      </verification>
      <evidence kind="code" ref="warehouse/dbt/models/gold/gold_disturbance.sql:10"/>
      <evidence kind="doc" ref="docs/03-data-model.md:433"/>
      <evidence kind="test" ref="warehouse/dbt/models/gold/_gold__unit_tests.yml:unit_test_disturbance_report_fires_alone"/>
    </requirement>
    <requirement id="R-037" priority="must" source="FR-037" origin="code" status="active">
      <title>Late data is rescored</title>
      <statement>Gold MUST rescore readings that arrive late.</statement>
      <verification>
        <criterion>Given late arrivals, when gold builds, then gold_sector_reading is recomputed from the earlier of 48 hours ago and the earliest newly arrived event.</criterion>
      </verification>
      <evidence kind="code" ref="warehouse/dbt/models/gold/gold_sector_reading.sql"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:506"/>
      <evidence kind="test" ref="warehouse/dbt/models/gold/_gold__unit_tests.yml:unit_test_incremental_scores_a_late_report_by_arrival_not_by_event_time"/>
    </requirement>
    <requirement id="R-038" priority="must" source="FR-038" origin="code" status="active">
      <title>Source health</title>
      <statement>Silver MUST report the current mode, last seen time and last-scan completeness of each source.</statement>
      <verification>
        <criterion>Given probe data, silver reports one row per source: current mode, last seen time and whether the last scan had 60 readings. buffer_depth is always null.</criterion>
      </verification>
      <evidence kind="code" ref="warehouse/dbt/models/silver/silver_source_health.sql"/>
      <evidence kind="doc" ref="docs/03-data-model.md:215"/>
    </requirement>
    <requirement id="R-039" priority="must" source="FR-039" origin="code" status="active">
      <title>Agent cycle</title>
      <statement>The agent MUST run hourly at :11, except in the 03 UTC hour, and MUST poll the warehouse only when Job 1 has a new successful run.</statement>
      <verification>
        <criterion>Given no new successful Job 1 run, when the agent starts at :11, then it does not poll the warehouse.</criterion>
        <criterion>Given a new successful Job 1 run, when the agent starts at :11, then it polls the warehouse.</criterion>
        <criterion>Given the 03 UTC hour, when :11 is reached, then no agent cycle polls.</criterion>
      </verification>
      <evidence kind="code" ref="agent/run.py:poll_gate"/>
      <evidence kind="code" ref="infra/desktop/register-agent-task.ps1:92"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:16"/>
      <evidence kind="doc" ref="docs/07-implementation-plan.md:287"/>
      <evidence kind="test" ref="agent/tests/test_run.py:PollGate"/>
    </requirement>
    <requirement id="R-040" priority="must" source="FR-040" origin="code" status="active">
      <title>Human-first window</title>
      <statement>The agent MUST NOT decide an incident until a later cycle that is at least 30 minutes after it first saw the incident.</statement>
      <verification>
        <criterion>Given a new incident, the agent decides it only in a later cycle and at least 30 minutes after first seeing it.</criterion>
      </verification>
      <evidence kind="code" ref="agent/run.py:first_seen"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:268"/>
      <evidence kind="test" ref="agent/tests/test_run.py:HumanFirst"/>
    </requirement>
    <requirement id="R-041" priority="must" source="FR-041" origin="code" status="active">
      <title>One decision per incident</title>
      <statement>An incident MUST receive at most one deployment record.</statement>
      <verification>
        <criterion>Given a repeated or interrupted cycle, an incident receives at most one deployment record; the next cycle repairs an unmarked incident.</criterion>
      </verification>
      <evidence kind="code" ref="agent/queries.py:write_decision"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:372"/>
      <evidence kind="test" ref="agent/tests/test_queries.py:WriteDecision"/>
    </requirement>
    <requirement id="R-042" priority="must" source="FR-042" origin="code" status="active">
      <title>Deployment constraints</title>
      <statement>The constraint layer MUST reject an illegal deployment with every applicable reason.</statement>
      <verification>
        <criterion>Given a proposed deployment, the constraint layer rejects it with every applicable reason: rank, specialty, party size, availability, fleet limit, ship capacity.</criterion>
      </verification>
      <evidence kind="code" ref="agent/constraints.py:check_deploy"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:144"/>
      <evidence kind="test" ref="agent/tests/test_constraints.py:Order"/>
    </requirement>
    <requirement id="R-043" priority="must" source="FR-043" origin="code" status="active">
      <title>Forced stand-down</title>
      <statement>The agent MUST record a permanent stand-down, without a model call, when severity is below 4.40 or the fleet is full.</statement>
      <verification>
        <criterion>Given severity below 4.40 or a full fleet, the agent records a stand-down without calling the model; the incident is not reconsidered.</criterion>
      </verification>
      <evidence kind="code" ref="agent/constraints.py:forced_stand_down"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:158"/>
      <evidence kind="test" ref="agent/tests/test_constraints.py:ForcedStandDown"/>
    </requirement>
    <requirement id="R-044" priority="must" source="FR-044" origin="code" status="active">
      <title>Bounded model loop</title>
      <statement>The agent MUST make at most 6 model calls per incident, and MUST stand down after more than 2 rejected proposals.</statement>
      <verification>
        <criterion>Given an incident, the agent makes at most 6 model calls; after more than 2 rejected proposals it stands down.</criterion>
      </verification>
      <evidence kind="code" ref="agent/loop.py:decide"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:359"/>
      <evidence kind="test" ref="agent/tests/test_loop.py:Budgets"/>
    </requirement>
    <requirement id="R-045" priority="must" source="FR-045" origin="code" status="active">
      <title>ETA and release</title>
      <statement>A deployment's ETA MUST follow its slowest party member and ship, and its party MUST be released 24 hours after arrival.</statement>
      <verification>
        <criterion>Given an accepted deployment, the ETA follows the slowest party member and the ship; the party is released 24 hours after arrival.</criterion>
      </verification>
      <evidence kind="code" ref="agent/distance.py:party_eta_hours"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:192"/>
      <evidence kind="test" ref="agent/tests/test_distance.py:PartyEta"/>
    </requirement>
    <requirement id="R-046" priority="must" source="FR-046" origin="code" status="active">
      <title>Agent evaluation</title>
      <statement>The agent evaluation MUST pass 24 of 24 fixtures across 3 runs each, with none flaky.</statement>
      <verification>
        <criterion>Given the 24 fixtures, when the evaluation runs each 3 times, then agent/eval_results.md records 24 passed, 0 flaky and 0 failed.</criterion>
        <criterion>Given report_with_injection_attempt, when it runs 3 times, then all 3 runs meet its expected decision class and constraints.</criterion>
      </verification>
      <evidence kind="code" ref="agent/eval_results.md"/>
      <evidence kind="doc" ref="docs/07-implementation-plan.md:289"/>
      <evidence kind="test" ref="agent/tests/test_eval.py:Status"/>
    </requirement>
    <requirement id="R-047" priority="should" source="FR-047" origin="code" status="active">
      <title>Agent heartbeat</title>
      <statement>The agent SHOULD send a success or failure heartbeat (S4) after each cycle.</statement>
      <verification>
        <criterion>Given a finished cycle, the agent pings S4 with success, or with /fail when the cycle failed.</criterion>
      </verification>
      <evidence kind="code" ref="agent/run.py:cycle_ping_kind"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:383"/>
      <evidence kind="test" ref="agent/tests/test_run.py:Pings"/>
    </requirement>
    <requirement id="R-048" priority="must" source="FR-048" origin="code" status="active">
      <title>Intake is local only</title>
      <statement>The intake service MUST accept local requests only.</statement>
      <verification>
        <criterion>Given a request with a foreign Host or Origin, the intake service refuses it; it listens on 127.0.0.1 only.</criterion>
      </verification>
      <evidence kind="code" ref="intake/intake_server.py:_host_ok"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:347"/>
      <evidence kind="test" ref="intake/tests/test_server_http.py:BrowserSafetyTests"/>
    </requirement>
    <requirement id="R-049" priority="must" source="FR-049" origin="code" status="active">
      <title>Report assessment</title>
      <statement>The intake MUST clamp model-inferred relevance and channel values to their valid ranges.</statement>
      <verification>
        <criterion>Given a free-text sighting, the intake asks Gemini for relevance and channel values and clamps them to their valid ranges.</criterion>
      </verification>
      <evidence kind="code" ref="intake/intake_core.py:validate_inference"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:315"/>
      <evidence kind="test" ref="intake/tests/test_inference.py:ClampTests"/>
    </requirement>
    <requirement id="R-050" priority="must" source="FR-050" origin="code" status="active">
      <title>Report accepted only when published</title>
      <statement>The intake MUST report success only after the broker confirms the publish.</statement>
      <verification>
        <criterion>Given an assessed report, the intake answers 200 only after the broker confirms the publish, and 502 when the broker refuses it.</criterion>
        <criterion>Given 8 valid reports from 8 reporters sent at the same moment, when the intake handles them, then each one is answered 200 and published once.</criterion>
      </verification>
      <evidence kind="code" ref="intake/intake_server.py:_assess_and_publish"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:426"/>
      <evidence kind="test" ref="intake/tests/test_server_service.py:ErrorMappingTests"/>
      <evidence kind="test" ref="intake/tests/test_server_http.py:RobustnessTests"/>
    </requirement>
    <requirement id="R-051" priority="must" source="FR-051" origin="code" status="active">
      <title>Repeated reports</title>
      <statement>The intake MUST answer a repeated report_id idempotently, and MUST refuse it when the text differs.</statement>
      <verification>
        <criterion>Given a report_id seen before, the intake returns the stored answer; with different text it answers 409.</criterion>
      </verification>
      <evidence kind="code" ref="intake/intake_server.py:handle_report"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:347"/>
      <evidence kind="test" ref="intake/tests/test_server_service.py:IdempotencyTests"/>
    </requirement>
    <requirement id="R-052" priority="must" source="FR-052" origin="code" status="active">
      <title>Report caps</title>
      <statement>The intake MUST refuse reports beyond 20 per reporter or 200 in total per UTC day.</statement>
      <verification>
        <criterion>Given 20 reports from one reporter or 200 in total in a UTC day, the intake refuses more until the next day.</criterion>
      </verification>
      <evidence kind="code" ref="intake/intake_server.py:_reserve"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:518"/>
      <evidence kind="test" ref="intake/tests/test_server_service.py:CapTests"/>
    </requirement>
    <requirement id="R-053" priority="should" source="FR-053" origin="code" status="active">
      <title>Browser report queue</title>
      <statement>The intake page SHOULD keep an unsent report and retry it up to 5 times within 24 hours.</statement>
      <verification>
        <criterion>Given a network failure, the intake page keeps the report in the browser and retries up to 5 times within 24 hours.</criterion>
      </verification>
      <evidence kind="code" ref="intake/web/queue.js:ReportQueue"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:422"/>
      <evidence kind="test" ref="intake/web/tests/queue.test.js:269"/>
    </requirement>
    <requirement id="R-054" priority="must" source="FR-054" origin="code" status="active">
      <title>Publish to Postgres</title>
      <statement>The publisher MUST copy gold to the serving database only when Job 1 has a new successful run, and MUST refuse a database that holds fixture rows.</statement>
      <verification>
        <criterion>Given a new successful Job 1 run, when the publisher runs at :12, then gold is copied to the serving database.</criterion>
        <criterion>Given no new successful run, when the publisher runs, then it skips.</criterion>
        <criterion>Given a database with fixture rows, when the publisher runs, then it refuses.</criterion>
      </verification>
      <evidence kind="code" ref="serving/publish.py:_run"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:725"/>
      <evidence kind="test" ref="serving/tests/test_publish.py:Skips"/>
    </requirement>
    <requirement id="R-055" priority="must" source="FR-055" origin="code" status="active">
      <title>All-or-nothing publish</title>
      <statement>A failed publish MUST NOT change any serving table or watermark.</statement>
      <verification>
        <criterion>Given a failure in any read or write, the publish changes no serving table and moves no watermark.</criterion>
      </verification>
      <evidence kind="code" ref="serving/pull.py:run_pulls"/>
      <evidence kind="test" ref="serving/tests/test_pull.py:Atomicity"/>
    </requirement>
    <requirement id="R-056" priority="should" source="FR-056" origin="code" status="active">
      <title>Serving retention</title>
      <statement>The publisher SHOULD remove serving readings older than 30 days.</statement>
      <verification>
        <criterion>Given readings older than 30 days, the publish removes them from Postgres.</criterion>
      </verification>
      <evidence kind="code" ref="serving/pull.py:RETENTION"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:729"/>
      <evidence kind="test" ref="serving/tests/test_pull.py:Retention"/>
    </requirement>
    <requirement id="R-057" priority="should" source="FR-057" origin="code" status="active">
      <title>Large pulls</title>
      <statement>The publisher SHOULD fall back to smaller reads for a source above 50,000 rows.</statement>
      <verification>
        <criterion>Given a source above 50,000 rows, the publish falls back to smaller reads for that table.</criterion>
      </verification>
      <evidence kind="code" ref="serving/pull.py:_read_over_the_cap"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:735"/>
      <evidence kind="test" ref="serving/tests/test_pull.py:OverTheCap"/>
    </requirement>
    <requirement id="R-058" priority="must" source="FR-058" origin="code" status="active">
      <title>Warehouse statement limits</title>
      <statement>The publisher MUST refuse non-read warehouse SQL, and MUST stop after 80 statements in a run.</statement>
      <verification>
        <criterion>Given a publish run, the serving client refuses non-read SQL and stops after 80 statements.</criterion>
      </verification>
      <evidence kind="code" ref="serving/statements.py:check_read_only"/>
      <evidence kind="code" ref="serving/publish.py:MAX_PUBLISH_STATEMENTS"/>
      <evidence kind="test" ref="serving/tests/test_statements.py:StatementCap"/>
    </requirement>
    <requirement id="R-059" priority="must" source="FR-059" origin="code" status="active">
      <title>Dashboard backend</title>
      <statement>The dashboard backend MUST serve its documented endpoints to the local host only, from read-only database sessions.</statement>
      <verification>
        <criterion>Given a GET from the local host, the backend serves nine JSON endpoints, a planet endpoint and allow-listed static files, reading Postgres in read-only sessions.</criterion>
      </verification>
      <evidence kind="code" ref="serving/server.py:ROUTES"/>
      <evidence kind="test" ref="serving/tests/test_server.py:Guards"/>
    </requirement>
    <requirement id="R-060" priority="must" source="FR-060" origin="code" status="active">
      <title>Manual deployment</title>
      <statement>A manual deployment MUST pass the same constraints as the agent and be recorded with decided_by user.</statement>
      <verification>
        <criterion>Given an open incident and a legal party, a user deployment passes the agent's constraint code and is recorded with decided_by user.</criterion>
      </verification>
      <evidence kind="code" ref="serving/deploy.py:deploy"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:274"/>
      <evidence kind="test" ref="serving/tests/test_deploy.py:ConstraintLayer"/>
    </requirement>
    <requirement id="R-061" priority="must" source="FR-061" origin="code" status="active">
      <title>Deploy disabled without live data</title>
      <statement>Manual deployment MUST be disabled without a live database and credentials.</statement>
      <verification>
        <criterion>Given a non-live database, fixture rows or missing credentials, the backend answers 503 deploy_disabled.</criterion>
      </verification>
      <evidence kind="code" ref="serving/server.py:disabled_why"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:758"/>
      <evidence kind="test" ref="serving/tests/test_deploy_api.py:Enabled"/>
    </requirement>
    <requirement id="R-062" priority="should" source="FR-062" origin="code" status="active">
      <title>Severity change flag</title>
      <statement>The dashboard SHOULD flag a decided incident whose severity later crosses 4.40 (stand-down) or 12.0 (deploy).</statement>
      <verification>
        <criterion>Given a decided incident whose severity later crosses 4.40 (stand-down) or 12.0 (deploy), the dashboard flags it.</criterion>
      </verification>
      <evidence kind="code" ref="serving/sql/views.sql:32"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:357"/>
      <evidence kind="test" ref="serving/tests/test_views.py:Incidents"/>
    </requirement>
    <requirement id="R-063" priority="must" source="FR-063" origin="code" status="active">
      <title>Dashboard polling</title>
      <statement>The dashboard MUST refresh every 60 s, and MUST back off to at most 600 s while requests fail.</statement>
      <verification>
        <criterion>Given an open dashboard, it refreshes every 60 s and backs off to at most 600 s while requests fail.</criterion>
      </verification>
      <evidence kind="code" ref="dashboard/src/lib/poll.js:nextDelay"/>
      <evidence kind="test" ref="dashboard/tests/lib.test.js:112"/>
    </requirement>
    <requirement id="R-064" priority="must" source="FR-064" origin="code" status="active">
      <title>Demo</title>
      <statement>The demo MUST run on fixture data with deployment off and without live credentials.</statement>
      <verification>
        <criterion>Given Docker, Python and Node, make demo serves the dashboard on fixture data with deploy off and no live credentials.</criterion>
      </verification>
      <evidence kind="code" ref="scripts/demo.py:cmd_up"/>
      <evidence kind="doc" ref="README.md:167"/>
      <evidence kind="test" ref="scripts/tests/test_demo.py:Isolation"/>
    </requirement>
    <requirement id="R-065" priority="must" source="FR-065" origin="code" status="active">
      <title>Frozen AI enrichment</title>
      <statement>A model call alone MUST NOT change an enrichment seed; only a saved response that passes the gate MUST be promoted.</statement>
      <verification>
        <criterion>Given a saved model response that passes the gate, an enrichment script promotes it to a seed; a model call alone never writes a seed.</criterion>
      </verification>
      <evidence kind="code" ref="scripts/enrich_planets.py"/>
      <evidence kind="code" ref="scripts/enrich_common.py:write_sidecar"/>
      <evidence kind="doc" ref="docs/08-ai-enrichment.md:12"/>
    </requirement>
    <requirement id="R-066" priority="must" source="FR-066" origin="code" status="active">
      <title>Scheduled desktop tasks</title>
      <statement>The register scripts MUST set up the bridge, agent and publisher as scheduled tasks that run while the user is logged on.</statement>
      <verification>
        <criterion>Given the register scripts, Windows runs the bridge, agent and publisher as scheduled tasks while the user is logged on.</criterion>
      </verification>
      <evidence kind="code" ref="infra/desktop/register-bridge-task.ps1:133"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:1144"/>
      <evidence kind="test" ref="infra/desktop/register-bridge-task.Tests.ps1"/>
    </requirement>
    <requirement id="R-067" priority="must" source="FR-067" origin="code" status="active">
      <title>One identified outbound path</title>
      <statement>Files API, monitoring, agent and intake requests MUST carry the project User-Agent, and runtime HTTP requests MUST go through ingest/bridge/files_api.py with its TLS context.</statement>
      <verification>
        <criterion>Given a Files API, monitoring, agent or intake request, the project User-Agent is sent.</criterion>
        <criterion>Given the Python sources outside tests, when they are scanned, then only ingest/bridge/files_api.py names urlopen, except the standalone setup script scripts/fetch_swapi.py.</criterion>
        <criterion>Given the project TLS context, when it is built, then partial chains are accepted, and certificate and hostname verification stay on.</criterion>
      </verification>
      <evidence kind="code" ref="ingest/bridge/files_api.py:http_request"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:69"/>
      <evidence kind="test" ref="ingest/tests/test_files_api.py:UserAgentTests"/>
      <evidence kind="test" ref="scripts/tests/test_http_path.py:HttpPath"/>
      <evidence kind="test" ref="ingest/tests/test_files_api.py:SslContextTests"/>
    </requirement>
    <requirement id="R-068" priority="must" source="FR-068" origin="code" status="active">
      <title>Sensitive value guard</title>
      <statement>The guard test MUST fail when a tracked file contains a private address or a string from the local sensitive-strings list.</statement>
      <verification>
        <criterion>Given a private address in a tracked file, when the guard runs, then it fails.</criterion>
        <criterion>Given sensitive-strings.txt in the project folder and one of its strings in a tracked file, when the guard runs, then it fails.</criterion>
        <criterion>Given no sensitive-strings.txt, when the guard runs, then the string check is skipped with a visible reason.</criterion>
        <criterion>Given the repository, when tracked files are listed, then sensitive-strings.txt is absent, is ignored by git, and is still on disk.</criterion>
      </verification>
      <evidence kind="code" ref="sensitive-strings.txt:1"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:815"/>
      <evidence kind="test" ref="edge/tests/test_no_sensitive_addresses.py:MachineIdGuardTests"/>
    </requirement>
    <requirement id="R-069" priority="must" source="FR-069" origin="code" status="active">
      <title>Continuous integration</title>
      <statement>CI in the public mirror MUST run every offline test job on push and publish the dbt docs.</statement>
      <verification>
        <criterion>Given a push to the mirror, CI runs the Python, serving, node, dbt, demo and Pester jobs, and a second workflow publishes the dbt docs.</criterion>
      </verification>
      <evidence kind="code" ref=".github/workflows/ci.yml:22"/>
      <evidence kind="doc" ref="docs/07-implementation-plan.md:361"/>
    </requirement>
    <requirement id="R-077" priority="must" source="user: DEC-13" origin="chat" status="active">
      <title>Live start runbook</title>
      <statement>The documentation MUST give one ordered procedure to start the live system.</statement>
      <verification>
        <criterion>Given a stopped system, when the operator follows the procedure, then its first steps check the Databricks token, the bridge's OAuth secret and the Gemini key before any component starts.</criterion>
        <criterion>Given the procedure is complete, when the operator reaches its last step, then it confirms that a new probe scan is visible on the dashboard.</criterion>
        <criterion>Given a failed check, when the operator reads that step, then it names the corrective action.</criterion>
      </verification>
    </requirement>
    <requirement id="R-078" priority="must" source="user: DEC-13" origin="chat" status="active">
      <title>Live stop runbook</title>
      <statement>The documentation MUST give one ordered procedure to stop the live system without losing buffered events.</statement>
      <verification>
        <criterion>Given a running system, when the operator follows the procedure, then the probe, the three desktop tasks and both Databricks jobs are stopped, paused or disabled and do not restart by themselves.</criterion>
      </verification>
    </requirement>
    <requirement id="R-079" priority="must" source="user: DEC-13" origin="chat" status="active">
      <title>Jobs paused by default</title>
      <statement>The committed definitions of Jobs 1 and 2 MUST be paused by default.</statement>
      <verification>
        <criterion>Given the committed job definitions, when they are deployed, then both schedules are paused.</criterion>
        <criterion>Given the start procedure, when the operator follows it, then both schedules become active at their stated cadence.</criterion>
      </verification>
    </requirement>
    <requirement id="R-080" priority="must" source="user: DEC-1, DEC-3, DEC-4, DEC-6, DEC-9, DEC-10, DEC-11, DEC-12, DEC-15" origin="chat" status="active">
      <title>Documents match the code</title>
      <statement>Current-state documents and code comments MUST match the observed behavior.</statement>
      <verification>
        <criterion>Given the README's core claim, when a reader reads it, then it says: data survives edge and bridge outages with no gaps and no loss; if a cloud outage outlasts the upload retries, events are kept in a local file for recovery.</criterion>
        <criterion>Given any document that states a schedule, when it is read, then Job 1 is every 2 hours at :03 UTC and the agent is hourly at :11.</criterion>
        <criterion>Given doc 05's recompute snippet, when it is compared with the model, then it uses arrival_ts and _gold_built_at.</criterion>
        <criterion>Given the documents, when they are searched, then none presents an item in non_goals as existing or planned, and the desktop is described as the final host.</criterion>
        <criterion>Given audit discrepancies X-01 to X-27, when each cited location is re-read, then the mismatch is gone.</criterion>
      </verification>
    </requirement>
    <requirement id="R-081" priority="must" source="user: DEC-16" origin="chat" status="active">
      <title>Unknown deploy outcome</title>
      <statement>The dashboard MUST report the outcome as unknown when a manual deploy fails after its write may have been sent.</statement>
      <verification>
        <criterion>Given an exception after the write was sent, when the response is shown, then it says the outcome is unknown and does not say that nothing was written.</criterion>
        <criterion>Given an exception before the write was sent, when the response is shown, then it says that nothing was written.</criterion>
      </verification>
    </requirement>
    <requirement id="R-082" priority="must" source="user: DEC-16" origin="chat" status="active">
      <title>merge_result_unknown label</title>
      <statement>The dashboard MUST show merge_result_unknown as a service error.</statement>
      <verification>
        <criterion>Given a merge_result_unknown response, when it is shown, then it is labeled as a service error and not as a constraint rejection.</criterion>
      </verification>
    </requirement>
    <requirement id="R-083" priority="must" source="user: DEC-16" origin="chat" status="active">
      <title>Limit on permanent model errors</title>
      <statement>The agent MUST stop retrying an incident after 3 cycles that ended in a permanent model error for that incident.</statement>
      <verification>
        <criterion>Given an incident with 3 such cycles, when the next cycle runs, then no model call is made for it.</criterion>
        <criterion>Given the third such cycle, when it ends, then the agent logs that it has stopped retrying the incident.</criterion>
      </verification>
    </requirement>
    <requirement id="R-084" priority="must" source="user: DEC-16" origin="chat" status="active">
      <title>Deeply nested messages</title>
      <statement>The bridge MUST send a message that is too deeply nested to parse to the dead-letter file.</statement>
      <verification>
        <criterion>Given such a message, when it arrives, then it is in the dead-letter file, is acknowledged, and the bridge processes the next message.</criterion>
      </verification>
    </requirement>
    <requirement id="R-085" priority="must" source="user: DEC-16" origin="chat" status="active">
      <title>Agent limit argument</title>
      <statement>The agent MUST reject a --limit value below 1.</statement>
      <verification>
        <criterion>Given --limit 0 or a negative value, when the agent starts, then it exits non-zero with a message that names the argument, before any network call.</criterion>
      </verification>
    </requirement>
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
  </requirements>
  <data_contracts>
    <contract id="DC-01" external="true">MQTT event envelope, JSON, schema_version 1: event_id (ULID), source_id, source_type (probe or report), schema_version, event_time (ISO 8601 UTC), mode, scan_id, sector_id, is_synthetic, synthetic_ingest_ts, payload. Topics: force/telemetry/{source}, force/control/probe-01.
      <evidence kind="code" ref="edge/forcesim/envelope.py:make_envelope"/>
      <evidence kind="code" ref="intake/intake_core.py:build_envelope"/>
    </contract>
    <contract id="DC-02" external="true">Landing files: NDJSON, one event per line, /Volumes/force/raw/telemetry/dt=/hh=/{source_id}-{ulid}.ndjson. Never overwritten; no retention rule found in code.
      <evidence kind="code" ref="ingest/bridge/bridge.py:upload"/>
    </contract>
    <contract id="DC-03" external="false">force.bronze.events: envelope columns, payload VARIANT, dt, hh, _source_file, _ingest_ts, _file_modified_ts, _rescued_data; partitioned by dt; append only.
      <evidence kind="code" ref="ingest/autoloader_bronze.py:46"/>
    </contract>
    <contract id="DC-04" external="false">force.gold.deployment, owned by the agent, not dbt: deployment_id, disturbance_id, decided_by (yoda_agent or user), decision, jedi_ids, starship_id, eta_hours, released_at, rationale, context_snapshot, signature_at_decision, model, decision_latency_ms, guardrail_overrides, decided_at.
      <evidence kind="code" ref="agent/run.py:build_row"/>
      <evidence kind="code" ref="agent/sql/create_deployment.sql"/>
    </contract>
    <contract id="DC-05" external="false">Local Postgres schema serving: 12 tables plus views. Readings and rejects kept 30 days; publish_log is never trimmed.
      <evidence kind="code" ref="serving/sql/schema.sql"/>
      <evidence kind="code" ref="serving/pull.py:RETENTION"/>
    </contract>
    <contract id="DC-06" external="true">Dashboard API on 127.0.0.1:8081: GET /api/health, meta, galaxy, signatures, source-health, ingest-lag, rejections, incidents, deployments, plus a planet endpoint. POST /api/deploy takes exactly disturbance_id, jedi_ids, starship_id, rationale, with an X-Deploy-Token header.
      <evidence kind="code" ref="serving/server.py:ROUTES"/>
      <evidence kind="code" ref="serving/server.py:_deploy_post"/>
    </contract>
    <contract id="DC-07" external="true">Intake API on 127.0.0.1:8080: POST /api/report (body up to 128 KB, text up to 8,000 characters), GET /api/sectors, GET recent reports. Success returns event_id, event_time, relevance and the inferred values.
      <evidence kind="code" ref="intake/intake_core.py:public_response"/>
      <evidence kind="code" ref="intake/intake_server.py:_post_report"/>
    </contract>
    <contract id="DC-08" external="false">Dead-letter file: NDJSON records of reason, received_utc, raw. No retention and no consumer.
      <evidence kind="code" ref="ingest/bridge/bridge.py:_dead_letter"/>
    </contract>
    <contract id="DC-09" external="false">Seeds: dim_sector, dim_jedi, dim_starship, fault_injection_20261007, phase0_seed. Enriched seeds carry a .provenance.json sidecar. phase0_seed goes with the cleanup in to_delete.
      <evidence kind="code" ref="warehouse/dbt/seeds/_seeds.yml"/>
    </contract>
  </data_contracts>
  <non_goals>
    <item>Whole pipeline on local Postgres: make demo already covers a run without credentials.</item>
    <item>make seed and make inject: never implemented; probe_ctl.py already injects signatures.</item>
    <item>Weekly maintenance job (Job 3): little value for a system that is usually off.</item>
    <item>Dimension refresh job (Job 4): the SWAPI data does not change.</item>
    <item>Bridge HTTP health endpoint: the S1 and S3 heartbeats cover it.</item>
    <item>Cloud-hosted broker and bridge with TLS: the desktop is the final host.</item>
    <item>dim_species: no model uses it.</item>
    <item>Replay tool for dead-lettered events: the README claim is narrowed instead.</item>
    <item>Reconsidering incidents stood down because the fleet was full: kept as a documented limit.</item>
    <item>Start and stop scripts: a runbook is enough.</item>
    <item>Git history cleanup for sensitive-strings.txt: the user confirmed the value is the Pi's local name, which is not sensitive.</item>
  </non_goals>
  <later>
    <item priority="later">Code cleanup of every to_delete entry, in a separate session (DEC-10, DEC-14).</item>
  </later>
  <constraints>
    <constraint basis="observed" area="environment">Databricks Free Edition with a daily compute quota; Job 1 was slowed to every 2 hours for that reason.
      <evidence kind="code" ref="resources/force_pipeline.job.yml:66"/>
    </constraint>
    <constraint basis="observed" area="environment">Bridge, agent and publisher need a logged-on Windows desktop and run from the working tree.
      <evidence kind="code" ref="infra/desktop/register-bridge-task.ps1:133"/>
    </constraint>
    <constraint basis="observed" area="environment">The probe runs under systemd on a Raspberry Pi with Restart=always.
      <evidence kind="code" ref="infra/pi/force-probe.service:35"/>
    </constraint>
    <constraint basis="observed" area="technical">Volume: 60 events per scan; the broker queues up to 50,000 messages and expires an absent session after 10 days.
      <evidence kind="code" ref="infra/mosquitto/mosquitto.lan.conf:32"/>
    </constraint>
    <constraint basis="observed" area="technical">The agent and publisher skip 03:xx UTC, reserved for the quota reset and Job 2.
      <evidence kind="code" ref="serving/publish.py:QUOTA_WINDOW_HOUR_UTC"/>
    </constraint>
    <constraint basis="observed" area="technical">Each job task is limited to 2,400 s, the agent task to 45 minutes and the publisher task to 30 minutes.
      <evidence kind="code" ref="resources/force_pipeline.job.yml:81"/>
    </constraint>
    <constraint basis="observed" area="technical">The recursive cooldown walk is limited to 500 levels.
      <evidence kind="code" ref="warehouse/dbt/dbt_project.yml:48"/>
    </constraint>
    <constraint basis="observed" area="technical">Web services bind to 127.0.0.1 only.
      <evidence kind="code" ref="serving/server.py:33"/>
    </constraint>
    <constraint basis="observed" area="working">JiveRepo is the development home; a push to main mirrors this folder to its own GitHub repo, where CI runs.
      <evidence kind="doc" ref="docs/07-implementation-plan.md:357"/>
    </constraint>
    <constraint basis="given" area="environment">The live system is off by default and runs only for a live demonstration.</constraint>
    <constraint basis="given" area="working">The user runs every git command, including untracking files.</constraint>
    <constraint basis="given" area="working">Keep ingest/phase2_checkpoint.sql, phase5_checkpoint.sql, phase6_checkpoint.sql, phase7_checkpoint.sql and job1_quota_watch.sql as historical evidence (user decision, 2026-12-26). They are run by hand and are not dead code.</constraint>
    <constraint basis="observed" area="working">The project's engineering log is docs/ENGINEERING-LOG.md (hyphen). Continue that file; do not open a second one.</constraint>
  </constraints>
  <assumptions_and_debt>
    <assumption status="open">The probe has been silent since 2026-12-12 because the live system is off. The user said it is not running; the cause on the Pi was not checked.</assumption>
    <assumption status="open">An incident that R-083 stops retrying stays undecided, so a user can still deploy to it by hand.</assumption>
    <assumption status="open">R-085 rejects values below 1 only; no upper bound was requested.</assumption>
    <assumption status="confirmed">The value in sensitive-strings.txt is the local name of the Raspberry Pi and is not sensitive.</assumption>
    <debt severity="high" area="auth">The Databricks token was documented to expire 2026-12-23. Local logs show HTTP 403 on every Jobs API call since 2026-12-23T01:11Z. No rotation is recorded.
      <evidence kind="doc" ref="docs/05-platform-setup.md:1464"/>
      <evidence kind="code" ref="logs/serve.log"/>
    </debt>
    <debt severity="high" area="auth">The bridge's OAuth secret was documented to expire 2026-12-25 13:59Z. It is untested since, because no data arrives. If it has lapsed, the first new upload is dead-lettered.
      <evidence kind="doc" ref="docs/05-platform-setup.md:1477"/>
      <evidence kind="code" ref="ingest/bridge/bridge.py:_fail"/>
    </debt>
    <debt severity="high" area="io">No file has landed since 2026-12-12T18:02:42Z. The bridge is connected and logs received=0, so S1 stays healthy; only S3 can show it.
      <evidence kind="code" ref="logs/bridge.log.1"/>
      <evidence kind="code" ref="ingest/bridge/monitor.py:tick"/>
    </debt>
    <debt severity="high" area="io">A lasting upload failure acknowledges events after writing them to a local file that nothing reads back.
      <evidence kind="code" ref="ingest/bridge/bridge.py:_fail"/>
    </debt>
    <debt severity="medium" area="auth">MQTT passwords cross the LAN without TLS (documented as accepted for staging).
      <evidence kind="code" ref="infra/mosquitto/mosquitto.lan.conf:16"/>
    </debt>
    <debt severity="medium" area="auth">The read-only publisher and the writing deploy path share one Databricks token; a keyword check is the only barrier.
      <evidence kind="code" ref="serving/statements.py:check_read_only"/>
    </debt>
    <debt severity="medium" area="state">Incidents that arrive while the fleet is full are stood down permanently (documented as known).
      <evidence kind="code" ref="agent/constraints.py:forced_stand_down"/>
    </debt>
    <debt severity="medium" area="schema">The cooldown walk covers all history, so depth and cost grow without a bound until the 500 limit.
      <evidence kind="code" ref="warehouse/dbt/models/gold/gold_disturbance.sql:42"/>
    </debt>
    <debt severity="medium" area="schema">assert_baseline_probe_only is excluded from Job 1 and runs in no scheduled job.
      <evidence kind="code" ref="resources/force_pipeline.job.yml:110"/>
    </debt>
    <debt severity="low" area="auth">Any local process can read the deploy token (documented as accepted).
      <evidence kind="code" ref="serving/server.py:DeployService"/>
    </debt>
    <debt severity="low" area="io">Errors are swallowed in best-effort writes: start stamp, Job 1 run file, on_landed callback.
      <evidence kind="code" ref="agent/run.py:write_start_stamp"/>
      <evidence kind="code" ref="ingest/bridge/bridge.py:_uploaded"/>
    </debt>
    <debt severity="low" area="state">If the intake report log cannot be written, the report is still published and answered 200, but its caps and repeat detection miss it.
      <evidence kind="code" ref="intake/intake_server.py:_assess_and_publish"/>
    </debt>
    <debt severity="low" area="state">publish_log and agent_decisions.ndjson grow without trimming.
      <evidence kind="code" ref="agent/run.py:append_ndjson"/>
      <evidence kind="code" ref="serving/publish.py:write_row"/>
    </debt>
  </assumptions_and_debt>
  <open_questions>
    <question blocks="nothing">Has the Databricks token been rotated, and is the bridge's OAuth secret still valid? Resolve at the next live start (R-077).</question>
    <question blocks="nothing">Has the Gemini key in .env.agent and .env.intake been replaced? SP-003 found that an invalid key caused the http_400 errors of 2026-12-22 and 2026-12-23. Resolve at the next live start (R-077).</question>
  </open_questions>
  <change_log>
    <entry version="1.0" date="2026-12-26" r_ids="R-001 to R-069, R-077 to R-085">First reconciled spec, from the codebase audit and 17 user decisions. There was no chat spec.</entry>
    <entry version="1.1" date="2026-12-26" r_ids="R-067, R-086 to R-089">Stage 6 follow-up, FU-004 to FU-010: restated the Gemini error question, amended R-067, added R-086 to R-089 and one constraint.</entry>
    <entry version="1.2" date="2026-12-26" r_ids="R-050">Stage 6 follow-up, FU-017: added the criterion for 8 reports sent at the same moment.</entry>
  </change_log>
  <components>
    <component class="required" requirement="R-001" ref="edge/probe/runtime.py">Probe runtime, with buffer, clock, modes, faults, control and publisher modules<evidence>Pi unit runs probe_sim.py --live (infra/pi/force-probe.service:34); 11 probe test files</evidence></component>
    <component class="required" requirement="R-012" ref="edge/forcesim">Simulation library<evidence>Used by the probe, the backfill and the threshold analysis</evidence></component>
    <component class="required" requirement="R-013" ref="edge/backfill.py">Backfill generator and uploader<evidence>Calls upload_tree_parallel; manifest committed and tested</evidence></component>
    <component class="required" requirement="R-016" ref="ingest/bridge">Bridge, upload, Files API client, monitor<evidence>ForceBridge entry point (register-bridge-task.ps1:119); files_api is also imported by agent, intake and serving</evidence></component>
    <component class="required" requirement="R-025" ref="ingest/autoloader_bronze.py">Auto Loader notebook<evidence>Job 1 task ingest_bronze (force_pipeline.job.yml:77)</evidence></component>
    <component class="required" requirement="R-026" ref="resources">Databricks job definitions for Jobs 1 and 2<evidence>Two .job.yml files; both UNPAUSED</evidence></component>
    <component class="required" requirement="R-028" ref="warehouse/dbt/models/silver">Silver models<evidence>Built by Job 1's dbt build</evidence></component>
    <component class="required" requirement="R-035" ref="warehouse/dbt/models/gold">Gold models<evidence>Built by Jobs 1 and 2; read by agent/queries.py and serving/pull.py</evidence></component>
    <component class="required" requirement="R-042" ref="agent/constraints.py">Constraint layer<evidence>Called by the agent loop and serving/deploy.py</evidence></component>
    <component class="required" requirement="R-039" ref="agent/run.py">Agent cycle, with loop, Gemini client, SQL client, seen store<evidence>ForceAgent entry point (register-agent-task.ps1:96)</evidence></component>
    <component class="required" requirement="R-046" ref="agent/eval.py">Agent evaluation runner and 24 fixtures<evidence>agent/eval_results.md; test_eval.py</evidence></component>
    <component class="required" requirement="R-049" ref="intake/intake_server.py">Intake service and web page<evidence>Entry point per docs/04-edge-simulators.md:518; 384 Python and 205 node tests</evidence></component>
    <component class="required" requirement="R-054" ref="serving/publish.py">Postgres publisher<evidence>ForceServe entry point (register-serve-task.ps1:96)</evidence></component>
    <component class="required" requirement="R-059" ref="serving/server.py">Dashboard backend and manual deploy<evidence>Imports serving/deploy.py; test_server.py, test_deploy_api.py</evidence></component>
    <component class="required" requirement="R-063" ref="dashboard/src">React dashboard<evidence>Built to dashboard/dist and served by serving/server.py</evidence></component>
    <component class="required" requirement="R-064" ref="scripts/demo.py">Demo runner<evidence>Makefile:12-19; CI job demo</evidence></component>
    <component class="required" requirement="R-065" ref="scripts/enrich_common.py">Enrichment scripts, SWAPI fetch, provenance rebuild<evidence>Produced the committed seeds and sidecars; no behavior tests</evidence></component>
    <component class="required" requirement="R-066" ref="infra/desktop">Task registration scripts<evidence>3 scripts, 72 Pester It blocks</evidence></component>
    <component class="required" requirement="R-069" ref=".github/workflows">CI and docs workflows<evidence>Six CI jobs; run only in the mirror</evidence></component>
    <component class="incidental" requirement="R-018" ref="ingest/bridge/bridge.py:new_ulid">ULID encoder, one of five copies<evidence>Also in edge/forcesim/envelope.py, agent/ulid.py, intake/intake_core.py, intake/web/ulid.js</evidence></component>
    <component class="incidental" requirement="R-021" ref="agent/lock.py:InstanceLock">Instance lock, one of two copies<evidence>Other copy at ingest/bridge/bridge.py:804</evidence></component>
    <component class="incidental" requirement="R-024" ref="ingest/bridge/bridge.py:read_env_file">Env-file parser, one of six<evidence>Others: read_mqtt_env_file, agent/config.py, serving/config.py, two in intake/</evidence></component>
    <component class="incidental" requirement="R-049" ref="scripts/gemini_client.py">Gemini client, one of three<evidence>Others: agent/gemini.py, intake/intake_core.py</evidence></component>
    <component class="incidental" requirement="R-066" ref="infra/desktop/register-serve-task.ps1">Near-duplicate of the agent registration script<evidence>Same structure and line positions; differs in name, time, limit and entry point</evidence></component>
    <component class="incidental" requirement="R-042" ref="serving/deploy.py:MAX_PARTY">Party limit, repeated in four places<evidence>agent/constraints.py, agent/tools.py, serving/deploy.py, dashboard/src/lib/deploy.js</evidence></component>
    <component class="incidental" requirement="R-062" ref="serving/sql/views.sql:6">Thresholds and epoch repeated as SQL literals<evidence>Comments name the Python originals; test_views.py Parity</evidence></component>
    <component class="incidental" requirement="R-059" ref="serving/jobs.py">Thin re-export of the agent's Job 1 lookup<evidence>Read in full; no logic of its own</evidence></component>
    <component class="incidental" requirement="R-050" ref="intake/intake_core.py:make_report_envelope">Wrapper over assess_report<evidence>Grep: called by intake/e2e_report.py and tests only</evidence></component>
    <component class="incidental" requirement="R-005" ref="edge/probe/runtime.py:trace">In-memory trace of ticks<evidence>Grep: appended in production, read only by tests and edge/tests/outage_trace.py</evidence></component>
    <component class="speculative" requirement="none" ref="agent/constraints.py:open_jedi_ids">Fleet availability sets (also open_starship_ids)<evidence>Always empty in production; the availability queries already exclude busy units</evidence></component>
    <component class="speculative" requirement="none" ref="warehouse/dbt/macros/epoch_seconds.sql:12">dbt local target branches<evidence>Both macros raise a compiler error on any non-Databricks target</evidence></component>
    <component class="speculative" requirement="R-038" ref="dashboard/src/lib/health.js:17">Buffer depth display<evidence>Constant "n/a"; the column is always null</evidence></component>
    <component class="speculative" requirement="none" ref="warehouse/dbt/dbt_project.yml:23">enable_streaming_check flag and phase0 models, seed and streaming check<evidence>Grep: used only by phase0 and scripts/check_platform.py; the two phase0 models are still in CI's 12-model count</evidence></component>
    <component class="speculative" requirement="none" ref="scripts/check_platform.py">Phase 0 platform probe<evidence>Grep: no caller; exempted by name in scripts/tests/test_http_path.py:21</evidence></component>
    <component class="speculative" requirement="R-065" ref="scripts/check_gate_parity.py">Parity check between enrichment gate and SQL analyses<evidence>Grep: named only in comments; run by no test, Make target or CI job</evidence></component>
    <component class="dead" requirement="none" ref="Makefile:21">seed target (also inject at Makefile:92)<evidence>Both print "not implemented" and exit 1</evidence></component>
    <component class="dead" requirement="none" ref="agent/queries.py:create_deployment">DDL builder<evidence>Grep: called only by tests; agent/ddl.py:create_deployment_table is the live path</evidence></component>
    <component class="dead" requirement="none" ref="ingest/bridge/upload.py:upload_tree">Serial tree upload<evidence>Grep: called only by ingest/tests/test_backfill_upload.py; the backfill uses upload_tree_parallel</evidence></component>
    <component class="dead" requirement="none" ref="agent/loop.py:MAX_MODEL_CALLS_PER_RUN">Per-run call limit constant<evidence>Grep: asserted by a test; agent/run.py:429 uses the literal 20</evidence></component>
    <component class="dead" requirement="none" ref="warehouse/dbt/dbt_project.yml:24">anomaly_threshold var<evidence>Grep: read by no model or macro, only by a parity test</evidence></component>
    <component class="incidental" requirement="R-060" ref="dashboard/src/lib/deploy.js:isSelectable">Selectability check that never disables a unit<evidence>Called twice by DeployForm.jsx; returns true for any item, busy or free</evidence></component>
    <component class="dead" requirement="none" ref="scripts/gemini_probe.py">One-off model probe<evidence>Grep: referenced only by its own usage text and one comment</evidence></component>
  </components>
  <decisions>
    <decision id="DEC-1" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="R-020, R-080, FR-020, X-01">Keep dead-lettering after a final upload failure; narrow the README's no-loss claim.</decision>
    <decision id="DEC-2" bucket="DIRECT_CONFLICT" choice="CUSTOM" refs="R-068, FR-068, X-03">Leave sensitive-strings.txt where it is, untrack and ignore it, and make the guard read that copy. Value confirmed not sensitive.</decision>
    <decision id="DEC-3" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="R-026, R-080, FR-026, X-04">Job 1 stays at every 2 hours at :03 UTC; correct the documents.</decision>
    <decision id="DEC-4" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="R-039, R-080, FR-039, X-05">The agent stays at :11; correct the documents.</decision>
    <decision id="DEC-5" bucket="DIRECT_CONFLICT" choice="USE DOC" refs="R-046, FR-046, X-15">Require 24 of 24 fixtures; fix the prompt or the fixture.</decision>
    <decision id="DEC-6" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="R-037, R-080, FR-037, X-13">Update doc 05's recompute snippet to match the model.</decision>
    <decision id="DEC-7" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="FR-001, FR-007, FR-010, FR-015, FR-016, FR-018, FR-048, FR-049, FR-050, FR-051, FR-052, FR-059, FR-060, FR-061">Keep all 14 behaviors that touch an external contract.</decision>
    <decision id="DEC-8" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST (42), KEEP-SHOULD (7)" refs="FR-002, FR-003, FR-004, FR-005, FR-006, FR-008, FR-009, FR-011, FR-012, FR-013, FR-014, FR-017, FR-019, FR-021, FR-022, FR-023, FR-024, FR-025, FR-027, FR-028, FR-029, FR-030, FR-031, FR-032, FR-033, FR-034, FR-035, FR-036, FR-038, FR-040, FR-041, FR-042, FR-043, FR-044, FR-045, FR-047, FR-053, FR-054, FR-055, FR-056, FR-057, FR-058, FR-062, FR-063, FR-064, FR-065, FR-066, FR-067, FR-069">SHOULD: FR-008, FR-023, FR-047, FR-053, FR-056, FR-057, FR-062. All others MUST.</decision>
    <decision id="DEC-9" bucket="MISSING_IN_CODE" choice="OUT" refs="FR-070, X-06">No full local pipeline; remove it from the documents.</decision>
    <decision id="DEC-10" bucket="MISSING_IN_CODE" choice="OUT" refs="FR-071, X-07">Remove make seed and make inject, and their documentation.</decision>
    <decision id="DEC-11" bucket="MISSING_IN_CODE" choice="OUT" refs="FR-072, FR-073, X-08, X-09">No Job 3 or Job 4; remove them from the documents.</decision>
    <decision id="DEC-12" bucket="MISSING_IN_CODE" choice="OUT" refs="FR-074, FR-075, FR-076, X-10, X-11, X-12">No health endpoint, cloud host with TLS, or dim_species; the desktop is the final host.</decision>
    <decision id="DEC-13" bucket="MISSING_IN_CODE" choice="BUILD NOW" refs="R-077, R-078, R-079">Runbook to start and stop the live system; job definitions paused by default.</decision>
    <decision id="DEC-14" bucket="UNDOCUMENTED_IN_CODE" choice="DELETE ALL, in a separate cleanup session" refs="to_delete">11 speculative and dead components, noted in docs/ENGINEERING-LOG.md now.</decision>
    <decision id="DEC-15" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="R-080, X-02, X-12, X-14, X-16 to X-27">Correct the 15 remaining documents and comments to match the code.</decision>
    <decision id="DEC-16" bucket="UNDOCUMENTED_IN_CODE" choice="CUSTOM" refs="R-081, R-082, R-083, R-084, R-085">Fix 5 known defects; carry the other debt.</decision>
    <decision id="DEC-17" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP CODE" refs="R-043, FR-043">Fleet-full stand-downs stay permanent, as a documented limit.</decision>
  </decisions>
  <execution_directives>
    <to_build>
      <ref id="R-046"/>
      <ref id="R-068"/>
      <ref id="R-077"/>
      <ref id="R-078"/>
      <ref id="R-079"/>
      <ref id="R-080"/>
      <ref id="R-081"/>
      <ref id="R-082"/>
      <ref id="R-083"/>
      <ref id="R-084"/>
      <ref id="R-085"/>
    </to_build>
    <!-- Run in a separate cleanup session. Re-confirm that each item is unused first. Remove tests that cover only these items. Removing the Phase 0 models changes CI's 12-model count. -->
    <to_delete>
      <item ref="agent/constraints.py:open_jedi_ids" evidence="Always empty in production; the availability queries already exclude busy units">Fleet availability sets (also open_starship_ids)</item>
      <item ref="warehouse/dbt/macros/epoch_seconds.sql:12" evidence="Both macros raise a compiler error on any non-Databricks target">dbt local target branches</item>
      <item ref="dashboard/src/lib/health.js:17" evidence='Constant "n/a"; the column is always null'>Buffer depth display</item>
      <item ref="warehouse/dbt/dbt_project.yml:23" evidence="Grep: used only by phase0 and scripts/check_platform.py; the two phase0 models are still in CI's 12-model count">enable_streaming_check flag and phase0 models, seed and streaming check</item>
      <item ref="scripts/check_platform.py" evidence="Grep: no caller; exempted by name in scripts/tests/test_http_path.py:21">Phase 0 platform probe</item>
      <item ref="scripts/check_gate_parity.py" evidence="Grep: named only in comments; run by no test, Make target or CI job">Parity check between enrichment gate and SQL analyses</item>
      <item ref="Makefile:21" evidence='Both print "not implemented" and exit 1'>seed target (also inject at Makefile:92)</item>
      <item ref="agent/queries.py:create_deployment" evidence="Grep: called only by tests; agent/ddl.py:create_deployment_table is the live path">DDL builder</item>
      <item ref="ingest/bridge/upload.py:upload_tree" evidence="Grep: called only by ingest/tests/test_backfill_upload.py; the backfill uses upload_tree_parallel">Serial tree upload</item>
      <item ref="agent/loop.py:MAX_MODEL_CALLS_PER_RUN" evidence="Grep: asserted by a test; agent/run.py:429 uses the literal 20">Per-run call limit constant</item>
      <item ref="warehouse/dbt/dbt_project.yml:24" evidence="Grep: read by no model or macro, only by a parity test">anomaly_threshold var</item>
      <item ref="scripts/gemini_probe.py" evidence="Grep: referenced only by its own usage text and one comment">One-off model probe</item>
    </to_delete>
    <invariants_to_preserve>
      <ref id="R-001"/>
      <ref id="R-002"/>
      <ref id="R-003"/>
      <ref id="R-004"/>
      <ref id="R-005"/>
      <ref id="R-006"/>
      <ref id="R-007"/>
      <ref id="R-008"/>
      <ref id="R-009"/>
      <ref id="R-010"/>
      <ref id="R-011"/>
      <ref id="R-012"/>
      <ref id="R-013"/>
      <ref id="R-014"/>
      <ref id="R-015"/>
      <ref id="R-016"/>
      <ref id="R-017"/>
      <ref id="R-018"/>
      <ref id="R-019"/>
      <ref id="R-020"/>
      <ref id="R-021"/>
      <ref id="R-022"/>
      <ref id="R-023"/>
      <ref id="R-024"/>
      <ref id="R-025"/>
      <ref id="R-026"/>
      <ref id="R-027"/>
      <ref id="R-028"/>
      <ref id="R-029"/>
      <ref id="R-030"/>
      <ref id="R-031"/>
      <ref id="R-032"/>
      <ref id="R-033"/>
      <ref id="R-034"/>
      <ref id="R-035"/>
      <ref id="R-036"/>
      <ref id="R-037"/>
      <ref id="R-038"/>
      <ref id="R-039"/>
      <ref id="R-040"/>
      <ref id="R-041"/>
      <ref id="R-042"/>
      <ref id="R-043"/>
      <ref id="R-044"/>
      <ref id="R-045"/>
      <ref id="R-047"/>
      <ref id="R-048"/>
      <ref id="R-049"/>
      <ref id="R-050"/>
      <ref id="R-051"/>
      <ref id="R-052"/>
      <ref id="R-053"/>
      <ref id="R-054"/>
      <ref id="R-055"/>
      <ref id="R-056"/>
      <ref id="R-057"/>
      <ref id="R-058"/>
      <ref id="R-059"/>
      <ref id="R-060"/>
      <ref id="R-061"/>
      <ref id="R-062"/>
      <ref id="R-063"/>
      <ref id="R-064"/>
      <ref id="R-065"/>
      <ref id="R-066"/>
      <ref id="R-067"/>
      <ref id="R-069"/>
      <ref id="R-086"/>
      <ref id="R-087"/>
      <ref id="R-088"/>
      <ref id="R-089"/>
      <ref id="DC-01"/>
      <ref id="DC-02"/>
      <ref id="DC-03"/>
      <ref id="DC-04"/>
      <ref id="DC-05"/>
      <ref id="DC-06"/>
      <ref id="DC-07"/>
      <ref id="DC-08"/>
      <ref id="DC-09"/>
    </invariants_to_preserve>
  </execution_directives>
  <gate_report stage="reconciler" date="2026-12-26">
    <check n="1" result="pass">DEC-1 to DEC-17 are answered.</check>
    <check n="2" result="pass">T2, public.</check>
    <check n="3" result="pass">Script-checked: 78 requirements, each with a priority, a matching keyword and a criterion.</check>
    <check n="4" result="pass">All 76 audit requirements, 42 components, 9 contracts, 18 debts and 27 discrepancies are placed; 5 debts became R-081 to R-085.</check>
    <check n="5" result="pass">Script-checked: every directive ID resolves.</check>
    <check n="6" result="na">There was no chat spec, so there are no chat R-IDs.</check>
    <summary>Reconciled from the audit alone. The project is a public, finished showcase at T2 that runs live on demand. All 69 behaviors found in the code are kept (62 MUST, 7 SHOULD); two of them change: the evaluation bar rises to 24 of 24, and the sensitive-string guard reads an untracked local file. Nine requirements are new: start and stop runbooks, paused jobs, document corrections and five defect fixes. Seven documented-only items are out. Deferred: deletion of 12 speculative or dead entries to a separate cleanup session, and two questions about credentials and Gemini errors to the next live start. Removal evidence comes from the audit and was not re-checked here.</summary>
  </gate_report>
</requirements_spec>

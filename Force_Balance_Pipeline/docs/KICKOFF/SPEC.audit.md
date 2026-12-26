<requirements_spec source="codebase_audit" version="0.1" project="Force_Balance_Pipeline">
  <goal>
    <idea>A Star Wars-themed streaming ETL portfolio project: simulated Force telemetry for 60 planets flows from a Raspberry Pi through MQTT and Databricks to detected incidents, agent or user deployments, and a dashboard (README.md:7).</idea>
    <problem>Demonstrates an end-to-end pipeline that is meant to survive edge, bridge and cloud outages (README.md:7-9). Its audience is implied by "portfolio project"; no document names the intended reader or a user need beyond that.</problem>
    <success>README.md:9 states the core claim: data survives edge, bridge and cloud outages with no gaps and no loss. docs/07-implementation-plan.md gives a checkpoint per phase.</success>
    <actors>
      <actor>Raspberry Pi probe (probe-01)</actor>
      <actor>Reporter using the browser intake page</actor>
      <actor>Dashboard user deploying Jedi by hand</actor>
      <actor>Yoda agent (ForceAgent scheduled task, Gemini)</actor>
      <actor>Operator (probe_ctl.py, deploy.sh, credential rotation)</actor>
      <actor>External services: Mosquitto, Databricks, Gemini, Healthchecks, SWAPI, GitHub Actions</actor>
    </actors>
  </goal>
  <tier>unset</tier>
  <requirements>
    <requirement id="FR-001" priority="unset" source="codebase" confidence="confirmed">
      <title>Probe sweep</title>
      <statement>Given a UTC 15-minute boundary (hourly in STEALTH), the probe takes one reading for each of 60 planets, all sharing one scan_id.</statement>
      <evidence kind="code" ref="edge/probe/runtime.py:_scan"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:27"/>
      <evidence kind="test" ref="edge/tests/test_probe_runtime.py:SteadyStateTests"/>
    </requirement>
    <requirement id="FR-002" priority="unset" source="codebase" confidence="confirmed">
      <title>Clock gate</title>
      <statement>Given a clock that is not synced or has moved backwards, the probe skips the due scan and logs the skip.</statement>
      <evidence kind="code" ref="edge/probe/clock.py:ClockGate"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:34"/>
      <evidence kind="test" ref="edge/tests/test_probe_runtime.py:ClockGateTests"/>
    </requirement>
    <requirement id="FR-003" priority="unset" source="codebase" confidence="confirmed">
      <title>Write-ahead buffer</title>
      <statement>Given a new reading, the probe stores it in SQLite before publishing and deletes it only after the broker acknowledges it.</statement>
      <evidence kind="code" ref="edge/probe/buffer.py:delete"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:265"/>
      <evidence kind="test" ref="edge/tests/test_probe_runtime.py:WriteAheadTests"/>
    </requirement>
    <requirement id="FR-004" priority="unset" source="codebase" confidence="confirmed">
      <title>Buffer overflow</title>
      <statement>Given 100,000 buffered rows, the probe drops the oldest rows and emits a buffer_overflow event.</statement>
      <evidence kind="code" ref="edge/probe/buffer.py:DEFAULT_CAP"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:281"/>
      <evidence kind="test" ref="edge/tests/test_probe_runtime.py:OverflowTests"/>
    </requirement>
    <requirement id="FR-005" priority="unset" source="codebase" confidence="confirmed">
      <title>Mode transitions</title>
      <statement>Given a lost link or no acknowledgement for 30 s, the probe enters DISCONNECTED and keeps scanning into its buffer; on return it enters BURST, then CONNECTED.</statement>
      <evidence kind="code" ref="edge/probe/modes.py:ModeController"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:201"/>
      <evidence kind="test" ref="edge/tests/test_probe_modes.py:TransitionTests"/>
    </requirement>
    <requirement id="FR-006" priority="unset" source="codebase" confidence="confirmed">
      <title>Burst drain</title>
      <statement>Given a backlog and a restored link, the probe publishes oldest first in batches of 500 with a 10 s pause between batches.</statement>
      <evidence kind="code" ref="edge/probe/runtime.py:_drain"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:227"/>
      <evidence kind="test" ref="edge/tests/test_probe_outage.py:DrainInBatchesOfFiveHundredTests"/>
    </requirement>
    <requirement id="FR-007" priority="unset" source="codebase" confidence="confirmed">
      <title>Stealth readings</title>
      <statement>Given STEALTH mode, the probe reports only dark_side_activity and battery; the midichlorian and kyber channels are null.</statement>
      <evidence kind="code" ref="edge/forcesim/envelope.py:stealth_payload"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:248"/>
      <evidence kind="test" ref="edge/tests/test_probe_runtime.py:StealthTests"/>
    </requirement>
    <requirement id="FR-008" priority="unset" source="codebase" confidence="confirmed">
      <title>Scheduled outages</title>
      <statement>Given --mode-schedule, the probe simulates two DISCONNECTED windows a day of 1 to 3 hours each.</statement>
      <evidence kind="code" ref="edge/probe/modes.py:ModeSchedule"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:210"/>
      <evidence kind="test" ref="edge/tests/test_probe_modes.py:ScheduleTests"/>
    </requirement>
    <requirement id="FR-009" priority="unset" source="codebase" confidence="confirmed">
      <title>Fault injection</title>
      <statement>Given a non-zero fault rate in CONNECTED mode, the probe corrupts a small share of events and logs each fault before sending it.</statement>
      <evidence kind="code" ref="edge/probe/faults.py:FaultInjector"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:156"/>
      <evidence kind="test" ref="edge/tests/test_probe_faults.py:RateTests"/>
    </requirement>
    <requirement id="FR-010" priority="unset" source="codebase" confidence="confirmed">
      <title>Remote control</title>
      <statement>Given a valid control-topic message, the probe injects a named signature on a planet or forces a mode; it rejects an invalid message.</statement>
      <evidence kind="code" ref="edge/probe/control.py:parse"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:1657"/>
      <evidence kind="test" ref="edge/tests/test_probe_control.py:InjectTests"/>
    </requirement>
    <requirement id="FR-011" priority="unset" source="codebase" confidence="confirmed">
      <title>Mode override needs a duration</title>
      <statement>Given a mode command with neither --for-seconds nor --indefinite, probe_ctl.py refuses to send it.</statement>
      <evidence kind="code" ref="edge/probe_ctl.py:build_message"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:107"/>
      <evidence kind="test" ref="edge/tests/test_probe_tools.py:ProbeCtlValidationTests"/>
    </requirement>
    <requirement id="FR-012" priority="unset" source="codebase" confidence="confirmed">
      <title>Simulated readings</title>
      <statement>Given a planet's enrichment baseline and sigma, the simulator produces a mean-reverting series with spikes and optional injected signatures.</statement>
      <evidence kind="code" ref="edge/forcesim/probe.py:sweep"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:44"/>
      <evidence kind="test" ref="edge/tests/test_walk.py:CalibrationTests"/>
    </requirement>
    <requirement id="FR-013" priority="unset" source="codebase" confidence="confirmed">
      <title>Historical backfill</title>
      <statement>Given a seed and a window, the generator produces the same backfill files and manifest every time, and refuses a window that reaches live data.</statement>
      <evidence kind="code" ref="edge/forcesim/backfill.py:generate"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:142"/>
      <evidence kind="test" ref="edge/tests/test_backfill_window.py:GuardTests"/>
    </requirement>
    <requirement id="FR-014" priority="unset" source="codebase" confidence="confirmed">
      <title>Pi deployment</title>
      <statement>Given a full 40-character commit SHA, deploy.sh installs that commit; if the probe is running, it restarts it and verifies the new process.</statement>
      <evidence kind="code" ref="infra/pi/deploy.sh:19"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:1486"/>
      <evidence kind="test" ref="edge/tests/test_infra_phase3.py:DeployScriptTests"/>
    </requirement>
    <requirement id="FR-015" priority="unset" source="codebase" confidence="confirmed">
      <title>Broker access control</title>
      <statement>Given the LAN broker config, the broker refuses anonymous clients and limits each user to its own topics.</statement>
      <evidence kind="code" ref="infra/mosquitto/mosquitto.lan.conf:17"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:471"/>
      <evidence kind="test" ref="edge/tests/test_infra_phase3.py:AclTests"/>
    </requirement>
    <requirement id="FR-016" priority="unset" source="codebase" confidence="confirmed">
      <title>Structural validation at the bridge</title>
      <statement>Given a message that is not JSON or lacks a valid envelope, the bridge writes it to the dead-letter file; it does not judge payload values.</statement>
      <evidence kind="code" ref="ingest/bridge/bridge.py:check_structure"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:457"/>
      <evidence kind="test" ref="ingest/tests/test_batching.py:StructureTests"/>
    </requirement>
    <requirement id="FR-017" priority="unset" source="codebase" confidence="confirmed">
      <title>Batch flush</title>
      <statement>Given buffered events, the bridge flushes on a complete 60-event scan, at 4 MB, after 90 s, or at 120 pending events.</statement>
      <evidence kind="code" ref="ingest/bridge/bridge.py:handle_message"/>
      <evidence kind="doc" ref="docs/02-event-contract.md:165"/>
      <evidence kind="test" ref="ingest/tests/test_batching.py:CompleteScanTests"/>
      <evidence kind="test" ref="ingest/tests/test_bridge_ack.py:ValveTests"/>
    </requirement>
    <requirement id="FR-018" priority="unset" source="codebase" confidence="confirmed">
      <title>Landing files</title>
      <statement>Given a batch, the bridge writes one NDJSON file per source under dt=/hh= and never overwrites an existing file; on a name conflict it retries under a new name.</statement>
      <evidence kind="code" ref="ingest/bridge/upload.py:upload_file"/>
      <evidence kind="doc" ref="docs/02-event-contract.md:141"/>
      <evidence kind="test" ref="ingest/tests/test_upload.py:ConflictTests"/>
    </requirement>
    <requirement id="FR-019" priority="unset" source="codebase" confidence="confirmed">
      <title>Late acknowledgement</title>
      <statement>Given a received message, the bridge acknowledges it to the broker only after its file has landed or its line is in the dead-letter file.</statement>
      <evidence kind="code" ref="ingest/bridge/bridge.py:AckTracker"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:238"/>
      <evidence kind="test" ref="ingest/tests/test_bridge_ack.py:AckAfterSafeTests"/>
    </requirement>
    <requirement id="FR-020" priority="unset" source="codebase" confidence="conflict">
      <title>Lasting upload failure</title>
      <statement>Given an upload that still fails after its retries, the bridge moves the events to a local dead-letter file and acknowledges them. No tool returns them to the pipeline. README.md claims no gaps and no loss.</statement>
      <evidence kind="code" ref="ingest/bridge/bridge.py:_fail"/>
      <evidence kind="doc" ref="README.md:9"/>
      <evidence kind="doc" ref="docs/ENGINEERING-LOG.md:3011"/>
    </requirement>
    <requirement id="FR-021" priority="unset" source="codebase" confidence="confirmed">
      <title>One bridge at a time</title>
      <statement>Given a running bridge, a second one exits with code 3.</statement>
      <evidence kind="code" ref="ingest/bridge/bridge.py:InstanceLock"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:1183"/>
      <evidence kind="test" ref="ingest/tests/test_bridge_resilience.py:SingleInstanceTests"/>
    </requirement>
    <requirement id="FR-022" priority="unset" source="codebase" confidence="confirmed">
      <title>Broker unavailable at start</title>
      <statement>Given an unreachable broker, the bridge keeps running and retries without limit.</statement>
      <evidence kind="code" ref="ingest/bridge/bridge.py:make_on_connect_fail"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:1161"/>
      <evidence kind="test" ref="ingest/tests/test_bridge_resilience.py:StartupTests"/>
    </requirement>
    <requirement id="FR-023" priority="unset" source="codebase" confidence="confirmed">
      <title>Bridge heartbeats</title>
      <statement>Given a broker connection, the bridge pings S1 every 5 minutes; given a landed file, it pings S3 at most every 5 minutes. S1 continues when no data arrives.</statement>
      <evidence kind="code" ref="ingest/bridge/monitor.py:Monitor"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:1263"/>
      <evidence kind="test" ref="ingest/tests/test_monitor.py:SignalRuleTests"/>
    </requirement>
    <requirement id="FR-024" priority="unset" source="codebase" confidence="confirmed">
      <title>Bridge credential separation</title>
      <statement>Given an env file containing DATABRICKS_TOKEN, the bridge refuses to start.</statement>
      <evidence kind="code" ref="ingest/bridge/bridge.py:read_env_file"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:510"/>
      <evidence kind="test" ref="ingest/tests/test_cli.py:DATABRICKS_TOKEN"/>
    </requirement>
    <requirement id="FR-025" priority="unset" source="codebase" confidence="confirmed">
      <title>Bronze ingestion</title>
      <statement>Given new landed files, the notebook appends each once to force.bronze.events and stops; unexpected fields go to _rescued_data.</statement>
      <evidence kind="code" ref="ingest/autoloader_bronze.py:57"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:122"/>
      <evidence kind="test" ref="ingest/tests/test_notebook.py:NotebookContentTests"/>
    </requirement>
    <requirement id="FR-026" priority="unset" source="codebase" confidence="conflict">
      <title>Job 1 cadence</title>
      <statement>At :03 on even UTC hours, Job 1 ingests bronze and then runs dbt build. Documents give five minutes, hourly and every 2 hours.</statement>
      <evidence kind="code" ref="resources/force_pipeline.job.yml:66"/>
      <evidence kind="doc" ref="docs/01-architecture.md:63"/>
      <evidence kind="doc" ref="docs/03-data-model.md:169"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:521"/>
    </requirement>
    <requirement id="FR-027" priority="unset" source="codebase" confidence="code_only">
      <title>Job 2 baseline rebuild</title>
      <statement>At 03:40 UTC each day, Job 2 fully rebuilds gold_sector_baseline.</statement>
      <evidence kind="code" ref="resources/rebuild_baseline.job.yml:47"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:556"/>
    </requirement>
    <requirement id="FR-028" priority="unset" source="codebase" confidence="confirmed">
      <title>Rejects</title>
      <statement>Given an invalid probe reading or report, silver routes it to a rejects table with the first matching reason (schema version, timestamp, sector, null field, range).</statement>
      <evidence kind="code" ref="warehouse/dbt/models/silver/silver_rejects.sql:65"/>
      <evidence kind="code" ref="warehouse/dbt/models/silver/silver_report_rejects.sql:69"/>
      <evidence kind="doc" ref="docs/03-data-model.md:174"/>
      <evidence kind="test" ref="warehouse/dbt/models/silver/_silver__unit_tests.yml:unit_test_report_reject_precedence_first_match_wins"/>
    </requirement>
    <requirement id="FR-029" priority="unset" source="codebase" confidence="confirmed">
      <title>Deduplication</title>
      <statement>Given the same event_id more than once, silver keeps the earliest arrival and never changes it afterwards.</statement>
      <evidence kind="code" ref="warehouse/dbt/models/silver/silver_probe_reading.sql:92"/>
      <evidence kind="doc" ref="docs/02-event-contract.md:159"/>
      <evidence kind="test" ref="warehouse/dbt/models/silver/_silver__unit_tests.yml:unit_test_force_report_duplicate_event_id_earliest_arrival_wins"/>
    </requirement>
    <requirement id="FR-030" priority="unset" source="codebase" confidence="confirmed">
      <title>Replay flag</title>
      <statement>Given a reading that arrives more than 1,800 s after its event time, silver marks it is_replayed.</statement>
      <evidence kind="code" ref="warehouse/dbt/models/silver/silver_probe_reading.sql:59"/>
      <evidence kind="doc" ref="docs/03-data-model.md:95"/>
      <evidence kind="test" ref="warehouse/dbt/models/silver/_silver__unit_tests.yml:unit_test_is_replayed_1799_1800_1801_boundary"/>
    </requirement>
    <requirement id="FR-031" priority="unset" source="codebase" confidence="confirmed">
      <title>Reports stay out of the baseline</title>
      <statement>Given a web report, silver and gold keep it out of the probe tables and the baseline, and preserve its description verbatim.</statement>
      <evidence kind="code" ref="warehouse/dbt/models/silver/silver_force_report.sql"/>
      <evidence kind="doc" ref="docs/01-architecture.md:158"/>
      <evidence kind="test" ref="edge/tests/test_dbt_lineage.py:BaselineIsProbeOnlyTests"/>
      <evidence kind="test" ref="warehouse/dbt/models/silver/_silver__unit_tests.yml:unit_test_force_report_description_is_verbatim"/>
    </requirement>
    <requirement id="FR-032" priority="unset" source="codebase" confidence="confirmed">
      <title>Rolling baseline</title>
      <statement>Given 90 days of probe readings, gold holds a mean and standard deviation per sector and channel.</statement>
      <evidence kind="code" ref="warehouse/dbt/models/gold/gold_sector_baseline.sql"/>
      <evidence kind="doc" ref="docs/03-data-model.md:224"/>
      <evidence kind="test" ref="warehouse/dbt/tests/assert_baseline_probe_only.sql"/>
    </requirement>
    <requirement id="FR-033" priority="unset" source="codebase" confidence="confirmed">
      <title>Imbalance score</title>
      <statement>Given a reading and its baseline, gold computes signed z-scores and one composite score, scaled for missing channels.</statement>
      <evidence kind="code" ref="warehouse/dbt/macros/imbalance_score.sql"/>
      <evidence kind="doc" ref="docs/03-data-model.md:247"/>
      <evidence kind="test" ref="warehouse/dbt/models/gold/_gold__unit_tests.yml:unit_test_imbalance_score_full_row"/>
      <evidence kind="test" ref="edge/tests/test_dbt_doc_parity.py:ImbalanceScoreMacroParityTests"/>
    </requirement>
    <requirement id="FR-034" priority="unset" source="codebase" confidence="confirmed">
      <title>Signature classification</title>
      <statement>Given a scored reading, gold assigns one named signature by fixed rules, or unclassified.</statement>
      <evidence kind="code" ref="warehouse/dbt/macros/classify_signature.sql"/>
      <evidence kind="doc" ref="docs/03-data-model.md:307"/>
      <evidence kind="test" ref="edge/tests/test_dbt_doc_parity.py:ClassifySignatureMacroParityTests"/>
    </requirement>
    <requirement id="FR-035" priority="unset" source="codebase" confidence="confirmed">
      <title>Probe incidents</title>
      <statement>Given two consecutive probe scans above 5.75 for a sector, gold opens one incident, then opens no other within 2 hours of the last accepted one.</statement>
      <evidence kind="code" ref="warehouse/dbt/models/gold/gold_disturbance.sql"/>
      <evidence kind="doc" ref="docs/03-data-model.md:336"/>
      <evidence kind="test" ref="warehouse/dbt/models/gold/_gold__unit_tests.yml:unit_test_disturbance_two_sustained_scans_fire"/>
    </requirement>
    <requirement id="FR-036" priority="unset" source="codebase" confidence="confirmed">
      <title>Report incidents</title>
      <statement>Given a report with relevance of at least 0.7 and a score above 5.75, gold opens an incident, or raises an active probe incident for that sector.</statement>
      <evidence kind="code" ref="warehouse/dbt/models/gold/gold_disturbance.sql:10"/>
      <evidence kind="doc" ref="docs/03-data-model.md:433"/>
      <evidence kind="test" ref="warehouse/dbt/models/gold/_gold__unit_tests.yml:unit_test_disturbance_report_fires_alone"/>
    </requirement>
    <requirement id="FR-037" priority="unset" source="codebase" confidence="conflict">
      <title>Late data is rescored</title>
      <statement>Given a build after late arrivals, gold_sector_reading recomputes from the earlier of 48 hours ago and the earliest newly arrived event. The documented snippet uses columns that do not exist.</statement>
      <evidence kind="code" ref="warehouse/dbt/models/gold/gold_sector_reading.sql"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:506"/>
      <evidence kind="test" ref="warehouse/dbt/models/gold/_gold__unit_tests.yml:unit_test_incremental_scores_a_late_report_by_arrival_not_by_event_time"/>
    </requirement>
    <requirement id="FR-038" priority="unset" source="codebase" confidence="code_only">
      <title>Source health</title>
      <statement>Given probe data, silver reports one row per source: current mode, last seen time and whether the last scan had 60 readings. buffer_depth is always null.</statement>
      <evidence kind="code" ref="warehouse/dbt/models/silver/silver_source_health.sql"/>
      <evidence kind="doc" ref="docs/03-data-model.md:215"/>
    </requirement>
    <requirement id="FR-039" priority="unset" source="codebase" confidence="conflict">
      <title>Agent cycle</title>
      <statement>Hourly at :11 (skipping the 03 UTC hour), the agent polls the warehouse only when Job 1 has a new successful run. Two documents say :15.</statement>
      <evidence kind="code" ref="agent/run.py:poll_gate"/>
      <evidence kind="code" ref="infra/desktop/register-agent-task.ps1:92"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:16"/>
      <evidence kind="doc" ref="docs/07-implementation-plan.md:287"/>
      <evidence kind="test" ref="agent/tests/test_run.py:PollGate"/>
    </requirement>
    <requirement id="FR-040" priority="unset" source="codebase" confidence="confirmed">
      <title>Human-first window</title>
      <statement>Given a new incident, the agent decides it only in a later cycle and at least 30 minutes after first seeing it.</statement>
      <evidence kind="code" ref="agent/run.py:first_seen"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:268"/>
      <evidence kind="test" ref="agent/tests/test_run.py:HumanFirst"/>
    </requirement>
    <requirement id="FR-041" priority="unset" source="codebase" confidence="confirmed">
      <title>One decision per incident</title>
      <statement>Given a repeated or interrupted cycle, an incident receives at most one deployment record; the next cycle repairs an unmarked incident.</statement>
      <evidence kind="code" ref="agent/queries.py:write_decision"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:372"/>
      <evidence kind="test" ref="agent/tests/test_queries.py:WriteDecision"/>
    </requirement>
    <requirement id="FR-042" priority="unset" source="codebase" confidence="confirmed">
      <title>Deployment constraints</title>
      <statement>Given a proposed deployment, the constraint layer rejects it with every applicable reason: rank, specialty, party size, availability, fleet limit, ship capacity.</statement>
      <evidence kind="code" ref="agent/constraints.py:check_deploy"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:144"/>
      <evidence kind="test" ref="agent/tests/test_constraints.py:Order"/>
    </requirement>
    <requirement id="FR-043" priority="unset" source="codebase" confidence="confirmed">
      <title>Forced stand-down</title>
      <statement>Given severity below 4.40 or a full fleet, the agent records a stand-down without calling the model; the incident is not reconsidered.</statement>
      <evidence kind="code" ref="agent/constraints.py:forced_stand_down"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:158"/>
      <evidence kind="test" ref="agent/tests/test_constraints.py:ForcedStandDown"/>
    </requirement>
    <requirement id="FR-044" priority="unset" source="codebase" confidence="confirmed">
      <title>Bounded model loop</title>
      <statement>Given an incident, the agent makes at most 6 model calls; after more than 2 rejected proposals it stands down.</statement>
      <evidence kind="code" ref="agent/loop.py:decide"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:359"/>
      <evidence kind="test" ref="agent/tests/test_loop.py:Budgets"/>
    </requirement>
    <requirement id="FR-045" priority="unset" source="codebase" confidence="confirmed">
      <title>ETA and release</title>
      <statement>Given an accepted deployment, the ETA follows the slowest party member and the ship; the party is released 24 hours after arrival.</statement>
      <evidence kind="code" ref="agent/distance.py:party_eta_hours"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:192"/>
      <evidence kind="test" ref="agent/tests/test_distance.py:PartyEta"/>
    </requirement>
    <requirement id="FR-046" priority="unset" source="codebase" confidence="conflict">
      <title>Agent evaluation</title>
      <statement>The recorded evaluation has 23 of 24 fixtures passed and 1 flaky; the phase checkpoint asks the suite to pass across 3 runs each.</statement>
      <evidence kind="code" ref="agent/eval_results.md"/>
      <evidence kind="doc" ref="docs/07-implementation-plan.md:289"/>
      <evidence kind="test" ref="agent/tests/test_eval.py:Status"/>
    </requirement>
    <requirement id="FR-047" priority="unset" source="codebase" confidence="confirmed">
      <title>Agent heartbeat</title>
      <statement>Given a finished cycle, the agent pings S4 with success, or with /fail when the cycle failed.</statement>
      <evidence kind="code" ref="agent/run.py:cycle_ping_kind"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:383"/>
      <evidence kind="test" ref="agent/tests/test_run.py:Pings"/>
    </requirement>
    <requirement id="FR-048" priority="unset" source="codebase" confidence="confirmed">
      <title>Intake is local only</title>
      <statement>Given a request with a foreign Host or Origin, the intake service refuses it; it listens on 127.0.0.1 only.</statement>
      <evidence kind="code" ref="intake/intake_server.py:_host_ok"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:347"/>
      <evidence kind="test" ref="intake/tests/test_server_http.py:BrowserSafetyTests"/>
    </requirement>
    <requirement id="FR-049" priority="unset" source="codebase" confidence="confirmed">
      <title>Report assessment</title>
      <statement>Given a free-text sighting, the intake asks Gemini for relevance and channel values and clamps them to their valid ranges.</statement>
      <evidence kind="code" ref="intake/intake_core.py:validate_inference"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:315"/>
      <evidence kind="test" ref="intake/tests/test_inference.py:ClampTests"/>
    </requirement>
    <requirement id="FR-050" priority="unset" source="codebase" confidence="confirmed">
      <title>Report accepted only when published</title>
      <statement>Given an assessed report, the intake answers 200 only after the broker confirms the publish, and 502 when the broker refuses it.</statement>
      <evidence kind="code" ref="intake/intake_server.py:_assess_and_publish"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:426"/>
      <evidence kind="test" ref="intake/tests/test_server_service.py:ErrorMappingTests"/>
    </requirement>
    <requirement id="FR-051" priority="unset" source="codebase" confidence="confirmed">
      <title>Repeated reports</title>
      <statement>Given a report_id seen before, the intake returns the stored answer; with different text it answers 409.</statement>
      <evidence kind="code" ref="intake/intake_server.py:handle_report"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:347"/>
      <evidence kind="test" ref="intake/tests/test_server_service.py:IdempotencyTests"/>
    </requirement>
    <requirement id="FR-052" priority="unset" source="codebase" confidence="confirmed">
      <title>Report caps</title>
      <statement>Given 20 reports from one reporter or 200 in total in a UTC day, the intake refuses more until the next day.</statement>
      <evidence kind="code" ref="intake/intake_server.py:_reserve"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:518"/>
      <evidence kind="test" ref="intake/tests/test_server_service.py:CapTests"/>
    </requirement>
    <requirement id="FR-053" priority="unset" source="codebase" confidence="confirmed">
      <title>Browser report queue</title>
      <statement>Given a network failure, the intake page keeps the report in the browser and retries up to 5 times within 24 hours.</statement>
      <evidence kind="code" ref="intake/web/queue.js:ReportQueue"/>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:422"/>
      <evidence kind="test" ref="intake/web/tests/queue.test.js:269"/>
    </requirement>
    <requirement id="FR-054" priority="unset" source="codebase" confidence="confirmed">
      <title>Publish to Postgres</title>
      <statement>Hourly at :12, ForceServe copies gold to local Postgres when Job 1 has a new successful run, and skips otherwise; it refuses a database holding fixture rows.</statement>
      <evidence kind="code" ref="serving/publish.py:_run"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:725"/>
      <evidence kind="test" ref="serving/tests/test_publish.py:Skips"/>
    </requirement>
    <requirement id="FR-055" priority="unset" source="codebase" confidence="tested">
      <title>All-or-nothing publish</title>
      <statement>Given a failure in any read or write, the publish changes no serving table and moves no watermark.</statement>
      <evidence kind="code" ref="serving/pull.py:run_pulls"/>
      <evidence kind="test" ref="serving/tests/test_pull.py:Atomicity"/>
    </requirement>
    <requirement id="FR-056" priority="unset" source="codebase" confidence="confirmed">
      <title>Serving retention</title>
      <statement>Given readings older than 30 days, the publish removes them from Postgres.</statement>
      <evidence kind="code" ref="serving/pull.py:RETENTION"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:729"/>
      <evidence kind="test" ref="serving/tests/test_pull.py:Retention"/>
    </requirement>
    <requirement id="FR-057" priority="unset" source="codebase" confidence="confirmed">
      <title>Large pulls</title>
      <statement>Given a source above 50,000 rows, the publish falls back to smaller reads for that table.</statement>
      <evidence kind="code" ref="serving/pull.py:_read_over_the_cap"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:735"/>
      <evidence kind="test" ref="serving/tests/test_pull.py:OverTheCap"/>
    </requirement>
    <requirement id="FR-058" priority="unset" source="codebase" confidence="tested">
      <title>Warehouse statement limits</title>
      <statement>Given a publish run, the serving client refuses non-read SQL and stops after 80 statements.</statement>
      <evidence kind="code" ref="serving/statements.py:check_read_only"/>
      <evidence kind="code" ref="serving/publish.py:MAX_PUBLISH_STATEMENTS"/>
      <evidence kind="test" ref="serving/tests/test_statements.py:StatementCap"/>
    </requirement>
    <requirement id="FR-059" priority="unset" source="codebase" confidence="tested">
      <title>Dashboard backend</title>
      <statement>Given a GET from the local host, the backend serves nine JSON endpoints, a planet endpoint and allow-listed static files, reading Postgres in read-only sessions.</statement>
      <evidence kind="code" ref="serving/server.py:ROUTES"/>
      <evidence kind="test" ref="serving/tests/test_server.py:Guards"/>
    </requirement>
    <requirement id="FR-060" priority="unset" source="codebase" confidence="confirmed">
      <title>Manual deployment</title>
      <statement>Given an open incident and a legal party, a user deployment passes the agent's constraint code and is recorded with decided_by user.</statement>
      <evidence kind="code" ref="serving/deploy.py:deploy"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:274"/>
      <evidence kind="test" ref="serving/tests/test_deploy.py:ConstraintLayer"/>
    </requirement>
    <requirement id="FR-061" priority="unset" source="codebase" confidence="confirmed">
      <title>Deploy disabled without live data</title>
      <statement>Given a non-live database, fixture rows or missing credentials, the backend answers 503 deploy_disabled.</statement>
      <evidence kind="code" ref="serving/server.py:disabled_why"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:758"/>
      <evidence kind="test" ref="serving/tests/test_deploy_api.py:Enabled"/>
    </requirement>
    <requirement id="FR-062" priority="unset" source="codebase" confidence="confirmed">
      <title>Severity change flag</title>
      <statement>Given a decided incident whose severity later crosses 4.40 (stand-down) or 12.0 (deploy), the dashboard flags it.</statement>
      <evidence kind="code" ref="serving/sql/views.sql:32"/>
      <evidence kind="doc" ref="docs/06-yoda-agent.md:357"/>
      <evidence kind="test" ref="serving/tests/test_views.py:Incidents"/>
    </requirement>
    <requirement id="FR-063" priority="unset" source="codebase" confidence="tested">
      <title>Dashboard polling</title>
      <statement>Given an open dashboard, it refreshes every 60 s and backs off to at most 600 s while requests fail.</statement>
      <evidence kind="code" ref="dashboard/src/lib/poll.js:nextDelay"/>
      <evidence kind="test" ref="dashboard/tests/lib.test.js:112"/>
    </requirement>
    <requirement id="FR-064" priority="unset" source="codebase" confidence="confirmed">
      <title>Demo</title>
      <statement>Given Docker, Python and Node, make demo serves the dashboard on fixture data with deploy off and no live credentials.</statement>
      <evidence kind="code" ref="scripts/demo.py:cmd_up"/>
      <evidence kind="doc" ref="README.md:167"/>
      <evidence kind="test" ref="scripts/tests/test_demo.py:Isolation"/>
    </requirement>
    <requirement id="FR-065" priority="unset" source="codebase" confidence="code_only">
      <title>Frozen AI enrichment</title>
      <statement>Given a saved model response that passes the gate, an enrichment script promotes it to a seed; a model call alone never writes a seed.</statement>
      <evidence kind="code" ref="scripts/enrich_planets.py"/>
      <evidence kind="code" ref="scripts/enrich_common.py:write_sidecar"/>
      <evidence kind="doc" ref="docs/08-ai-enrichment.md:12"/>
    </requirement>
    <requirement id="FR-066" priority="unset" source="codebase" confidence="confirmed">
      <title>Scheduled desktop tasks</title>
      <statement>Given the register scripts, Windows runs the bridge, agent and publisher as scheduled tasks while the user is logged on.</statement>
      <evidence kind="code" ref="infra/desktop/register-bridge-task.ps1:133"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:1144"/>
      <evidence kind="test" ref="infra/desktop/register-bridge-task.Tests.ps1"/>
    </requirement>
    <requirement id="FR-067" priority="unset" source="codebase" confidence="confirmed">
      <title>Identified outbound requests</title>
      <statement>Given a Files API, monitoring, agent or intake request, the project User-Agent is sent.</statement>
      <evidence kind="code" ref="ingest/bridge/files_api.py:http_request"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:69"/>
      <evidence kind="test" ref="ingest/tests/test_files_api.py:UserAgentTests"/>
    </requirement>
    <requirement id="FR-068" priority="unset" source="codebase" confidence="conflict">
      <title>Sensitive value guard</title>
      <statement>Given a private address in a tracked file, a test fails. The machine-id half reads a list outside the repo and is skipped when that list is absent, while a file with the list's name is tracked in the repo.</statement>
      <evidence kind="code" ref="sensitive-strings.txt:1"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:815"/>
      <evidence kind="test" ref="edge/tests/test_no_sensitive_addresses.py:MachineIdGuardTests"/>
    </requirement>
    <requirement id="FR-069" priority="unset" source="codebase" confidence="code_only">
      <title>Continuous integration</title>
      <statement>Given a push to the mirror, CI runs the Python, serving, node, dbt, demo and Pester jobs, and a second workflow publishes the dbt docs.</statement>
      <evidence kind="code" ref=".github/workflows/ci.yml:22"/>
      <evidence kind="doc" ref="docs/07-implementation-plan.md:361"/>
    </requirement>
    <requirement id="FR-070" priority="unset" source="codebase" confidence="doc_only">
      <title>Whole pipeline on local Postgres</title>
      <statement>Documented: docker-compose.yml runs the entire pipeline against Postgres. Observed: no such file, and two dbt macros raise an error on the local target.</statement>
      <evidence kind="doc" ref="docs/01-architecture.md:132"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:1930"/>
      <evidence kind="code" ref="warehouse/dbt/macros/extract_payload.sql:32"/>
    </requirement>
    <requirement id="FR-071" priority="unset" source="codebase" confidence="doc_only">
      <title>make seed and make inject</title>
      <statement>Documented: make seed regenerates the SWAPI seeds. Observed: make seed and make inject print "not implemented" and exit 1.</statement>
      <evidence kind="doc" ref="docs/05-platform-setup.md:1948"/>
      <evidence kind="code" ref="Makefile:21"/>
      <evidence kind="code" ref="Makefile:92"/>
    </requirement>
    <requirement id="FR-072" priority="unset" source="codebase" confidence="doc_only">
      <title>Weekly maintenance job</title>
      <statement>Documented: Job 3 runs OPTIMIZE and VACUUM weekly. Observed: resources/ defines only Jobs 1 and 2.</statement>
      <evidence kind="doc" ref="docs/05-platform-setup.md:649"/>
    </requirement>
    <requirement id="FR-073" priority="unset" source="codebase" confidence="doc_only">
      <title>Dimension refresh job</title>
      <statement>Documented: Job 4 refreshes SWAPI columns on demand. Observed: no job resource exists.</statement>
      <evidence kind="doc" ref="docs/05-platform-setup.md:666"/>
    </requirement>
    <requirement id="FR-074" priority="unset" source="codebase" confidence="doc_only">
      <title>Bridge health endpoint</title>
      <statement>Documented: the bridge exposes health metrics over HTTP from Phase 7. Observed: counters go to the log only.</statement>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:460"/>
      <evidence kind="code" ref="ingest/bridge/bridge.py:438"/>
    </requirement>
    <requirement id="FR-075" priority="unset" source="codebase" confidence="doc_only">
      <title>Cloud-hosted broker and bridge</title>
      <statement>Documented: the bridge runs on a GCP e2-micro with secrets from Secret Manager, and TLS moves with it. Observed: it runs on the desktop, without TLS.</statement>
      <evidence kind="doc" ref="docs/04-edge-simulators.md:450"/>
      <evidence kind="code" ref="infra/desktop/register-bridge-task.ps1:119"/>
    </requirement>
    <requirement id="FR-076" priority="unset" source="codebase" confidence="doc_only">
      <title>dim_species</title>
      <statement>Documented: a dim_species dimension and seed. Observed: no seed or model exists.</statement>
      <evidence kind="doc" ref="docs/03-data-model.md:48"/>
      <evidence kind="doc" ref="docs/05-platform-setup.md:408"/>
    </requirement>
  </requirements>
  <data_contracts>
    <contract id="DC-01" external="true">
      MQTT event envelope, JSON, schema_version 1: event_id (ULID), source_id, source_type (probe or report), schema_version, event_time (ISO 8601 UTC), mode, scan_id, sector_id, is_synthetic, synthetic_ingest_ts, payload. Topics: force/telemetry/{source}, force/control/probe-01.
      <evidence kind="code" ref="edge/forcesim/envelope.py:make_envelope"/>
      <evidence kind="code" ref="intake/intake_core.py:build_envelope"/>
    </contract>
    <contract id="DC-02" external="true">
      Landing files: NDJSON, one event per line, /Volumes/force/raw/telemetry/dt=/hh=/{source_id}-{ulid}.ndjson. Never overwritten; no retention rule found in code.
      <evidence kind="code" ref="ingest/bridge/bridge.py:upload"/>
    </contract>
    <contract id="DC-03" external="false">
      force.bronze.events: envelope columns, payload VARIANT, dt, hh, _source_file, _ingest_ts, _file_modified_ts, _rescued_data; partitioned by dt; append only.
      <evidence kind="code" ref="ingest/autoloader_bronze.py:46"/>
    </contract>
    <contract id="DC-04" external="false">
      force.gold.deployment, owned by the agent, not dbt: deployment_id, disturbance_id, decided_by (yoda_agent or user), decision, jedi_ids, starship_id, eta_hours, released_at, rationale, context_snapshot, signature_at_decision, model, decision_latency_ms, guardrail_overrides, decided_at.
      <evidence kind="code" ref="agent/run.py:build_row"/>
      <evidence kind="code" ref="agent/sql/create_deployment.sql"/>
    </contract>
    <contract id="DC-05" external="false">
      Local Postgres schema serving: 12 tables plus views. Readings and rejects kept 30 days; publish_log is never trimmed.
      <evidence kind="code" ref="serving/sql/schema.sql"/>
      <evidence kind="code" ref="serving/pull.py:RETENTION"/>
    </contract>
    <contract id="DC-06" external="true">
      Dashboard API on 127.0.0.1:8081: GET /api/health, meta, galaxy, signatures, source-health, ingest-lag, rejections, incidents, deployments, plus a planet endpoint. POST /api/deploy takes exactly disturbance_id, jedi_ids, starship_id, rationale, with an X-Deploy-Token header.
      <evidence kind="code" ref="serving/server.py:ROUTES"/>
      <evidence kind="code" ref="serving/server.py:_deploy_post"/>
    </contract>
    <contract id="DC-07" external="true">
      Intake API on 127.0.0.1:8080: POST /api/report (body up to 128 KB, text up to 8,000 characters), GET /api/sectors, GET recent reports. Success returns event_id, event_time, relevance and the inferred values.
      <evidence kind="code" ref="intake/intake_core.py:public_response"/>
      <evidence kind="code" ref="intake/intake_server.py:_post_report"/>
    </contract>
    <contract id="DC-08" external="false">
      Dead-letter file: NDJSON records of reason, received_utc, raw. No retention and no consumer.
      <evidence kind="code" ref="ingest/bridge/bridge.py:_dead_letter"/>
    </contract>
    <contract id="DC-09" external="false">
      Seeds: dim_sector, dim_jedi, dim_starship, fault_injection_20261007, phase0_seed. Enriched seeds carry a .provenance.json sidecar.
      <evidence kind="code" ref="warehouse/dbt/seeds/_seeds.yml"/>
    </contract>
  </data_contracts>
  <components>
    <component class="required" requirement="FR-001" ref="edge/probe/runtime.py">Probe runtime, with buffer, clock, modes, faults, control and publisher modules<evidence>Pi unit runs probe_sim.py --live (infra/pi/force-probe.service:34); 11 probe test files</evidence></component>
    <component class="required" requirement="FR-012" ref="edge/forcesim">Simulation library<evidence>Used by the probe, the backfill and the threshold analysis</evidence></component>
    <component class="required" requirement="FR-013" ref="edge/backfill.py">Backfill generator and uploader<evidence>Calls upload_tree_parallel; manifest committed and tested</evidence></component>
    <component class="required" requirement="FR-016" ref="ingest/bridge">Bridge, upload, Files API client, monitor<evidence>ForceBridge entry point (register-bridge-task.ps1:119); files_api is also imported by agent, intake and serving</evidence></component>
    <component class="required" requirement="FR-025" ref="ingest/autoloader_bronze.py">Auto Loader notebook<evidence>Job 1 task ingest_bronze (force_pipeline.job.yml:77)</evidence></component>
    <component class="required" requirement="FR-026" ref="resources">Databricks job definitions for Jobs 1 and 2<evidence>Two .job.yml files; both UNPAUSED</evidence></component>
    <component class="required" requirement="FR-028" ref="warehouse/dbt/models/silver">Silver models<evidence>Built by Job 1's dbt build</evidence></component>
    <component class="required" requirement="FR-035" ref="warehouse/dbt/models/gold">Gold models<evidence>Built by Jobs 1 and 2; read by agent/queries.py and serving/pull.py</evidence></component>
    <component class="required" requirement="FR-042" ref="agent/constraints.py">Constraint layer<evidence>Called by the agent loop and serving/deploy.py</evidence></component>
    <component class="required" requirement="FR-039" ref="agent/run.py">Agent cycle, with loop, Gemini client, SQL client, seen store<evidence>ForceAgent entry point (register-agent-task.ps1:96)</evidence></component>
    <component class="required" requirement="FR-046" ref="agent/eval.py">Agent evaluation runner and 24 fixtures<evidence>agent/eval_results.md; test_eval.py</evidence></component>
    <component class="required" requirement="FR-049" ref="intake/intake_server.py">Intake service and web page<evidence>Entry point per docs/04-edge-simulators.md:518; 384 Python and 205 node tests</evidence></component>
    <component class="required" requirement="FR-054" ref="serving/publish.py">Postgres publisher<evidence>ForceServe entry point (register-serve-task.ps1:96)</evidence></component>
    <component class="required" requirement="FR-059" ref="serving/server.py">Dashboard backend and manual deploy<evidence>Imports serving/deploy.py; test_server.py, test_deploy_api.py</evidence></component>
    <component class="required" requirement="FR-063" ref="dashboard/src">React dashboard<evidence>Built to dashboard/dist and served by serving/server.py</evidence></component>
    <component class="required" requirement="FR-064" ref="scripts/demo.py">Demo runner<evidence>Makefile:12-19; CI job demo</evidence></component>
    <component class="required" requirement="FR-065" ref="scripts/enrich_common.py">Enrichment scripts, SWAPI fetch, provenance rebuild<evidence>Produced the committed seeds and sidecars; no behavior tests</evidence></component>
    <component class="required" requirement="FR-066" ref="infra/desktop">Task registration scripts<evidence>3 scripts, 72 Pester It blocks</evidence></component>
    <component class="required" requirement="FR-069" ref=".github/workflows">CI and docs workflows<evidence>Six CI jobs; run only in the mirror</evidence></component>
    <component class="incidental" requirement="FR-018" ref="ingest/bridge/bridge.py:new_ulid">ULID encoder, one of five copies<evidence>Also in edge/forcesim/envelope.py, agent/ulid.py, intake/intake_core.py, intake/web/ulid.js</evidence></component>
    <component class="incidental" requirement="FR-021" ref="agent/lock.py:InstanceLock">Instance lock, one of two copies<evidence>Other copy at ingest/bridge/bridge.py:804</evidence></component>
    <component class="incidental" requirement="FR-024" ref="ingest/bridge/bridge.py:read_env_file">Env-file parser, one of six<evidence>Others: read_mqtt_env_file, agent/config.py, serving/config.py, two in intake/</evidence></component>
    <component class="incidental" requirement="FR-049" ref="scripts/gemini_client.py">Gemini client, one of three<evidence>Others: agent/gemini.py, intake/intake_core.py</evidence></component>
    <component class="incidental" requirement="FR-066" ref="infra/desktop/register-serve-task.ps1">Near-duplicate of the agent registration script<evidence>Same structure and line positions; differs in name, time, limit and entry point</evidence></component>
    <component class="incidental" requirement="FR-042" ref="serving/deploy.py:MAX_PARTY">Party limit, repeated in four places<evidence>agent/constraints.py, agent/tools.py, serving/deploy.py, dashboard/src/lib/deploy.js</evidence></component>
    <component class="incidental" requirement="FR-062" ref="serving/sql/views.sql:6">Thresholds and epoch repeated as SQL literals<evidence>Comments name the Python originals; test_views.py Parity</evidence></component>
    <component class="incidental" requirement="FR-059" ref="serving/jobs.py">Thin re-export of the agent's Job 1 lookup<evidence>Read in full; no logic of its own</evidence></component>
    <component class="incidental" requirement="FR-050" ref="intake/intake_core.py:make_report_envelope">Wrapper over assess_report<evidence>Grep: called by intake/e2e_report.py and tests only</evidence></component>
    <component class="incidental" requirement="FR-005" ref="edge/probe/runtime.py:trace">In-memory trace of ticks<evidence>Grep: appended in production, read only by tests and edge/tests/outage_trace.py</evidence></component>
    <component class="speculative" requirement="none" ref="agent/constraints.py:open_jedi_ids">Fleet availability sets (also open_starship_ids)<evidence>Always empty in production; the availability queries already exclude busy units</evidence></component>
    <component class="speculative" requirement="FR-070" ref="warehouse/dbt/macros/epoch_seconds.sql:12">dbt local target branches<evidence>Both macros raise a compiler error on any non-Databricks target</evidence></component>
    <component class="speculative" requirement="FR-038" ref="dashboard/src/lib/health.js:17">Buffer depth display<evidence>Constant "n/a"; the column is always null</evidence></component>
    <component class="speculative" requirement="none" ref="warehouse/dbt/dbt_project.yml:23">enable_streaming_check flag and phase0 models, seed and streaming check<evidence>Grep: used only by phase0 and scripts/check_platform.py; the two phase0 models are still in CI's 12-model count</evidence></component>
    <component class="speculative" requirement="none" ref="scripts/check_platform.py">Phase 0 platform probe<evidence>Grep: no caller; exempted by name in scripts/tests/test_http_path.py:21</evidence></component>
    <component class="speculative" requirement="FR-065" ref="scripts/check_gate_parity.py">Parity check between enrichment gate and SQL analyses<evidence>Grep: named only in comments; run by no test, Make target or CI job</evidence></component>
    <component class="dead" requirement="none" ref="Makefile:21">seed target (also inject at Makefile:92)<evidence>Both print "not implemented" and exit 1</evidence></component>
    <component class="dead" requirement="none" ref="agent/queries.py:create_deployment">DDL builder<evidence>Grep: called only by tests; agent/ddl.py:create_deployment_table is the live path</evidence></component>
    <component class="dead" requirement="none" ref="ingest/bridge/upload.py:upload_tree">Serial tree upload<evidence>Grep: called only by ingest/tests/test_backfill_upload.py; the backfill uses upload_tree_parallel</evidence></component>
    <component class="dead" requirement="none" ref="agent/loop.py:MAX_MODEL_CALLS_PER_RUN">Per-run call limit constant<evidence>Grep: asserted by a test; agent/run.py:429 uses the literal 20</evidence></component>
    <component class="dead" requirement="none" ref="warehouse/dbt/dbt_project.yml:24">anomaly_threshold var<evidence>Grep: read by no model or macro, only by a parity test</evidence></component>
    <component class="incidental" requirement="FR-060" ref="dashboard/src/lib/deploy.js:isSelectable">Selectability check that never disables a unit<evidence>Called twice by DeployForm.jsx; returns true for any item, busy or free</evidence></component>
    <component class="dead" requirement="none" ref="scripts/gemini_probe.py">One-off model probe<evidence>Grep: referenced only by its own usage text and one comment</evidence></component>
  </components>
  <constraints>
    <constraint basis="observed" area="environment">Databricks Free Edition with a daily compute quota; Job 1 was slowed to every 2 hours for that reason.<evidence kind="code" ref="resources/force_pipeline.job.yml:66"/></constraint>
    <constraint basis="observed" area="environment">Bridge, agent and publisher need a logged-on Windows desktop and run from the working tree.<evidence kind="code" ref="infra/desktop/register-bridge-task.ps1:133"/></constraint>
    <constraint basis="observed" area="environment">The probe runs under systemd on a Raspberry Pi with Restart=always.<evidence kind="code" ref="infra/pi/force-probe.service:35"/></constraint>
    <constraint basis="observed" area="technical">Volume: 60 events per scan; the broker queues up to 50,000 messages and expires an absent session after 10 days.<evidence kind="code" ref="infra/mosquitto/mosquitto.lan.conf:32"/></constraint>
    <constraint basis="observed" area="technical">The agent and publisher skip 03:xx UTC, reserved for the quota reset and Job 2.<evidence kind="code" ref="serving/publish.py:QUOTA_WINDOW_HOUR_UTC"/></constraint>
    <constraint basis="observed" area="technical">Each job task is limited to 2,400 s, the agent task to 45 minutes and the publisher task to 30 minutes.<evidence kind="code" ref="resources/force_pipeline.job.yml:81"/></constraint>
    <constraint basis="observed" area="technical">The recursive cooldown walk is limited to 500 levels.<evidence kind="code" ref="warehouse/dbt/dbt_project.yml:48"/></constraint>
    <constraint basis="observed" area="technical">Web services bind to 127.0.0.1 only.<evidence kind="code" ref="serving/server.py:33"/></constraint>
    <constraint basis="observed" area="working">JiveRepo is the development home; a push to main mirrors this folder to its own GitHub repo, where CI runs.<evidence kind="doc" ref="docs/07-implementation-plan.md:357"/></constraint>
  </constraints>
  <assumptions_and_debt>
    <debt severity="high" area="auth">The Databricks token was documented to expire 2026-12-23. Local logs show HTTP 403 on every Jobs API call since 2026-12-23T01:11Z. No rotation is recorded.<evidence kind="doc" ref="docs/05-platform-setup.md:1464"/><evidence kind="code" ref="logs/serve.log"/></debt>
    <debt severity="high" area="auth">The bridge's OAuth secret was documented to expire 2026-12-25 13:59Z. It is untested since, because no data arrives. If it has lapsed, the first new upload is dead-lettered.<evidence kind="doc" ref="docs/05-platform-setup.md:1477"/><evidence kind="code" ref="ingest/bridge/bridge.py:_fail"/></debt>
    <debt severity="high" area="io">No file has landed since 2026-12-12T18:02:42Z. The bridge is connected and logs received=0, so S1 stays healthy; only S3 can show it.<evidence kind="code" ref="logs/bridge.log.1"/><evidence kind="code" ref="ingest/bridge/monitor.py:tick"/></debt>
    <debt severity="high" area="io">A lasting upload failure acknowledges events after writing them to a local file that nothing reads back.<evidence kind="code" ref="ingest/bridge/bridge.py:_fail"/></debt>
    <debt severity="medium" area="io">Any exception in a manual deploy becomes internal_error, including one after the write was sent. The dashboard then says the service failed before writing anything, which may be false.<evidence kind="code" ref="serving/deploy.py:deploy"/><evidence kind="code" ref="dashboard/src/lib/deploy.js:67"/></debt>
    <debt severity="medium" area="io">A permanent Gemini error is retried on the same incidents every polling cycle, with no attempt limit. Seen in local logs on 2026-12-22 and 2026-12-23.<evidence kind="code" ref="agent/gemini.py:GeminiPermanent"/><evidence kind="code" ref="logs/agent.log"/></debt>
    <debt severity="medium" area="auth">MQTT passwords cross the LAN without TLS (documented as accepted for staging).<evidence kind="code" ref="infra/mosquitto/mosquitto.lan.conf:16"/></debt>
    <debt severity="medium" area="auth">The read-only publisher and the writing deploy path share one Databricks token; a keyword check is the only barrier.<evidence kind="code" ref="serving/statements.py:check_read_only"/></debt>
    <debt severity="medium" area="state">Incidents that arrive while the fleet is full are stood down permanently (documented as known).<evidence kind="code" ref="agent/constraints.py:forced_stand_down"/></debt>
    <debt severity="medium" area="schema">The cooldown walk covers all history, so depth and cost grow without a bound until the 500 limit.<evidence kind="code" ref="warehouse/dbt/models/gold/gold_disturbance.sql:42"/></debt>
    <debt severity="medium" area="schema">assert_baseline_probe_only is excluded from Job 1 and runs in no scheduled job.<evidence kind="code" ref="resources/force_pipeline.job.yml:110"/></debt>
    <debt severity="low" area="io">The bridge catches only ValueError when parsing a message, so a RecursionError from deeply nested JSON would escape.<evidence kind="code" ref="ingest/bridge/bridge.py:handle_message"/></debt>
    <debt severity="low" area="auth">Any local process can read the deploy token (documented as accepted).<evidence kind="code" ref="serving/server.py:DeployService"/></debt>
    <debt severity="low" area="io">Errors are swallowed in best-effort writes: start stamp, Job 1 run file, on_landed callback.<evidence kind="code" ref="agent/run.py:write_start_stamp"/><evidence kind="code" ref="ingest/bridge/bridge.py:_uploaded"/></debt>
    <debt severity="low" area="state">If the intake report log cannot be written, the report is still published and answered 200, but its caps and repeat detection miss it.<evidence kind="code" ref="intake/intake_server.py:_assess_and_publish"/></debt>
    <debt severity="low" area="io">merge_result_unknown is missing from the dashboard's service codes, so it is labeled as a constraint rejection.<evidence kind="code" ref="dashboard/src/DeployForm.jsx:149"/></debt>
    <debt severity="low" area="state">publish_log and agent_decisions.ndjson grow without trimming.<evidence kind="code" ref="agent/run.py:append_ndjson"/><evidence kind="code" ref="serving/publish.py:write_row"/></debt>
    <debt severity="low" area="io">The agent's --limit argument is not range-checked.<evidence kind="code" ref="agent/run.py:400"/></debt>
  </assumptions_and_debt>
  <discrepancies>
    <discrepancy id="X-01">
      <doc ref="README.md:9">Data survives edge, bridge and cloud outages with no gaps and no loss.</doc>
      <code ref="ingest/bridge/bridge.py:_fail">Events whose upload keeps failing go to a local file with no replay tool (FR-020).</code>
    </discrepancy>
    <discrepancy id="X-02">
      <doc ref="docs/05-platform-setup.md:1351">After the OAuth secret expires, S3 alerts on 2026-12-25 at about 18:00-19:15Z.</doc>
      <code ref="logs/bridge.log.1">The last landing was 2026-12-12T18:02:42Z, so S3 pings stopped 13 days earlier.</code>
    </discrepancy>
    <discrepancy id="X-03">
      <doc ref="docs/05-platform-setup.md:815">The sensitive-strings list is untracked and lives in the home folder.</doc>
      <code ref="sensitive-strings.txt">A one-line file of that name has been tracked since commit 5c5adee2 (2026-09-29) and is in the mirrored folder; the home-folder file is absent (FR-068).</code>
    </discrepancy>
    <discrepancy id="X-04">
      <doc ref="docs/01-architecture.md:63">Auto Loader runs on a five-minute schedule; docs/03-data-model.md:169 says hourly.</doc>
      <code ref="resources/force_pipeline.job.yml:66">Every 2 hours at :03 (FR-026).</code>
    </discrepancy>
    <discrepancy id="X-05">
      <doc ref="docs/07-implementation-plan.md:287">ForceAgent runs hourly at :15; docs/03-data-model.md:533 also says :15.</doc>
      <code ref="infra/desktop/register-agent-task.ps1:92">Hourly at :11 (FR-039).</code>
    </discrepancy>
    <discrepancy id="X-06">
      <doc ref="docs/01-architecture.md:132">docker-compose.yml runs the entire pipeline locally, started by make demo; docs/05-platform-setup.md:1947 says make demo runs dbt build --target local.</doc>
      <code ref="scripts/demo.py:cmd_up">make demo loads display fixtures into Postgres and runs no dbt (FR-070). docs/07-implementation-plan.md:359 matches the code.</code>
    </discrepancy>
    <discrepancy id="X-07">
      <doc ref="docs/05-platform-setup.md:1948">make seed regenerates SWAPI seeds; make test runs dbt test --target local plus the agent fixtures.</doc>
      <code ref="Makefile:40">make seed exits 1 (FR-071); make test runs the unit suites.</code>
    </discrepancy>
    <discrepancy id="X-08">
      <doc ref="docs/05-platform-setup.md:649">Job 3, maintenance, runs weekly.</doc>
      <code ref="resources">No resource defines it (FR-072).</code>
    </discrepancy>
    <discrepancy id="X-09">
      <doc ref="docs/05-platform-setup.md:666">Job 4, refresh_dimensions, can be triggered by hand.</doc>
      <code ref="resources">No resource defines it (FR-073).</code>
    </discrepancy>
    <discrepancy id="X-10">
      <doc ref="docs/04-edge-simulators.md:460">The bridge's HTTP health endpoint is built in Phase 7.</doc>
      <code ref="ingest/bridge/bridge.py:438">Counters are logged only (FR-074).</code>
    </discrepancy>
    <discrepancy id="X-11">
      <doc ref="docs/04-edge-simulators.md:450">The bridge runs on the GCP e2-micro. The same document's Phase 3 staging note says desktop.</doc>
      <code ref="infra/desktop/register-bridge-task.ps1:119">It runs as a Windows task on the desktop (FR-075).</code>
    </discrepancy>
    <discrepancy id="X-12">
      <doc ref="docs/05-platform-setup.md:408">The dbt project has dim_species.csv, gold_deployment.sql, three singular tests and eight vars.</doc>
      <code ref="warehouse/dbt/dbt_project.yml:23">Neither file exists (FR-076); there are 11 singular tests and 13 vars.</code>
    </discrepancy>
    <discrepancy id="X-13">
      <doc ref="docs/05-platform-setup.md:506">The recompute lookback uses _ingest_ts and _last_built.</doc>
      <code ref="warehouse/dbt/models/gold/gold_sector_reading.sql">It uses arrival_ts and _gold_built_at (FR-037).</code>
    </discrepancy>
    <discrepancy id="X-14">
      <doc ref="docs/05-platform-setup.md:526">Job 1 runs dbt build --exclude gold_sector_baseline.</doc>
      <code ref="resources/force_pipeline.job.yml:110">It also excludes seeds, unit tests and assert_baseline_probe_only.</code>
    </discrepancy>
    <discrepancy id="X-15">
      <doc ref="docs/07-implementation-plan.md:289">The fixture suite passes across 3 runs each.</doc>
      <code ref="agent/eval_results.md">23 of 24 passed, 1 flaky (FR-046).</code>
    </discrepancy>
    <discrepancy id="X-16">
      <doc ref="README.md:121">decided_by is agent or user.</doc>
      <code ref="agent/run.py:78">The value is yoda_agent, as docs/03-data-model.md:489 says.</code>
    </discrepancy>
    <discrepancy id="X-17">
      <doc ref="docs/01-architecture.md:216">The agent is not yet built.</doc>
      <code ref="agent/run.py:main">It is built and scheduled.</code>
    </discrepancy>
    <discrepancy id="X-18">
      <doc ref="docs/05-platform-setup.md:209">Job 1 is not built yet; ingest/autoloader_bronze.py:5 says to run the notebook by hand.</doc>
      <code ref="resources/force_pipeline.job.yml:77">Job 1 runs the notebook.</code>
    </discrepancy>
    <discrepancy id="X-19">
      <doc ref="docs/05-platform-setup.md:44">.env.bridge holds only three keys; the bridge.py docstrings say the same.</doc>
      <code ref="ingest/bridge/bridge.py:ALLOWED_ENV_KEYS">Five keys are accepted, as docs/04-edge-simulators.md:508 says.</code>
    </discrepancy>
    <discrepancy id="X-20">
      <doc ref="resources/force_pipeline.job.yml:33">A comment says to add publish_serving as Job 1's third task.</doc>
      <code ref="serving/publish.py:main">Publishing is a separate desktop task, as docs/05-platform-setup.md:554 says.</code>
    </discrepancy>
    <discrepancy id="X-21">
      <doc ref="docs/04-edge-simulators.md:327">Temperature and thinking level for report inference are open.</doc>
      <code ref="intake/intake_core.py:DEFAULT_THINKING_LEVEL">Thinking level is minimal, as docs/04-edge-simulators.md:415 says.</code>
    </discrepancy>
    <discrepancy id="X-22">
      <doc ref="docs/08-ai-enrichment.md:32">Generation details are in a header comment in each CSV.</doc>
      <code ref="warehouse/dbt/seeds/dim_sector.provenance.json">They are in sidecar files; the CSVs have no header comment.</code>
    </discrepancy>
    <discrepancy id="X-23">
      <doc ref="edge/forcesim/signatures.py:44">The anomaly threshold is provisional; docs/00-session-handoff.md:75 and dbt_project.yml:24 agree.</doc>
      <code ref="serving/sql/views.sql">4.0 is in use as the dashboard's color band, which docs/03-data-model.md:303 names as its consumer.</code>
    </discrepancy>
    <discrepancy id="X-24">
      <doc ref="docs/02-event-contract.md:23">The example scan_id has 10 characters.</doc>
      <code ref="edge/forcesim/envelope.py:new_ulid">scan_id is a 26-character ULID.</code>
    </discrepancy>
    <discrepancy id="X-25">
      <doc ref="docs/06-yoda-agent.md:33">The decision log's file name is broken by a control character in place of "\a".</doc>
      <code ref="agent/run.py:append_ndjson">The file is logs/agent_decisions.ndjson.</code>
    </discrepancy>
    <discrepancy id="X-26">
      <doc ref="docs/00-session-handoff.md:146">The next action is Phase 0.</doc>
      <code ref="serving/publish.py:main">Code from the later phases exists; docs/07-implementation-plan.md:365 records Phase 8 as complete.</code>
    </discrepancy>
    <discrepancy id="X-27">
      <doc ref="scripts/faultlog_to_seed.py:4">The docstring quotes a dbt test for the fault reconciliation, then notes the join is in the checkpoint SQL.</doc>
      <code ref="ingest/phase4_checkpoint.sql">The checkpoint query is the only check, as docs/04-edge-simulators.md:197 says.</code>
    </discrepancy>
  </discrepancies>
  <open_questions>
    <question blocks="FR-054">Has the Databricks token been rotated since it was due to expire on 2026-12-23? Every call since 01:11Z that day returned HTTP 403.<option>It expired: rotate it</option><option>It was rotated, but an env file still holds the old one</option><option>The workspace is blocking calls for another reason</option></question>
    <question blocks="FR-001">Why has no probe data reached the bridge since 2026-12-12T18:02Z? This cannot be seen from the desktop.<option>The Pi or its probe service is down</option><option>The Pi cannot reach the broker (address, firewall or password)</option><option>It was stopped on purpose</option></question>
    <question blocks="FR-068">What is the 8-character value in the tracked sensitive-strings.txt, and is it sensitive? It was not judged here.<option>Sensitive: remove it and decide about git history and the mirror</option><option>Placeholder: delete the file or document it</option></question>
    <question blocks="FR-020">Does "no loss" include events in the dead-letter file?<option>No: build a replay path</option><option>Yes, kept on disk is enough: narrow the README claim</option><option>Stop acknowledging failed uploads, so the broker keeps them</option></question>
    <question blocks="FR-070">Is a full local pipeline on Postgres still wanted now that make demo uses fixtures?<option>Build it</option><option>Drop it, with the dbt local branches and the related doc sections</option></question>
    <question blocks="FR-072">Are Job 3 (maintenance) and Job 4 (dimension refresh) still wanted?<option>Build one or both</option><option>Drop both</option></question>
    <question blocks="FR-071">Should make seed and make inject exist?<option>Implement them over fetch_swapi.py and probe_ctl.py</option><option>Remove them</option></question>
    <question blocks="FR-075">Is the move to a cloud host with TLS still planned?<option>Yes, later</option><option>No: the desktop is the final design</option></question>
    <question blocks="FR-074">Is a bridge health endpoint still needed, given the S1 and S3 heartbeats?<option>Yes</option><option>No</option></question>
    <question blocks="FR-076">Is dim_species needed?<option>Yes</option><option>No: remove it from the docs</option></question>
    <question blocks="FR-044">What caused Gemini's permanent http_400 on 5 incidents on 2026-12-22 and 2026-12-23?<option>API key problem</option><option>Model or request format change</option><option>Something in the incident context</option></question>
    <question blocks="FR-046">Is one flaky fixture acceptable?<option>Yes: restate the checkpoint</option><option>No: fix the prompt or fixture</option></question>
    <question blocks="FR-026">Which Job 1 cadence do you intend?<option>Every 2 hours, as deployed</option><option>Another value within the quota</option></question>
    <question blocks="FR-039">Is :11 the intended agent start time?<option>Yes: correct the two documents</option><option>No: :15</option></question>
    <question blocks="FR-037">Should doc 05's recompute snippet match the model?<option>Update the snippet</option><option>Remove it</option></question>
    <question blocks="FR-043">Should an incident stood down only because the fleet was full be reconsidered later?<option>Yes</option><option>No: keep it permanent</option></question>
    <question blocks="nothing">Are the Phase 0 tools (phase0 models and seed, check_platform.py, gemini_probe.py) still needed?<option>Keep as a record</option><option>Remove</option></question>
    <question blocks="nothing">Who is the intended reader or user, and is the system meant to keep running or to stay a finished showcase?<option>Keep it running</option><option>Showcase only: demo and docs</option></question>
  </open_questions>
  <gate_report stage="requirements_code" date="2026-12-26">
    <check n="1" result="fixed">Script-checked: evidence kinds match every confidence tag, and every cited path, symbol and line exists; one wrong line number corrected. References to logs/ are local, untracked files.</check>
    <check n="2" result="fixed">All 42 components have a class and evidence; isSelectable moved from dead to incidental because it is called.</check>
    <check n="3" result="pass">All 6 conflict and 7 doc_only items appear in discrepancies or open_questions.</check>
    <check n="4" result="pass">Pattern search for tokens, private addresses, ping URLs, hosts and machine IDs found none; the sensitive-strings value is absent. Env files were not opened.</check>
    <check n="5" result="pass">git status shows only docs/KICKOFF/, which holds only this file.</check>
    <summary>76 requirements recorded. Most are built and tested; seven exist only in documents. The main finding is operational: no data has landed since 2026-12-12, and Databricks calls have returned 403 since 2026-12-23, around the documented token expiry. No document records either. Run on 2026-12-26 and passing: agent 585, edge 553 (1 skipped), ingest 401, intake 384, scripts 23, intake page 205, dashboard 49. Not run: the serving suite (it creates a local database), Pester, dbt tests, the demo and anything live, so tests in those areas are cited from their definitions. Unknown: why the probe is silent, whether the credentials were rotated, what Gemini's http_400 means, and what the tracked sensitive-strings value is. Agent fixture builders and some dbt YAML descriptions were not read in full.</summary>
  </gate_report>
</requirements_spec>

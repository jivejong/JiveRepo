<requirements_spec source="codebase_audit" version="0.1" project="Batcave_IDS">
  <goal>
    <idea>A local streaming pipeline that simulates villain-themed intrusions against an HTTP honeypot, lands the telemetry as Parquet, transforms it with dbt in DuckDB, and scores an LLM and a rule-based baseline at reconstructing attacker identity and MITRE ATT&amp;CK techniques against hidden ground truth.</idea>
    <problem>Per the docs, the primary audience is data engineering leads and recruiters who read the repository (CLAUDE.md "What this project is"). It demonstrates streaming ingestion, at-least-once landing, handling of malformed, duplicate and late data, a train/test boundary in a dbt model, and measured LLM triage. Track B adds an interactive console for a human player. No operational user is evidenced.</problem>
    <success>Documented: "someone clones this in 2028 and `make dev-up &amp;&amp; make attack` works" (docs/05-local-environment.md "Principle"). The Phase 7 checkpoint is a fresh clone running make dev-up, attack, transform and eval with only Docker and Python, plus a README a stranger can summarize in 30 seconds (docs/06 Phase 7). No quantitative accuracy target is stated.</success>
    <actors>
      <actor>Simulator CLI (services/simulator) driving the honeypot headlessly</actor>
      <actor>Honeypot HTTP clients (simulator, curl, any host process that can reach :8000)</actor>
      <actor>Human player via the static console SPA (console/) and the console backend (:8090)</actor>
      <actor>Operator running make targets, dbt, Dagster (:3000) and the Streamlit dashboard (:8501)</actor>
      <actor>Google Gemini API (optional, GEMINI_API_KEY)</actor>
      <actor>Redpanda broker and the consumer service (docker compose)</actor>
      <actor>GitHub Actions CI in the jivejong/Batcave_IDS mirror</actor>
      <actor>Repository readers inspecting the committed sample partition</actor>
    </actors>
  </goal>
  <tier>unset</tier>
  <requirements>
    <requirement id="FR-001" priority="unset" source="codebase" confidence="confirmed">
      <title>Honeypot logs every request</title>
      <statement>Given any HTTP request with a standard or nonstandard method on any path except GET /healthz, the honeypot returns the route's canned response and publishes one `request` event to topic attack.events, keyed by session_id.</statement>
      <evidence kind="code" ref="services/honeypot/app.py:_handle_request"/>
      <evidence kind="code" ref="services/honeypot/app.py:method_not_allowed"/>
      <evidence kind="doc" ref="docs/01-architecture.md:Honeypot"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py:test_absurd_http_methods_are_answered_not_405"/>
    </requirement>
    <requirement id="FR-002" priority="unset" source="codebase" confidence="confirmed">
      <title>Route table tiers and statuses</title>
      <statement>Given a path, the honeypot answers with a fixed tier and status: / 0/200; /login 1/401; /api/v1/status 1/200; /api/v1/users 2/200; /wayne-enterprises/payroll 2/403; /cave/vehicle-bay/status 2/200; /admin 3/401; /cave/archives/{id} 3/200, echoing the id; /api/v1/protocol/knightfall 4/403 with header X-Protocol-Status: exists. Any other path gets 0/404.</statement>
      <evidence kind="code" ref="services/honeypot/routes.py:_ROUTES"/>
      <evidence kind="doc" ref="docs/01-architecture.md:Honeypot route table"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py:test_route_status_codes"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py:test_knightfall_leaks_header_despite_403"/>
    </requirement>
    <requirement id="FR-003" priority="unset" source="codebase" confidence="confirmed">
      <title>Cookie sessionization with a gap</title>
      <statement>Given a request without the batcave_sid cookie, or with an unknown cookie, or one idle for at least SESSION_GAP_SECONDS (default 120), the honeypot mints a new UUID session_id and sets it as an httponly, samesite=strict cookie. Given a known, fresh cookie, it continues that session whatever the source IP or user agent. State lives in memory and is evicted after 4x the gap.</statement>
      <evidence kind="code" ref="services/honeypot/session.py:SessionTracker.session_id_for"/>
      <evidence kind="doc" ref="docs/02-data-model.md:Session derivation"/>
      <evidence kind="test" ref="tests/test_honeypot_session.py:test_gap_boundary_just_over_starts_new_session"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py:test_cookie_carries_session_across_rotated_identity"/>
    </requirement>
    <requirement id="FR-004" priority="unset" source="codebase" confidence="confirmed">
      <title>Health probe is not traffic</title>
      <statement>Given GET /healthz, the honeypot returns {"status":"ok"}, publishes no event and sets no cookie.</statement>
      <evidence kind="code" ref="services/honeypot/app.py:healthz"/>
      <evidence kind="doc" ref="docs/09-engineering-log.md:Docker's own healthcheck was polluting"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py:test_healthz_does_not_set_a_session_cookie"/>
    </requirement>
    <requirement id="FR-005" priority="unset" source="codebase" confidence="code_only">
      <title>Forwarded-for trust flag</title>
      <statement>Given HONEYPOT_TRUST_FORWARDED_FOR is 1, true or yes, source_ip is the first X-Forwarded-For entry. Otherwise it is the TCP peer address. docker-compose sets the flag to true.</statement>
      <evidence kind="code" ref="services/honeypot/app.py:_resolve_source_ip"/>
      <evidence kind="code" ref="docker-compose.yml:60"/>
      <evidence kind="doc" ref="docs/01-architecture.md:control channel table"/>
    </requirement>
    <requirement id="FR-006" priority="unset" source="codebase" confidence="confirmed">
      <title>Simulator control headers</title>
      <statement>X-Client-Ts populates client_ts (ISO-8601; unparseable gives null). X-Sim-Delay-Ms delays the response by that many ms (negative or invalid gives 0). X-Attempt-Id populates attempt_id. X-Run-Id populates run_id.</statement>
      <evidence kind="code" ref="services/honeypot/app.py:_parse_client_ts"/>
      <evidence kind="code" ref="services/honeypot/app.py:_parse_sim_delay_ms"/>
      <evidence kind="doc" ref="docs/01-architecture.md:The simulator's private control channel"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py:test_run_id_threaded_onto_event"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py:test_parse_attempt_id_present"/>
    </requirement>
    <requirement id="FR-007" priority="unset" source="codebase" confidence="confirmed">
      <title>Honeypot-executed pathologies</title>
      <statement>Given X-Sim-Pathology tokens, the honeypot changes the published event as follows. unkeyed: null key. undeserializable: raw non-JSON bytes. duplicate_delivery: the identical value produced twice. missing_source_ip / missing_path: field set to null. schema_drift: schema_version v2 plus tls_fingerprint. clock_skew_future_received_at: received_at moved 1 h ahead. clock_skew_negative_response: response_time_ms made negative.</statement>
      <evidence kind="code" ref="services/honeypot/app.py:_handle_request (lines 206-235)"/>
      <evidence kind="doc" ref="docs/03-attack-simulation.md:Deliberate data pathologies"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py:test_pathology_field_mutations"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py:test_pathology_duplicate_delivery_produces_two_identical_values"/>
    </requirement>
    <requirement id="FR-008" priority="unset" source="codebase" confidence="code_only">
      <title>Honeypot never acts on request content</title>
      <statement>Given any request body, the honeypot only records it as a UTF-8 string (invalid bytes replaced) and returns a static response. It never forwards or executes the body.</statement>
      <evidence kind="code" ref="services/honeypot/app.py:166-167"/>
      <evidence kind="code" ref="services/honeypot/routes.py:match_route"/>
      <evidence kind="doc" ref="CLAUDE.md:Hard constraints"/>
    </requirement>
    <requirement id="FR-009" priority="unset" source="codebase" confidence="code_only">
      <title>Headless attack CLI</title>
      <statement>Given `--villain SLUG` or `--all`, the simulator runs each villain `--runs` times (default 1) with all pathologies (unless `--no-pathologies`), time scale default 0.05, and seed `seed + villain_index*1000 + run`, and prints one line per run. An unknown slug, or neither option, exits with an argparse error.</statement>
      <evidence kind="code" ref="services/simulator/__main__.py:main"/>
      <evidence kind="code" ref="Makefile:28-32"/>
      <evidence kind="doc" ref="docs/05-local-environment.md:Makefile targets"/>
    </requirement>
    <requirement id="FR-010" priority="unset" source="codebase" confidence="confirmed">
      <title>Technique gating</title>
      <statement>Given a villain and a stage, the available techniques are exactly those whose min_intelligence, min_power and min_strength the villain's stats meet or exceed.</statement>
      <evidence kind="code" ref="services/simulator/catalog.py:gated_techniques"/>
      <evidence kind="doc" ref="docs/07-attack-chain.md:Gating"/>
      <evidence kind="test" ref="tests/test_simulator_catalog.py:test_ras_al_ghul_reaches_everything_except_privesc_exploit"/>
      <evidence kind="test" ref="transform/tests/assert_technique_gating_respected.sql"/>
    </requirement>
    <requirement id="FR-011" priority="unset" source="codebase" confidence="confirmed">
      <title>Success probability</title>
      <statement>For each attempt, p = base_success_rate × (0.5 + Σ weight_i × stat_i / 100) × retry_penalty^(technique_attempt_seq − 1) × stage difficulty_multiplier, clamped to [0.02, 0.95].</statement>
      <evidence kind="code" ref="services/simulator/probability.py:compute_probability"/>
      <evidence kind="doc" ref="docs/07-attack-chain.md:Success probability model"/>
      <evidence kind="test" ref="tests/test_simulator_probability.py:test_probability_clamped_to_bounds"/>
      <evidence kind="test" ref="transform/tests/assert_probability_calibration.sql"/>
    </requirement>
    <requirement id="FR-012" priority="unset" source="codebase" confidence="conflict">
      <title>Detection outcome</title>
      <statement>For each attempt, noise_generated = noise_level × technique_attempt_seq. Detection probability = min(0.85, 0.05 × noise × (1 − 0.7 × evasion)), where evasion = intelligence/100. A detection roll below that gives outcome `detected`, ahead of the success roll.</statement>
      <evidence kind="code" ref="services/simulator/probability.py:compute_detection_probability"/>
      <evidence kind="code" ref="services/simulator/probability.py:resolve_attempt"/>
      <evidence kind="test" ref="tests/test_simulator_probability.py:test_evasion_suppresses_detection"/>
      <evidence kind="doc" ref="docs/07-attack-chain.md:What makes an attempt detected"/>
    </requirement>
    <requirement id="FR-013" priority="unset" source="codebase" confidence="confirmed">
      <title>Stage machine progression</title>
      <statement>On entering a stage, gated candidates are shuffled with the run's RNG and the first one opens the stage. On failure, the villain stalls if failures ≥ failure_tolerance. Otherwise it pivots to the first untried candidate if targeting_precision ≥ 0.5, else retries while the next p ≥ 0.05, else pivots, else stalls. A stage with no candidates, or 400 attempts, stalls the run. `detected` neither clears a stage nor counts as a failure.</statement>
      <evidence kind="code" ref="services/simulator/machine.py:StageMachine.enter_stage"/>
      <evidence kind="code" ref="services/simulator/machine.py:_decide_next_action"/>
      <evidence kind="code" ref="services/simulator/machine.py:StageMachine.attempt"/>
      <evidence kind="doc" ref="docs/07-attack-chain.md:Stages"/>
      <evidence kind="test" ref="tests/test_simulator_session.py:test_technique_selection_reaches_the_whole_gated_catalog_over_many_seeds"/>
      <evidence kind="test" ref="tests/test_simulator_machine.py:test_seeded_attempt_sequence_is_pinned_across_the_stage_machine_extraction"/>
    </requirement>
    <requirement id="FR-014" priority="unset" source="codebase" confidence="code_only">
      <title>Autopilot grind continuation</title>
      <statement>After the stage loop ends, a headless villain that is not a clean operator keeps repeating its last technique as `retry` attempts until attempt_seq reaches request_budget (requests_per_min × session_duration_s / 60) or 400.</statement>
      <evidence kind="code" ref="services/simulator/session.py:run_scripted_session (lines 125-129)"/>
      <evidence kind="code" ref="services/simulator/machine.py:StageMachine.grind_attempt"/>
      <evidence kind="doc" ref="docs/03-attack-simulation.md:Layer 2"/>
    </requirement>
    <requirement id="FR-015" priority="unset" source="codebase" confidence="confirmed">
      <title>Layer 1 behavior profile</title>
      <statement>For each villain, pacing, jitter, duration, failure tolerance (1 + int((durability/100)^2 × 30)), body size, repetition, growth, tier aggression, evasion, precision, and UA rotation (intelligence ≥ 80) are derived from its six powerstats, never per villain.</statement>
      <evidence kind="code" ref="services/simulator/behavior.py:BehaviorProfile.from_villain"/>
      <evidence kind="doc" ref="docs/03-attack-simulation.md:Layer 1"/>
      <evidence kind="test" ref="tests/test_simulator_behavior.py:test_durability_drives_session_duration_and_tolerance"/>
    </requirement>
    <requirement id="FR-016" priority="unset" source="codebase" confidence="conflict">
      <title>Layer 2 villain signatures</title>
      <statement>The simulator changes each villain's request specs. Riddler: a riddle= parameter on every request. Two-Face: every spec sent twice. Joker: a 25% chance per request of an absurd method. Scarecrow: an extra GET /admin/NNNN 404 per spec. Bane: every spec collapsed to the deepest one. Penguin: IP rotation. Harley: burstiness 0.8. Mister Freeze: a 250 ms server delay. Ra's al Ghul and Catwoman: exit without the grind. Poison Ivy and Killer Croc: no signature.</statement>
      <evidence kind="code" ref="services/simulator/signatures.py:signature_for"/>
      <evidence kind="test" ref="tests/test_simulator_signatures.py:test_two_face_issues_every_request_twice"/>
      <evidence kind="doc" ref="docs/03-attack-simulation.md:Layer 2 — villain signatures"/>
    </requirement>
    <requirement id="FR-017" priority="unset" source="codebase" confidence="confirmed">
      <title>Synthetic per-run identity</title>
      <statement>Each run presents a source IP from 192.0.2.1-254 via X-Forwarded-For and a user agent from a fixed pool of six. Penguin draws a new IP per request; villains with intelligence ≥ 80 draw a new UA per request.</statement>
      <evidence kind="code" ref="services/simulator/identity.py:RunIdentity"/>
      <evidence kind="doc" ref="CLAUDE.md:Phase 3 status (RFC 5737 IPs)"/>
      <evidence kind="test" ref="tests/test_simulator_identity.py:test_source_ip_is_test_net"/>
    </requirement>
    <requirement id="FR-018" priority="unset" source="codebase" confidence="confirmed">
      <title>Attempt events and correlated traffic</title>
      <statement>For each attempt, the simulator publishes one `attempt` event keyed by session_id. If the technique has produces_traffic, it first sends that technique's request specs (after the signature) to the honeypot, each carrying X-Attempt-Id = attempt_id, X-Run-Id, and identity headers. Techniques without traffic send no request.</statement>
      <evidence kind="code" ref="services/simulator/machine.py:StageMachine._emit"/>
      <evidence kind="code" ref="services/simulator/traffic.py:_REQUEST_SPECS"/>
      <evidence kind="doc" ref="docs/07-attack-chain.md:Attempt event fields"/>
      <evidence kind="test" ref="tests/test_simulator_session.py:test_every_attempt_is_published_to_kafka_with_matching_key"/>
      <evidence kind="test" ref="tests/test_simulator_traffic.py:test_drive_honeypot_tags_every_request_with_attempt_id"/>
    </requirement>
    <requirement id="FR-019" priority="unset" source="codebase" confidence="confirmed">
      <title>One attack_run per run</title>
      <statement>At the end of each run, the simulator publishes one `attack_run` event keyed by run_id. It carries villain_slug, timestamps, duration, requests_sent (technique-driven only), attempts_made, max_stage_reached, run_outcome (`cleared` iff max_stage_reached ≥ 4), pathologies_enabled, timing_compression_factor and session_source.</statement>
      <evidence kind="code" ref="services/simulator/machine.py:StageMachine.finish"/>
      <evidence kind="doc" ref="docs/02-data-model.md:attack_runs"/>
      <evidence kind="test" ref="tests/test_consumer_schemas.py:test_landed_schema_covers_every_model_field"/>
    </requirement>
    <requirement id="FR-020" priority="unset" source="codebase" confidence="confirmed">
      <title>Simulator-side pathology injection</title>
      <statement>For each outgoing request, the simulator rolls every enabled per-request pathology at its rate in pathologies.yml. It sends malformed_body as `{"truncated": `, sets out_of_order (±30 s) and late_arrival (1-6 h old) through X-Client-Ts, and forwards the other tokens in X-Sim-Pathology. Burst gives a window of 10 attempts with no sleep. Schema_drift arms at a random attempt and stays on. Attempt and attack_run events are never corrupted.</statement>
      <evidence kind="code" ref="services/simulator/pathologies.py:PathologyInjector.decide"/>
      <evidence kind="code" ref="services/simulator/machine.py:StageMachine.start"/>
      <evidence kind="code" ref="services/simulator/pathologies.yml"/>
      <evidence kind="doc" ref="docs/03-attack-simulation.md:Deliberate data pathologies"/>
      <evidence kind="test" ref="tests/test_simulator_pathologies.py:test_rates_fire_at_roughly_their_configured_frequency"/>
      <evidence kind="test" ref="tests/test_simulator_session.py:test_pathologies_ride_headers_to_the_honeypot_and_run_id_is_stamped"/>
    </requirement>
    <requirement id="FR-021" priority="unset" source="codebase" confidence="code_only">
      <title>Session warm-up</title>
      <statement>Before entering a stage, the simulator sends GET / with X-Attempt-Id "session-bootstrap" and takes session_id from the batcave_sid cookie. If no cookie comes back, it raises RuntimeError.</statement>
      <evidence kind="code" ref="services/simulator/machine.py:StageMachine.start"/>
      <evidence kind="doc" ref="docs/03-attack-simulation.md:Reconciliation (one session warm-up request each)"/>
    </requirement>
    <requirement id="FR-022" priority="unset" source="codebase" confidence="confirmed">
      <title>Flush then commit</title>
      <statement>The consumer (group attack-events-writer, auto-commit off, earliest reset) buffers messages and flushes at CONSUMER_FLUSH_MAX_MESSAGES (default 5000) or CONSUMER_FLUSH_INTERVAL_S (default 30). It writes every Parquet and quarantine file before a synchronous offset commit. If a write fails, nothing is committed.</statement>
      <evidence kind="code" ref="services/consumer/consumer.py:LandingConsumer.flush_and_commit"/>
      <evidence kind="code" ref="services/consumer/__main__.py:build_consumer"/>
      <evidence kind="doc" ref="docs/01-architecture.md:Consumer"/>
      <evidence kind="test" ref="tests/test_consumer_loop.py:test_every_write_completes_before_the_offset_commit"/>
      <evidence kind="test" ref="tests/test_consumer_loop.py:test_a_failed_write_prevents_the_commit"/>
    </requirement>
    <requirement id="FR-023" priority="unset" source="codebase" confidence="confirmed">
      <title>Hive-partitioned landing by received_at</title>
      <statement>Each parsed event lands in data/raw/&lt;event_kind&gt;/dt=YYYY-MM-DD/hour=HH/part-&lt;uuid&gt;.parquet. The partition comes from received_at in UTC, never client_ts. Files are written to a temp name and then renamed.</statement>
      <evidence kind="code" ref="services/consumer/writer.py:partition_key"/>
      <evidence kind="code" ref="services/consumer/writer.py:write_parquet"/>
      <evidence kind="doc" ref="docs/01-architecture.md:Consumer"/>
      <evidence kind="test" ref="tests/test_consumer_loop.py:test_rows_are_partitioned_by_received_at_not_client_ts"/>
      <evidence kind="test" ref="tests/test_consumer_writer.py:test_write_parquet_lands_at_the_hive_path_and_leaves_no_temp_file"/>
    </requirement>
    <requirement id="FR-024" priority="unset" source="codebase" confidence="confirmed">
      <title>Undeserializable quarantine</title>
      <statement>Given a message value that is not JSON, or JSON that is not an object, the consumer writes data/quarantine/undeserializable/partition=P-offset=O.json holding the offset, key, error and base64 raw bytes. It commits that offset with the batch and keeps consuming. A replay overwrites the same file.</statement>
      <evidence kind="code" ref="services/consumer/consumer.py:LandingConsumer.handle"/>
      <evidence kind="code" ref="services/consumer/writer.py:write_quarantine"/>
      <evidence kind="doc" ref="docs/03-attack-simulation.md:pathology 6"/>
      <evidence kind="test" ref="tests/test_consumer_loop.py:test_undeserializable_is_quarantined_and_the_loop_continues"/>
      <evidence kind="test" ref="tests/test_consumer_writer.py:test_quarantine_is_idempotent_on_replay"/>
    </requirement>
    <requirement id="FR-025" priority="unset" source="codebase" confidence="tested">
      <title>Unusable received_at still lands</title>
      <statement>Given a parsed event whose received_at is missing or unparseable, the consumer partitions it by landed_at and lands it with the original value intact.</statement>
      <evidence kind="code" ref="services/consumer/consumer.py:LandingConsumer._partition_for"/>
      <evidence kind="test" ref="tests/test_consumer_loop.py:test_unusable_received_at_falls_back_to_landed_at"/>
    </requirement>
    <requirement id="FR-026" priority="unset" source="codebase" confidence="confirmed">
      <title>Declared landed schema with drift columns</title>
      <statement>Each landed row has the envelope fields, its kind's declared fields and the added kafka_partition, kafka_offset and landed_at. Fields not in the declaration land as string columns. headers, parameters and extracted_intent_flags land as JSON strings.</statement>
      <evidence kind="code" ref="services/consumer/schemas.py:landed_schema"/>
      <evidence kind="code" ref="services/consumer/writer.py:build_table"/>
      <evidence kind="doc" ref="docs/02-data-model.md:Shared event envelope"/>
      <evidence kind="test" ref="tests/test_consumer_writer.py:test_schema_drift_lands_as_an_extra_string_column"/>
      <evidence kind="test" ref="tests/test_consumer_schemas.py:test_landed_schema_covers_every_model_field"/>
    </requirement>
    <requirement id="FR-027" priority="unset" source="codebase" confidence="tested">
      <title>Graceful drain on signal</title>
      <statement>Given SIGTERM or SIGINT, the consumer stops polling, flushes and commits what is buffered, then closes.</statement>
      <evidence kind="code" ref="services/consumer/consumer.py:LandingConsumer.run"/>
      <evidence kind="test" ref="tests/test_consumer_loop.py:test_graceful_stop_drains_the_buffer_before_exit"/>
    </requirement>
    <requirement id="FR-028" priority="unset" source="codebase" confidence="confirmed">
      <title>Staging deduplication</title>
      <statement>For each landed kind (request, attempt, attack_run, chat_turn, counterstrike), staging keeps one row per event_id: the earliest received_at, then the lowest kafka_offset. For chat_turn, a non-null user_text wins remaining ties. Distinct-event_id duplicates (Two-Face) survive.</statement>
      <evidence kind="code" ref="transform/models/staging/stg_attack_events_typed.sql:deduplicated"/>
      <evidence kind="code" ref="transform/models/staging/stg_botchat_turns.sql:deduplicated"/>
      <evidence kind="doc" ref="docs/02-data-model.md:staging"/>
      <evidence kind="test" ref="transform/tests/assert_twoface_duplicates_survive.sql"/>
      <evidence kind="test" ref="transform/models/staging/schema.yml:stg_attack_events.event_id unique"/>
    </requirement>
    <requirement id="FR-029" priority="unset" source="codebase" confidence="confirmed">
      <title>Quarantine flagging, never dropping</title>
      <statement>A request row is flagged with quarantine_reason null_event_id, null_received_at, null_path or future_received_at (received_at &gt; landed_at + 1 min). Flagged rows go to fct_quarantined_events; clean rows go to fct_attack_events and the feature models.</statement>
      <evidence kind="code" ref="transform/models/staging/stg_attack_events_typed.sql:typed"/>
      <evidence kind="code" ref="transform/models/marts/fct_quarantined_events.sql"/>
      <evidence kind="doc" ref="docs/02-data-model.md:staging"/>
      <evidence kind="test" ref="transform/models/staging/schema.yml:quarantine_reason accepted_values"/>
    </requirement>
    <requirement id="FR-030" priority="unset" source="codebase" confidence="confirmed">
      <title>JSON body validity</title>
      <statement>body_is_valid_json is null when there is no body or the body does not start with { or [. Otherwise it is json_valid(body).</statement>
      <evidence kind="code" ref="transform/macros/is_valid_json.sql:is_valid_json"/>
      <evidence kind="doc" ref="docs/09-engineering-log.md:is_valid_json marked 43 of 59"/>
      <evidence kind="test" ref="tests/test_dbt_macros.py:test_only_json_shaped_bodies_are_ever_judged"/>
    </requirement>
    <requirement id="FR-031" priority="unset" source="codebase" confidence="conflict">
      <title>invalid_body_ratio</title>
      <statement>invalid_body_ratio = avg(case when body_is_valid_json then 0.0 else 1.0 end), so a null-valued request counts as invalid. In the live warehouse, every session reads 1.0: 5728 null, 0 true and 31 false in fct_attack_events. The feature reaches the LLM context.</statement>
      <evidence kind="code" ref="transform/models/intermediate/int_session_features_observed.sql:259"/>
      <evidence kind="code" ref="services/triage/context.py:FEATURE_COLUMNS"/>
      <evidence kind="doc" ref="transform/macros/is_valid_json.sql:header comment"/>
    </requirement>
    <requirement id="FR-032" priority="unset" source="codebase" confidence="conflict">
      <title>Negative response_time_ms kept raw</title>
      <statement>Negative response_time_ms values pass through staging and fct_attack_events unchanged (17 rows live) and are averaged into mean_response_time_ms. mart_reconciliation counts them.</statement>
      <evidence kind="code" ref="transform/models/staging/stg_attack_events_typed.sql:63"/>
      <evidence kind="code" ref="transform/models/intermediate/int_session_features_observed.sql:253"/>
      <evidence kind="code" ref="transform/models/marts/mart_reconciliation.sql:metrics ord 11-12"/>
      <evidence kind="doc" ref="docs/03-attack-simulation.md:pathology 9 (clamp to null)"/>
    </requirement>
    <requirement id="FR-033" priority="unset" source="codebase" confidence="confirmed">
      <title>Observed session features</title>
      <statement>From non-quarantined requests ordered by received_at, the model emits one row per session_id with request_count, duration_s (floor 0.001), requests_per_min (cap 600), max_path_tier, error_ratio, distinct IPs and UAs, null_ip_ratio, inter_request_stddev_ms, body stats, body_bytes_trend (Pearson vs order, 0 if constant), path entropy and distinct paths, exact_duplicate_path_pairs (paths with count &gt; 1), wasted_request_ratio, time_to_tier3_s (null if never), late_arrival_count (client_ts &gt; 30 min older than received_at), riddle_param_count and evidence counts.</statement>
      <evidence kind="code" ref="transform/models/intermediate/int_session_features_observed.sql"/>
      <evidence kind="code" ref="transform/models/intermediate/int_session_events.sql"/>
      <evidence kind="doc" ref="docs/02-data-model.md:int_session_features_observed"/>
      <evidence kind="test" ref="transform/tests/assert_no_negative_durations.sql"/>
      <evidence kind="test" ref="transform/tests/assert_session_ordering_preserved.sql"/>
    </requirement>
    <requirement id="FR-034" priority="unset" source="codebase" confidence="confirmed">
      <title>Streak evidence features</title>
      <statement>repeated_auth_failure_runs counts maximal runs of consecutive 401s of length ≥ 3. path_enumeration_runs counts runs of first-seen paths of length ≥ 3. sensitive_data_access_runs counts runs of tier ≥ 3 requests of length ≥ 2. The minimum lengths are dbt vars.</statement>
      <evidence kind="code" ref="transform/models/intermediate/int_session_features_observed.sql:streak_counts"/>
      <evidence kind="code" ref="transform/dbt_project.yml:27-29"/>
      <evidence kind="doc" ref="docs/02-data-model.md:Feature-definition ambiguity pass"/>
      <evidence kind="test" ref="transform/tests/assert_high_observability_techniques_leave_evidence.sql"/>
    </requirement>
    <requirement id="FR-035" priority="unset" source="codebase" confidence="confirmed">
      <title>Traversal and injection matchers</title>
      <statement>traversal_pattern_count and injection_pattern_count count requests whose lowercased path + query + body match the traversal set (../ and its encodings) or the injection set (; or %3b followed by a command, |, backtick, $(, union select, ' or 1=1, &lt;script). The two sets do not overlap on catalog payloads.</statement>
      <evidence kind="code" ref="transform/macros/attack_patterns.sql"/>
      <evidence kind="doc" ref="docs/02-data-model.md:traversal_pattern_count"/>
      <evidence kind="test" ref="tests/test_dbt_attack_patterns.py:test_traversal_and_injection_do_not_overlap"/>
    </requirement>
    <requirement id="FR-036" priority="unset" source="codebase" confidence="code_only">
      <title>Chat features</title>
      <statement>chat_turns_completed = count(distinct turn_number). probe_engagement_ratio = average over user rows of (not refused and at least one flag). intent_flags_triggered = sum of flag-array lengths. All are 0 for sessions without chat.</statement>
      <evidence kind="code" ref="transform/models/intermediate/int_session_features_observed.sql:chat"/>
      <evidence kind="doc" ref="docs/09-engineering-log.md:Three chat features"/>
    </requirement>
    <requirement id="FR-037" priority="unset" source="codebase" confidence="confirmed">
      <title>Ground-truth session and stage features</title>
      <statement>int_session_features_truth (per session: stages cleared, attempts, success rate, technique/attack/tactic sets, retry/pivot ratios, attempts_per_stage_reached, noise, detected count, abandoned flag) and int_stage_progression (per session-stage: attempts, successes, pivots, retries, cleared_at, dwell) are computed from attempts only.</statement>
      <evidence kind="code" ref="transform/models/intermediate/int_session_features_truth.sql"/>
      <evidence kind="code" ref="transform/models/intermediate/int_stage_progression.sql"/>
      <evidence kind="doc" ref="docs/02-data-model.md:int_session_features_truth"/>
      <evidence kind="test" ref="transform/tests/assert_stage_monotonic.sql"/>
    </requirement>
    <requirement id="FR-038" priority="unset" source="codebase" confidence="confirmed">
      <title>Threat score</title>
      <statement>For each session, threat_score = 25·tier/4 + 15·enumeration + 15·exploit evidence (cap 3) + 10·auth failure (cap 1) + 10·error_ratio + 10·(1 − min(stddev/1000, 1)) + 10·evasion + 5·ln(1+rpm)/ln(601), rounded to 2 places. Each component is a column. above_triage_threshold = score ≥ var triage_threshold (60). Chat features are not components.</statement>
      <evidence kind="code" ref="transform/models/marts/mart_threat_scores.sql"/>
      <evidence kind="doc" ref="docs/02-data-model.md:Threat score"/>
      <evidence kind="test" ref="transform/tests/assert_threat_score_bounds.sql"/>
      <evidence kind="test" ref="transform/tests/assert_chat_features_excluded_from_threat_score.sql"/>
    </requirement>
    <requirement id="FR-039" priority="unset" source="codebase" confidence="confirmed">
      <title>Observed/truth lineage boundary</title>
      <statement>The build fails if any model tagged triage_input has an ancestor that is tagged ground_truth or is one of stg_attack_attempts, stg_attack_runs, int_stage_progression or int_session_features_truth. attempt_id is stripped before any triage_input model.</statement>
      <evidence kind="code" ref="tests/test_no_ground_truth_leakage.py:find_leaks"/>
      <evidence kind="code" ref="transform/models/staging/stg_attack_events.sql"/>
      <evidence kind="code" ref="transform/models/intermediate/int_request_attempt_link.sql"/>
      <evidence kind="doc" ref="docs/02-data-model.md:assert_no_ground_truth_leakage"/>
      <evidence kind="test" ref="tests/test_no_ground_truth_leakage.py:test_no_triage_input_model_descends_from_ground_truth"/>
      <evidence kind="test" ref="transform/tests/assert_no_attempt_id_in_triage_input.sql"/>
    </requirement>
    <requirement id="FR-040" priority="unset" source="codebase" confidence="conflict">
      <title>Correlation identifiers inside triage_input models</title>
      <statement>stg_attack_events, int_session_events, int_session_features_observed, mart_threat_scores and fct_attack_events carry run_id. stg_attack_events also carries the raw request headers JSON, which holds the x-attempt-id, x-run-id and x-sim-pathology values (5783 of 5787 live rows contain x-attempt-id). context.py does not send run_id or headers to the LLM.</statement>
      <evidence kind="code" ref="transform/models/staging/stg_attack_events.sql:19,34"/>
      <evidence kind="code" ref="services/honeypot/app.py:199"/>
      <evidence kind="code" ref="transform/models/marts/mart_threat_scores.sql:46"/>
      <evidence kind="doc" ref="docs/04-llm-triage.md:Input contract (Excluded: run_id, attempt_id)"/>
    </requirement>
    <requirement id="FR-041" priority="unset" source="codebase" confidence="confirmed">
      <title>Data-quality assertions</title>
      <statement>`dbt build` fails when any of these is true:
- a calibration gap is beyond 3 binomial SE and 0.02 for techniques with ≥ 30 scoreable attempts;
- gating is violated;
- a stage is entered without the previous one cleared (from stage 2);
- a qualifying Two-Face session lost its repeated paths;
- fewer than 50% of Two-Face sessions qualify;
- a schema_version other than v1 or v2 appears;
- the villain count is not 12;
- received_at goes backwards within a session;
- a derived duration is negative;
- a committed chat_turn sample row has a non-null user_text;
- a high-observability technique leaves zero evidence.</statement>
      <evidence kind="code" ref="transform/tests/"/>
      <evidence kind="doc" ref="docs/02-data-model.md:Tests"/>
      <evidence kind="test" ref="transform/tests/assert_probability_calibration.sql"/>
      <evidence kind="test" ref="transform/tests/assert_no_user_text_in_sample.sql"/>
    </requirement>
    <requirement id="FR-042" priority="unset" source="codebase" confidence="confirmed">
      <title>Tolerant raw source read</title>
      <statement>Given an event kind with no landed Parquet, staging reads a typed empty relation. Otherwise it reads the glob with hive_partitioning, union_by_name and pinned dt DATE / hour VARCHAR. An unknown kind with no column list fails compilation.</statement>
      <evidence kind="code" ref="transform/macros/raw_events.sql:raw_events"/>
      <evidence kind="code" ref="transform/macros/empty_event_relation.sql"/>
      <evidence kind="doc" ref="docs/06-implementation-plan.md:Phase 5 traps"/>
      <evidence kind="test" ref="tests/test_dbt_empty_relations.py:test_empty_relation_is_valid_sql_and_returns_no_rows"/>
    </requirement>
    <requirement id="FR-043" priority="unset" source="codebase" confidence="code_only">
      <title>Reconciliation mart</title>
      <statement>mart_reconciliation emits 19 ordered metric rows covering requests sent, landed (distinct partition/offset), deduped, duplicate copies, quarantined by reason, clean, invalid bodies, null IPs, negative response times (raw and deduped), drifted schema, late arrivals (raw and post-quarantine), attempts vs attempts_made, runs and sessions. `make reconcile` prints it.</statement>
      <evidence kind="code" ref="transform/models/marts/mart_reconciliation.sql"/>
      <evidence kind="code" ref="Makefile:141-142"/>
      <evidence kind="doc" ref="docs/03-attack-simulation.md:Reconciliation"/>
    </requirement>
    <requirement id="FR-044" priority="unset" source="codebase" confidence="code_only">
      <title>Ground-truth analytic marts</title>
      <statement>The project builds:
- mart_killchain_funnel: stage × villain enter/clear counts, mean attempts, dwell, clear_rate.
- mart_technique_efficacy: technique × villain observed vs computed rate, over non-detected attempts.
- mart_detection_correlation: technique evidence volume via attempt_id, plus a left_evidence flag.
- mart_remediation: predicted techniques joined to the mitigations seed, keeping null mitigations.</statement>
      <evidence kind="code" ref="transform/models/marts/mart_killchain_funnel.sql"/>
      <evidence kind="code" ref="transform/models/marts/mart_technique_efficacy.sql"/>
      <evidence kind="code" ref="transform/models/marts/mart_detection_correlation.sql"/>
      <evidence kind="code" ref="transform/models/marts/mart_remediation.sql"/>
      <evidence kind="doc" ref="docs/02-data-model.md:marts"/>
    </requirement>
    <requirement id="FR-045" priority="unset" source="codebase" confidence="code_only">
      <title>Evaluation marts</title>
      <statement>fct_triage_evaluations scores exact, top-3 (suspect + JSON alternates) and archetype matches. fct_technique_evaluations gives predicted vs attempted per order × the 23 catalog techniques, with outcome_class. Both inner-join fct_attack_runs and keep only session_source='headless'. mart_detection_coverage reports recall per source by tier (high, partial, low_camouflaged = valid_accounts, low_no_evidence), with catalog, reachable and attempt counts.</statement>
      <evidence kind="code" ref="transform/models/marts/fct_triage_evaluations.sql"/>
      <evidence kind="code" ref="transform/models/marts/fct_technique_evaluations.sql"/>
      <evidence kind="code" ref="transform/models/marts/mart_detection_coverage.sql"/>
      <evidence kind="doc" ref="docs/04-llm-triage.md:Evaluation"/>
    </requirement>
    <requirement id="FR-046" priority="unset" source="codebase" confidence="code_only">
      <title>Warehouse materialization</title>
      <statement>All dbt models except the ephemeral stg_attack_events_typed materialize as tables in data/warehouse.duckdb, with session TimeZone UTC.</statement>
      <evidence kind="code" ref="transform/dbt_project.yml:62-64"/>
      <evidence kind="code" ref="transform/profiles.yml:18"/>
      <evidence kind="doc" ref="CLAUDE.md:Phase 5 findings (tables)"/>
    </requirement>
    <requirement id="FR-047" priority="unset" source="codebase" confidence="conflict">
      <title>Batch triage trigger</title>
      <statement>`make triage` selects up to --limit (default 60) sessions with above_triage_threshold, highest score first, including already-triaged ones. `--stratified-per-villain N` instead takes the top N per villain regardless of threshold. Each selected session gets a baseline order, plus an LLM order when GEMINI_API_KEY is set. Then `dbt run --select fct_intervention_orders+` runs.</statement>
      <evidence kind="code" ref="services/triage/__main__.py:_select_sessions"/>
      <evidence kind="code" ref="services/triage/__main__.py:run_triage"/>
      <evidence kind="code" ref="Makefile:123-133"/>
      <evidence kind="doc" ref="docs/04-llm-triage.md:Trigger"/>
    </requirement>
    <requirement id="FR-048" priority="unset" source="codebase" confidence="confirmed">
      <title>Prediction store keyed per session and source</title>
      <statement>Each prediction is written to raw_triage_predictions with order_id "&lt;session_id&gt;:&lt;source&gt;", replacing any earlier row for that pair. A parse-failed LLM result still writes a row. The table has no run or snapshot identity.</statement>
      <evidence kind="code" ref="services/triage/store.py:_order_id"/>
      <evidence kind="code" ref="services/triage/store.py:write_llm_order"/>
      <evidence kind="doc" ref="docs/06-implementation-plan.md:Phase 12"/>
      <evidence kind="test" ref="tests/test_triage_console_triage.py:test_re_triaging_the_same_session_overwrites_rather_than_duplicates"/>
    </requirement>
    <requirement id="FR-049" priority="unset" source="codebase" confidence="conflict">
      <title>Baseline attribution</title>
      <statement>The baseline z-scores 13 observed features and builds per-villain centroids from every session in the warehouse that has a fct_attack_runs label. That includes the session being scored and console sessions. Six hard rules (Riddler, Penguin, Poison Ivy, Scarecrow, Ra's al Ghul, Killer Croc) are checked in that order, and the first match wins with confidence 0.9. Otherwise the nearest centroid wins with confidence 1/(1+d). Alternates are the next two nearest. suspected_archetype is looked up from the predicted villain.</statement>
      <evidence kind="code" ref="services/triage/baseline.py:build_reference_profiles"/>
      <evidence kind="code" ref="services/triage/baseline.py:classify_villain"/>
      <evidence kind="test" ref="tests/test_triage_baseline.py:test_hard_discriminator_overrides_nearest_centroid"/>
      <evidence kind="doc" ref="services/triage/baseline.py:module docstring"/>
    </requirement>
    <requirement id="FR-050" priority="unset" source="codebase" confidence="confirmed">
      <title>Baseline technique reconstruction</title>
      <statement>The baseline predicts a technique only when its mapped evidence feature is &gt; 0, using six mappings (active_scan, account_discovery → path_enumeration_runs; brute_force → repeated_auth_failure_runs; exploit_public_app → traversal; exploit_remote_svc → injection; data_local_system → sensitive_data_access_runs).</statement>
      <evidence kind="code" ref="services/triage/baseline.py:classify_techniques"/>
      <evidence kind="doc" ref="docs/04-llm-triage.md:Baseline"/>
      <evidence kind="test" ref="tests/test_triage_baseline.py:test_technique_evidence_rules_match_the_enforced_mapping"/>
    </requirement>
    <requirement id="FR-051" priority="unset" source="codebase" confidence="confirmed">
      <title>LLM input context</title>
      <statement>For each session, the LLM receives session_id, an explicit list of 31 observed features, the threat score and its components, the path sequence (all of it if ≤ 40, else first 20 + marker + last 20), the status-code distribution, distinct UAs, up to 5 bodies truncated to 200 chars, one source IP as an a.b.c.x prefix, and chat turn metadata (no user_text, no bot_text).</statement>
      <evidence kind="code" ref="services/triage/context.py:build_session_context"/>
      <evidence kind="doc" ref="docs/04-llm-triage.md:Input contract"/>
      <evidence kind="test" ref="tests/test_triage_context.py:test_path_sequence_truncates_at_forty_keeping_first_and_last_twenty"/>
    </requirement>
    <requirement id="FR-052" priority="unset" source="codebase" confidence="confirmed">
      <title>LLM call and defensive parse</title>
      <statement>The triage call uses Gemini model TRIAGE_MODEL (default gemini-3.1-flash-lite), temperature 0, response_schema TriageOutput and a TRIAGE_TIMEOUT_S timeout (default 30 s). A transport error gets one retry after 2 s. A parse failure gets one repair retry. If both fail, the result is parse_failed=true and nothing is raised.</statement>
      <evidence kind="code" ref="services/triage/llm.py:_call"/>
      <evidence kind="code" ref="services/triage/llm.py:triage_session"/>
      <evidence kind="doc" ref="docs/04-llm-triage.md:Configuration"/>
      <evidence kind="test" ref="tests/test_triage_llm.py:test_triage_session_never_raises_on_transport_failure"/>
    </requirement>
    <requirement id="FR-053" priority="unset" source="codebase" confidence="conflict">
      <title>Hallucination validation</title>
      <statement>hallucinated_villain is true when suspected_villain is not in dim_villains and is not "unknown". hallucinated_technique_count counts attack_ids not in dim_techniques. Raw values are kept. alternate_suspects is not validated.</statement>
      <evidence kind="code" ref="services/triage/llm.py:validate"/>
      <evidence kind="test" ref="tests/test_triage_llm.py:test_validate_flags_an_unknown_villain_but_keeps_the_value"/>
      <evidence kind="doc" ref="docs/04-llm-triage.md:Output contract (validate every slug)"/>
    </requirement>
    <requirement id="FR-054" priority="unset" source="codebase" confidence="confirmed">
      <title>System prompt rendering</title>
      <statement>The system prompt is rendered from prompts/v1/system_template.md with the roster, archetypes, 12 signature notes and the technique catalog, without the observability column. A roster villain with no note raises. Every order records prompt_version v1.</statement>
      <evidence kind="code" ref="services/triage/prompt.py:build_system_prompt"/>
      <evidence kind="doc" ref="docs/04-llm-triage.md:Prompt design"/>
      <evidence kind="test" ref="tests/test_triage_prompt.py:test_observability_is_never_leaked"/>
      <evidence kind="test" ref="tests/test_triage_prompt.py:test_missing_signature_note_raises_rather_than_silently_omitting"/>
    </requirement>
    <requirement id="FR-055" priority="unset" source="codebase" confidence="conflict">
      <title>Evaluation report</title>
      <statement>`make eval` prints eval-boundary counts (total, console-excluded, orphaned), an attribution table by source, a confusion matrix per source, technique precision/recall/F1 with the mean count of unknown-catalog IDs, and detection coverage. `make coverage` prints coverage only.</statement>
      <evidence kind="code" ref="services/triage/__main__.py:run_eval"/>
      <evidence kind="code" ref="services/triage/__main__.py:run_coverage"/>
      <evidence kind="doc" ref="docs/04-llm-triage.md:Evaluation"/>
    </requirement>
    <requirement id="FR-056" priority="unset" source="codebase" confidence="confirmed">
      <title>Console session lifecycle</title>
      <statement>GET /api/villains returns 12 villains with stats and per-stage gating reach. POST /api/session with a known slug creates a StageMachine (unseeded RNG, pathologies enabled, timing factor 1.0, no sleeps, session_source console), runs the warm-up and enters stage 1. An unknown slug or session gets 404.</statement>
      <evidence kind="code" ref="services/console/app.py:create_session"/>
      <evidence kind="code" ref="services/console/state.py:SessionRegistry.create"/>
      <evidence kind="doc" ref="docs/08-interactive-experience.md:Console shell"/>
      <evidence kind="test" ref="tests/test_console_api.py:test_list_villains_returns_all_twelve_with_live_gating"/>
      <evidence kind="test" ref="tests/test_console_api.py:test_create_session_rejects_unknown_villain"/>
    </requirement>
    <requirement id="FR-057" priority="unset" source="codebase" confidence="confirmed">
      <title>Player attempts</title>
      <statement>POST /attempt with a technique outside the current candidates, or one already abandoned this stage, returns 400; on a finished run it returns 409. The server labels each attempt initial, retry or pivot. A stage-4 success sets batbot_pending; a lower-stage success enters the next stage. A stall (tolerance, no alternatives, 400 attempts) finishes the run and starts the finale.</statement>
      <evidence kind="code" ref="services/console/app.py:attempt"/>
      <evidence kind="doc" ref="docs/08-interactive-experience.md:Stage terminal"/>
      <evidence kind="test" ref="tests/test_console_api.py:test_attempt_rejects_a_technique_not_offered_this_stage"/>
      <evidence kind="test" ref="tests/test_console_api.py:test_clearing_stage_four_delivers_the_bat_bot_instead_of_finishing"/>
    </requirement>
    <requirement id="FR-058" priority="unset" source="codebase" confidence="confirmed">
      <title>Bat bot conversation</title>
      <statement>/batbot/start returns 409 unless batbot_pending is set and no conversation exists. Each /batbot/reply classifies the text with the v1 keyword module (flags, refused, engaged = not refused and has flags) and emits a user row and the next bot row with the same turn_number. The sequence is rapport, then probe 1 always, further probes only while engaged (max 3), then reveal: 3 to 5 bot turns. Reveal finishes the run as cleared. Without a key, bot_text is scripted; with one, Gemini runs at temperature 0.7.</statement>
      <evidence kind="code" ref="services/console/batbot.py:BatBotConversation.reply"/>
      <evidence kind="code" ref="services/console/batbot.py:extract_signals"/>
      <evidence kind="code" ref="services/console/app.py:batbot_start"/>
      <evidence kind="doc" ref="docs/08-interactive-experience.md:Bat bot"/>
      <evidence kind="test" ref="tests/test_console_batbot.py:test_always_engaged_input_terminates_at_exactly_five_turns"/>
      <evidence kind="test" ref="tests/test_console_batbot.py:test_always_refused_input_terminates_at_the_three_turn_floor"/>
    </requirement>
    <requirement id="FR-059" priority="unset" source="codebase" confidence="confirmed">
      <title>Finale pipeline</title>
      <statement>When a console run finishes, a daemon thread:
- polls raw attack_run Parquet for the session (≤ 45 s);
- takes a process-wide warehouse lock (≤ 120 s);
- runs a dbt subset (timeout 60 s);
- checks for a mart_threat_scores row;
- triages that console session alone, with no threshold;
- publishes 11 counterstrike events.
Any failure gives state `failed` with a reason that includes dbt's stdout, plus a degraded script. GET /finale/status reports the state, with terminal true only on ready or failed.</statement>
      <evidence kind="code" ref="services/console/finale.py:run_finale_pipeline"/>
      <evidence kind="code" ref="services/triage/console_triage.py:triage_console_session"/>
      <evidence kind="doc" ref="docs/08-interactive-experience.md:Getting from a finished run to a prediction"/>
      <evidence kind="test" ref="tests/test_console_finale.py:test_concurrent_finales_never_run_the_warehouse_phases_at_once"/>
      <evidence kind="test" ref="tests/test_triage_console_triage.py:test_refuses_a_headless_session"/>
    </requirement>
    <requirement id="FR-060" priority="unset" source="codebase" confidence="confirmed">
      <title>Idempotent finish</title>
      <statement>POST /finish on an unfinished session sets the outcome to cleared if max_stage ≥ 4, else stalled, publishes attack_run and starts the finale once. On a finished session it only returns state.</statement>
      <evidence kind="code" ref="services/console/app.py:finish"/>
      <evidence kind="code" ref="services/console/state.py:SessionRegistry.start_finale"/>
      <evidence kind="doc" ref="docs/08-interactive-experience.md"/>
      <evidence kind="test" ref="tests/test_console_api.py:test_a_played_session_reaches_a_terminal_state_and_finishes_exactly_once"/>
    </requirement>
    <requirement id="FR-061" priority="unset" source="codebase" confidence="confirmed">
      <title>Counterstrike readout</title>
      <statement>Every readout line starts with "[BATCOMPUTER → LUTHOR-RELAY-07]". Only the SUSPECT line carries attributed_villain_slug and confidence, taken from the triage prediction. Line 8 carries T1561.002 and line 9 (CAPTURE) carries T1529. An empty technique list renders "NONE".</statement>
      <evidence kind="code" ref="services/console/counterstrike.py:build_script"/>
      <evidence kind="doc" ref="docs/08-interactive-experience.md:Counterstrike"/>
      <evidence kind="test" ref="tests/test_console_counterstrike.py:test_build_script_populates_attack_id_only_on_wiper_and_shutdown_lines"/>
    </requirement>
    <requirement id="FR-062" priority="unset" source="codebase" confidence="code_only">
      <title>Static console SPA</title>
      <statement>console/ is a no-build SPA served on :8091 that calls http://localhost:8090. A SIMULATION frame is present from first paint. It never requests fullscreen. It shows a blocking consent panel before calling /batbot/start and polls finale status until terminal.</statement>
      <evidence kind="code" ref="console/index.html:18-20"/>
      <evidence kind="code" ref="console/app.js:18"/>
      <evidence kind="code" ref="console/app.js:renderBatBotConsent"/>
      <evidence kind="doc" ref="docs/08-interactive-experience.md:Console shell"/>
    </requirement>
    <requirement id="FR-063" priority="unset" source="codebase" confidence="code_only">
      <title>Console stack overrides</title>
      <statement>`make console` recreates the honeypot with SESSION_GAP_SECONDS=900 and the consumer with CONSUMER_FLUSH_INTERVAL_S=3, then starts the backend on :8090.</statement>
      <evidence kind="code" ref="Makefile:60-63"/>
      <evidence kind="doc" ref="docs/02-data-model.md:Phase 8 raises it for the console stack"/>
    </requirement>
    <requirement id="FR-064" priority="unset" source="codebase" confidence="confirmed">
      <title>Read-only dashboard</title>
      <statement>The Streamlit app on :8501 opens the warehouse read_only for each query and retries duckdb.IOException 5 times at 0.5 s before showing "Warehouse busy". It renders seven panels: funnel, efficacy, retry vs pivot (labelled ground truth), detection coverage, suspect ranking, reconstruction comparison and remediation.</statement>
      <evidence kind="code" ref="dashboard/app.py:_query"/>
      <evidence kind="doc" ref="docs/05-local-environment.md:Mitigation"/>
      <evidence kind="test" ref="tests/test_dashboard.py:test_dashboard_renders_all_seven_panels"/>
    </requirement>
    <requirement id="FR-065" priority="unset" source="codebase" confidence="code_only">
      <title>Dagster orchestration</title>
      <statement>Dagster defines:
- a raw_events observable asset (a digest of data/raw);
- dbt_upstream (`dbt build` excluding fct_intervention_orders+);
- the triage/raw_triage_predictions asset (run_triage, limit 60);
- dbt_evaluation (`dbt run fct_intervention_orders+`);
- a batcave_pipeline job, a */15 schedule, and a sensor (≥ 60 s) that requests a run when the digest changes.
Pool duckdb_writer is limited to 1, and runs to 1 when DAGSTER_HOME is set.</statement>
      <evidence kind="code" ref="orchestration/definitions.py:defs"/>
      <evidence kind="code" ref="orchestration/dagster_home/dagster.yaml"/>
      <evidence kind="doc" ref="docs/01-architecture.md:Orchestration"/>
    </requirement>
    <requirement id="FR-066" priority="unset" source="codebase" confidence="confirmed">
      <title>Sample partition regeneration</title>
      <statement>`make sample-partition` needs a warehouse and at least one part-*.parquet file. It deletes every sample-0.parquet, picks one session per villain (in priority order: has chat_turn, has counterstrike, new rare high-observability technique, pathology variety, fewer rows), and copies all five kinds raw into sample-0.parquet with user_text set to null.</statement>
      <evidence kind="code" ref="services/consumer/sample_partition.py:main"/>
      <evidence kind="code" ref="services/consumer/sample_partition.py:choose_sessions"/>
      <evidence kind="doc" ref="docs/02-data-model.md:user_text is excluded"/>
      <evidence kind="test" ref="transform/tests/assert_no_user_text_in_sample.sql"/>
    </requirement>
    <requirement id="FR-067" priority="unset" source="codebase" confidence="confirmed">
      <title>Landing verification</title>
      <statement>`make landing-check` reads landed Parquet and the topic without writing. It reports partitions, counts reconciled against attack_runs, delivery duplicates vs Two-Face duplicates (scoped to the villain), quarantine survival and topic-vs-disk agreement.</statement>
      <evidence kind="code" ref="services/consumer/landing_check.py:report"/>
      <evidence kind="doc" ref="docs/exercises.md:Consumer restart"/>
      <evidence kind="test" ref="tests/test_consumer_landing_check.py:test_replayed_duplicate_and_twoface_duplicate_are_counted_separately"/>
    </requirement>
    <requirement id="FR-068" priority="unset" source="codebase" confidence="code_only">
      <title>Verification harnesses</title>
      <statement>Three harnesses exist:
- `make pathology-check` runs a seeded corpus and counts each pathology on the topic.
- `make separability` reports villain effect sizes from features computed in SQL.
- `make feature-crosscheck` compares the harness's features with the dbt features in the warehouse.</statement>
      <evidence kind="code" ref="services/simulator/pathology_check.py:report"/>
      <evidence kind="code" ref="services/simulator/separability.py:report"/>
      <evidence kind="code" ref="services/simulator/feature_crosscheck.py:compare"/>
      <evidence kind="doc" ref="docs/06-implementation-plan.md:Phase 3 checkpoint"/>
    </requirement>
    <requirement id="FR-069" priority="unset" source="codebase" confidence="confirmed">
      <title>Local stack bring-up</title>
      <statement>`make dev-up` builds and starts Redpanda, Redpanda Console, the honeypot and the consumer, waits for health, creates attack.events with 3 partitions and replication factor 1, and sets 24 h retention. `make dev-reset` deletes generated raw files except sample-*, plus the quarantine and the warehouse.</statement>
      <evidence kind="code" ref="Makefile:9-23"/>
      <evidence kind="doc" ref="docs/05-local-environment.md:Redpanda configuration"/>
      <evidence kind="test" ref="tests/test_scaffolding.py:test_makefile_creates_topic_with_three_partitions"/>
    </requirement>
    <requirement id="FR-070" priority="unset" source="codebase" confidence="conflict">
      <title>Transform target</title>
      <statement>`make transform` creates raw_triage_predictions if missing, then runs `dbt deps` and `dbt build` (seeds, models and tests in dependency order).</statement>
      <evidence kind="code" ref="Makefile:114-117"/>
      <evidence kind="doc" ref="CLAUDE.md:Commands (dbt deps &amp;&amp; dbt run &amp;&amp; dbt test)"/>
    </requirement>
    <requirement id="FR-071" priority="unset" source="codebase" confidence="code_only">
      <title>CI pipeline</title>
      <statement>On push, pull request or dispatch, CI runs ruff check and format --check, pytest, dbt deps and compile, sqlfluff lint, the raw_triage_predictions setup, dbt build on the committed sample, and a step named assert_no_ground_truth_leakage.</statement>
      <evidence kind="code" ref=".github/workflows/batcave-ids.yml"/>
      <evidence kind="doc" ref="docs/05-local-environment.md:CI"/>
    </requirement>
    <requirement id="FR-072" priority="unset" source="codebase" confidence="doc_only">
      <title>Source freshness and future-timestamp test</title>
      <statement>The docs say landed sources have freshness warn_after 1 h / error_after 6 h, and that assert_no_future_timestamps.sql exists. Neither is implemented.</statement>
      <evidence kind="doc" ref="docs/02-data-model.md:Tests (Source freshness; assert_no_future_timestamps.sql)"/>
    </requirement>
    <requirement id="FR-073" priority="unset" source="codebase" confidence="doc_only">
      <title>Extra evaluation metrics</title>
      <statement>The docs call for confidence calibration (correct vs incorrect), tactic-level recall, stage reconstruction (exact and within one) and a hallucination rate of techniques named but never attempted. No code produces them.</statement>
      <evidence kind="doc" ref="docs/04-llm-triage.md:Task 1, Task 2 metrics"/>
    </requirement>
    <requirement id="FR-074" priority="unset" source="codebase" confidence="doc_only">
      <title>Vendored akabab dataset</title>
      <statement>The docs say the 563-character akabab dataset (or a subset) is vendored under data/villains/. That directory holds only .gitkeep; the 12-row seed is the only roster.</statement>
      <evidence kind="doc" ref="README.md:Attribution"/>
      <evidence kind="doc" ref="CLAUDE.md:Repository layout (data/villains)"/>
    </requirement>
    <requirement id="FR-075" priority="unset" source="codebase" confidence="doc_only">
      <title>Server-side consent gate</title>
      <statement>The docs say the chat endpoint does not allow entry without the consent notice. The backend has no consent field or record; any POST to /batbot/start while batbot_pending is set opens the chat.</statement>
      <evidence kind="doc" ref="docs/06-implementation-plan.md:Phase 9 checkpoint"/>
    </requirement>
  </requirements>
  <data_contracts>
    <contract id="DC-01" external="false">
      Kafka topic attack.events (3 partitions, replication 1, retention 86400000 ms). Value: UTF-8 JSON. Envelope fields: event_id uuid, event_kind ∈ {request, attempt, chat_turn, counterstrike, attack_run}, run_id?, session_id, received_at ISO-8601, client_ts?, schema_version "v1" (v2 under drift, plus tls_fingerprint). Key: session_id for request, attempt, chat_turn and counterstrike; run_id for attack_run; null under the unkeyed pathology. Kind fields: request (source_ip, user_agent, http_method, path, query_string, path_tier, request_body, body_bytes, status_returned, response_time_ms, headers JSON string, attempt_id). attempt (attempt_id, stage, technique_id, attack_id, attempt_seq, technique_attempt_seq, decision, parameters, computed_probability, roll, outcome, noise_generated, stage_entered_at, attempt_at). attack_run (villain_slug, started_at, ended_at, duration_s, requests_sent, attempts_made, max_stage_reached, run_outcome, pathologies_enabled[], timing_compression_factor, session_source). chat_turn (turn_number, speaker, objective, bot_text, user_text, extracted_intent_flags[], refused, latency_ms, input_tokens, output_tokens). counterstrike (sequence, readout_line, attributed_villain_slug, attributed_confidence, attack_id). Producers: acks=all, idempotence off.
      <evidence kind="code" ref="services/common/envelope.py:EventEnvelope"/>
      <evidence kind="code" ref="services/honeypot/models.py:RequestEvent"/>
      <evidence kind="code" ref="services/simulator/machine.py:AttemptEvent"/>
      <evidence kind="code" ref="services/simulator/machine.py:AttackRunEvent"/>
      <evidence kind="code" ref="services/console/batbot.py:ChatTurnEvent"/>
      <evidence kind="code" ref="services/console/counterstrike.py:CounterstrikeEvent"/>
    </contract>
    <contract id="DC-02" external="true">
      Honeypot HTTP interface on :8000 (published to the host). Routes per FR-002. GET /healthz returns {"status":"ok"}. JSON canned bodies. Cookie batcave_sid (UUID, httponly, samesite strict). Accepted request headers: X-Forwarded-For (trusted only with the flag), X-Client-Ts, X-Sim-Delay-Ms, X-Attempt-Id, X-Run-Id, X-Sim-Pathology (comma-separated tokens). OpenAPI and docs routes are disabled.
      <evidence kind="code" ref="services/honeypot/app.py:app"/>
      <evidence kind="code" ref="services/honeypot/routes.py:_ROUTES"/>
    </contract>
    <contract id="DC-03" external="false">
      Landing zone: data/raw/&lt;event_kind&gt;/dt=YYYY-MM-DD/hour=HH/part-&lt;uuid&gt;.parquet (snappy). Declared Arrow types per kind; timestamps are microsecond UTC; drift fields are strings. Consumer columns: kafka_partition int32, kafka_offset int64, landed_at. No retention: files accumulate until `make dev-reset`. Read by dbt with union_by_name and hive_types {dt: DATE, hour: VARCHAR}.
      <evidence kind="code" ref="services/consumer/schemas.py:KIND_FIELDS"/>
      <evidence kind="code" ref="services/consumer/writer.py:partition_dir"/>
      <evidence kind="code" ref="transform/macros/raw_events.sql:raw_events"/>
    </contract>
    <contract id="DC-04" external="false">
      Quarantine file: data/quarantine/undeserializable/partition=P-offset=O.json, a JSON object {kafka_partition, kafka_offset, landed_at, kafka_key, error, raw_b64}. Flat; overwritten on replay.
      <evidence kind="code" ref="services/consumer/writer.py:write_quarantine"/>
    </contract>
    <contract id="DC-05" external="true">
      Committed sample partition: data/raw/&lt;kind&gt;/dt=/hour=/sample-0.parquet for 5 kinds, holding whole sessions (one per villain). Copied raw with pathologies intact, except chat_turn.user_text, which is null. bot_text is not redacted. Tracked in git through a .gitignore negation; this is what CI's dbt build runs against.
      <evidence kind="code" ref="services/consumer/sample_partition.py:write_sample"/>
      <evidence kind="code" ref="services/consumer/sample_partition.py:_EXCLUDED_COLUMNS"/>
    </contract>
    <contract id="DC-06" external="false">
      Table raw_triage_predictions in data/warehouse.duckdb, a dbt source (triage). Columns: order_id PK "session_id:source", session_id, run_id, source llm|baseline, prompt_version, model_name, issued_at, threat_level, suspected_villain, alternate_suspects JSON, suspected_archetype, confidence, identified_techniques JSON [{attack_id, confidence, evidence}], identified_tactics JSON, reconstructed_stage_reached, reasoning, in_person_intervention_required, recommended_countermeasures JSON, attack_pattern_summary, parse_failed, hallucinated_villain, hallucinated_technique_count, latency_ms, input_tokens, output_tokens. Baseline rows use prompt_version 'rule-based-v1' and model_name 'nearest-centroid+keyword'.
      <evidence kind="code" ref="services/triage/store.py:_SCHEMA"/>
      <evidence kind="code" ref="transform/models/marts/sources.yml"/>
    </contract>
    <contract id="DC-07" external="true">
      Gemini response schema TriageOutput: threat_level enum low|moderate|high|critical; suspected_villain str; alternate_suspects [str]; suspected_archetype enum of 5; confidence float; identified_techniques [{attack_id str, confidence float, evidence str}]; identified_tactics [str]; reconstructed_stage_reached int; reasoning str; in_person_intervention_required bool; recommended_countermeasures [str]; attack_pattern_summary str. The request body is the JSON context from FR-051.
      <evidence kind="code" ref="services/triage/llm.py:TriageOutput"/>
      <evidence kind="code" ref="services/triage/context.py:build_session_context"/>
    </contract>
    <contract id="DC-08" external="true">
      Console backend HTTP on :8090 with CORS *: GET /api/villains; POST /api/session {villain_slug}; GET /api/session/{id}/state; POST /api/session/{id}/attempt {technique_id, parameters}; POST /api/session/{id}/batbot/start; POST /api/session/{id}/batbot/reply {user_text}; POST /api/session/{id}/finish; GET /api/session/{id}/finale/status → {state, reason, terminal, prediction, lines}; GET /healthz. Errors: 400, 404, 409.
      <evidence kind="code" ref="services/console/app.py"/>
    </contract>
    <contract id="DC-09" external="false">
      Seed CSVs: villains (slug, name, archetype, six stats; 12 rows); techniques (23 rows: ids, ATT&amp;CK id, name, tactic, stage, display_name, min_int/power/strength, base rate, six weights, noise_level, retry_penalty, observability, detection_signature, produces_traffic); stages (0-4); mitigations (attack_id, mitigation_id, mitigation_name; blank = none). The simulator reads them directly.
      <evidence kind="code" ref="services/simulator/catalog.py:load_techniques"/>
      <evidence kind="code" ref="transform/models/staging/stg_techniques.sql"/>
      <evidence kind="code" ref="transform/models/staging/stg_mitigations.sql"/>
    </contract>
    <contract id="DC-10" external="false">
      Warehouse relations read by Python: int_session_features_observed (FEATURE_COLUMNS), mart_threat_scores (components, threat_score, above_triage_threshold), fct_attack_events, fct_botchat_turns, fct_attack_runs, dim_villains, dim_techniques. The dashboard reads the marts listed in FR-064. Tables are fully rebuilt on each dbt run.
      <evidence kind="code" ref="services/triage/context.py:build_session_context"/>
      <evidence kind="code" ref="services/triage/baseline.py:build_reference_profiles"/>
      <evidence kind="code" ref="dashboard/app.py"/>
    </contract>
    <contract id="DC-11" external="false">
      pathologies.yml: map token → {enabled bool, rate float | per_run true}. Loaded tokens are recorded in attack_run.pathologies_enabled.
      <evidence kind="code" ref="services/simulator/pathologies.py:PathologyConfig.load"/>
    </contract>
    <contract id="DC-12" external="true">
      Environment configuration: GEMINI_API_KEY, TRIAGE_MODEL, TRIAGE_TIMEOUT_S, KAFKA_BOOTSTRAP_SERVERS, KAFKA_TOPIC, SESSION_GAP_SECONDS, HONEYPOT_TRUST_FORWARDED_FOR, HONEYPOT_DISABLE_KAFKA, HONEYPOT_BASE_URL, CONSUMER_GROUP, CONSUMER_FLUSH_MAX_MESSAGES, CONSUMER_FLUSH_INTERVAL_S, CONSUMER_DEBUG_PRE_COMMIT_DELAY_S, DATA_ROOT, LOG_LEVEL, DAGSTER_HOME.
      <evidence kind="code" ref=".env.example"/>
      <evidence kind="code" ref="services/consumer/__main__.py:22-30"/>
      <evidence kind="code" ref="services/triage/llm.py:61-62"/>
    </contract>
  </data_contracts>
  <components>
    <component class="required" requirement="FR-001" ref="services/honeypot/app.py:_handle_request">Request logging, event build and pathology application<evidence>Reached from catch_all and method_not_allowed; covered by test_honeypot_routing.py</evidence></component>
    <component class="required" requirement="FR-002" ref="services/honeypot/routes.py:match_route">Route table<evidence>Called by _handle_request; test_route_status_codes</evidence></component>
    <component class="required" requirement="FR-003" ref="services/honeypot/session.py:SessionTracker">Cookie sessions with gap and eviction<evidence>Instantiated in app.lifespan; test_honeypot_session.py</evidence></component>
    <component class="required" requirement="FR-001" ref="services/common/envelope.py:EventEnvelope">Shared event model<evidence>Subclassed by RequestEvent, AttemptEvent, AttackRunEvent, ChatTurnEvent and CounterstrikeEvent</evidence></component>
    <component class="incidental" requirement="FR-001" ref="services/honeypot/app.py:_NullProducer">Test seam enabled by HONEYPOT_DISABLE_KAFKA<evidence>Used only when the env var is set; test_honeypot_routing.py sets it</evidence></component>
    <component class="required" requirement="FR-013" ref="services/simulator/machine.py:StageMachine">Resumable stage machine shared by the autopilot and the console<evidence>Used by session.run_scripted_session and console/state.SessionRegistry.create; pinned digest test</evidence></component>
    <component class="required" requirement="FR-014" ref="services/simulator/session.py:run_scripted_session">Headless autopilot loop plus grind<evidence>Called by simulator/__main__, pathology_check and separability</evidence></component>
    <component class="incidental" requirement="FR-013" ref="services/simulator/session.py:re-exports">Re-exports of machine.py constants and events for older importers<evidence>noqa F401 lines 33-41; importers: landing_check, pathology_check, separability, test_consumer_schemas</evidence></component>
    <component class="required" requirement="FR-010" ref="services/simulator/catalog.py:gated_techniques">Seed loaders and gating<evidence>Used by machine.enter_stage and console state; test_simulator_catalog.py</evidence></component>
    <component class="required" requirement="FR-011" ref="services/simulator/probability.py:resolve_attempt">Probability, noise and detection<evidence>Called in StageMachine._emit; test_simulator_probability.py</evidence></component>
    <component class="required" requirement="FR-015" ref="services/simulator/behavior.py:BehaviorProfile">Stat-derived behavior<evidence>Built in StageMachine.__init__; test_simulator_behavior.py</evidence></component>
    <component class="required" requirement="FR-016" ref="services/simulator/signatures.py:signature_for">Per-villain request transforms<evidence>Built in StageMachine.__init__; test_simulator_signatures.py</evidence></component>
    <component class="required" requirement="FR-017" ref="services/simulator/identity.py:RunIdentity">Synthetic IP and UA identity<evidence>Built in StageMachine.__init__; test_simulator_identity.py</evidence></component>
    <component class="required" requirement="FR-018" ref="services/simulator/traffic.py:send_requests">Technique → HTTP specs and sender<evidence>Called in StageMachine._emit</evidence></component>
    <component class="incidental" requirement="FR-018" ref="services/simulator/traffic.py:drive_honeypot">Convenience wrapper over send_requests<evidence>grep: referenced only by tests/test_simulator_traffic.py</evidence></component>
    <component class="required" requirement="FR-020" ref="services/simulator/pathologies.py:PathologyInjector">Per-request and per-run pathology decisions<evidence>Used by simulator/__main__ and console state; test_simulator_pathologies.py</evidence></component>
    <component class="dead" requirement="none" ref="services/simulator/pathologies.py:SIMULATOR_TOKENS">Constant listing simulator-side tokens<evidence>grep: defined at line 42, never referenced</evidence></component>
    <component class="incidental" requirement="FR-020" ref="services/simulator/pathologies.py:PathologyInjector.schema_drift_active">Read-only property<evidence>grep: referenced only by tests/test_simulator_pathologies.py</evidence></component>
    <component class="required" requirement="FR-009" ref="services/simulator/__main__.py:main">Attack CLI<evidence>Makefile attack and attack-all</evidence></component>
    <component class="required" requirement="FR-068" ref="services/simulator/separability.py">Separability harness<evidence>Makefile separability; test_simulator_separability.py covers the scoping helpers</evidence></component>
    <component class="required" requirement="FR-068" ref="services/simulator/pathology_check.py">Pathology presence harness<evidence>Makefile pathology-check</evidence></component>
    <component class="required" requirement="FR-068" ref="services/simulator/feature_crosscheck.py">Harness-vs-dbt feature diff<evidence>Makefile feature-crosscheck</evidence></component>
    <component class="required" requirement="FR-022" ref="services/consumer/consumer.py:LandingConsumer">Poll, buffer, flush, commit<evidence>Built in consumer/__main__.main; test_consumer_loop.py</evidence></component>
    <component class="required" requirement="FR-023" ref="services/consumer/writer.py">Parquet and quarantine writers<evidence>Called from flush_and_commit; test_consumer_writer.py</evidence></component>
    <component class="required" requirement="FR-026" ref="services/consumer/schemas.py:landed_schema">Declared per-kind Arrow schema<evidence>Called by writer.build_table; parity test test_consumer_schemas.py</evidence></component>
    <component class="incidental" requirement="FR-022" ref="services/consumer/consumer.py:debug_pre_commit_delay_s">Debug delay for the restart exercise<evidence>Default 0; compose never sets it; test_debug_pre_commit_delay_defaults_to_off</evidence></component>
    <component class="required" requirement="FR-067" ref="services/consumer/landing_check.py:report">Landing verification<evidence>Makefile landing-check; test_consumer_landing_check.py</evidence></component>
    <component class="required" requirement="FR-066" ref="services/consumer/sample_partition.py">Sample regeneration with user_text redaction<evidence>Makefile sample-partition</evidence></component>
    <component class="required" requirement="FR-042" ref="transform/macros/raw_events.sql">Tolerant lakehouse reader<evidence>Called by 5 staging models and mart_reconciliation (definitions.py injects a raw_events dep for macro users)</evidence></component>
    <component class="required" requirement="FR-042" ref="transform/macros/empty_event_relation.sql">Typed empty relations for chat_turn and counterstrike<evidence>Called from raw_events; test_dbt_empty_relations.py</evidence></component>
    <component class="required" requirement="FR-030" ref="transform/macros/is_valid_json.sql">JSON-shaped validity check<evidence>Used in stg_attack_events_typed; test_dbt_macros.py</evidence></component>
    <component class="required" requirement="FR-035" ref="transform/macros/attack_patterns.sql:is_traversal_pattern">Traversal and injection matchers<evidence>Used in int_session_features_observed and mart_detection_correlation; test_dbt_attack_patterns.py</evidence></component>
    <component class="speculative" requirement="none" ref="transform/macros/attack_patterns.sql:66-79">SQL/script injection and encoded-traversal patterns<evidence>The macro comment says nothing in the catalog emits these; they are kept for future techniques</evidence></component>
    <component class="required" requirement="FR-028" ref="transform/models/staging/stg_attack_events_typed.sql">Ephemeral dedupe, typing and quarantine; the only holder of attempt_id<evidence>Children: stg_attack_events, int_request_attempt_link</evidence></component>
    <component class="required" requirement="FR-039" ref="transform/models/staging/stg_attack_events.sql">Observed request stream without attempt_id<evidence>Parent of int_session_events, fct_attack_events, fct_quarantined_events and mart_reconciliation</evidence></component>
    <component class="required" requirement="FR-028" ref="transform/models/staging/stg_attack_attempts.sql">Ground-truth attempts<evidence>Feeds int_*_truth, int_stage_progression, fct_attack_attempts and evaluation marts</evidence></component>
    <component class="required" requirement="FR-028" ref="transform/models/staging/stg_attack_runs.sql">Ground-truth runs with session_source coalesced to headless<evidence>Feeds fct_attack_runs, reconciliation and tests</evidence></component>
    <component class="required" requirement="FR-036" ref="transform/models/staging/stg_botchat_turns.sql">Chat turns (only model holding user_text)<evidence>Feeds int_session_features_observed and fct_botchat_turns</evidence></component>
    <component class="required" requirement="FR-061" ref="transform/models/staging/stg_counterstrike_events.sql">Counterstrike events (untagged)<evidence>Read by sample_partition.choose_sessions; no mart reads it</evidence></component>
    <component class="required" requirement="FR-044" ref="transform/models/staging/stg_mitigations.sql">Mitigation reference<evidence>Used by mart_remediation</evidence></component>
    <component class="required" requirement="FR-033" ref="transform/models/intermediate/int_session_events.sql">Per-request windows<evidence>Parent of int_session_features_observed; assert_session_ordering_preserved</evidence></component>
    <component class="required" requirement="FR-033" ref="transform/models/intermediate/int_session_features_observed.sql">Triage feature vector<evidence>Read by context.py, baseline.py, mart_threat_scores and tests</evidence></component>
    <component class="required" requirement="FR-037" ref="transform/models/intermediate/int_session_features_truth.sql">Truth features<evidence>Read by the dashboard retry/pivot panel; columns detected_attempts and mean_technique_min_intelligence have no downstream reader</evidence></component>
    <component class="required" requirement="FR-037" ref="transform/models/intermediate/int_stage_progression.sql">Stage progression<evidence>Feeds fct_stage_progression, mart_killchain_funnel and assert_stage_monotonic</evidence></component>
    <component class="required" requirement="FR-044" ref="transform/models/intermediate/int_request_attempt_link.sql">event_id → attempt_id link<evidence>Feeds mart_detection_correlation</evidence></component>
    <component class="required" requirement="FR-038" ref="transform/models/marts/mart_threat_scores.sql">Threat score<evidence>Read by triage selection, context, finale and fct_intervention_orders</evidence></component>
    <component class="required" requirement="FR-045" ref="transform/models/marts/fct_intervention_orders.sql">Orders joined to threat score<evidence>Parent of the evaluation marts</evidence></component>
    <component class="required" requirement="FR-045" ref="transform/models/marts/fct_triage_evaluations.sql">Attribution scoring<evidence>Read by run_eval and the dashboard</evidence></component>
    <component class="required" requirement="FR-045" ref="transform/models/marts/fct_technique_evaluations.sql">Technique scoring<evidence>Read by mart_detection_coverage, mart_remediation and run_eval</evidence></component>
    <component class="required" requirement="FR-045" ref="transform/models/marts/mart_detection_coverage.sql">Recall by tier<evidence>Read by run_eval, the dashboard and docs/images/generate_coverage_chart.py</evidence></component>
    <component class="required" requirement="FR-043" ref="transform/models/marts/mart_reconciliation.sql">Reconciliation counts<evidence>Read by make reconcile</evidence></component>
    <component class="required" requirement="FR-044" ref="transform/models/marts/mart_detection_correlation.sql">Evidence per technique<evidence>grep: no downstream reader; required by docs/02 marts list</evidence></component>
    <component class="required" requirement="FR-037" ref="transform/models/marts/fct_stage_progression.sql">Stage fact with stage dimension<evidence>grep: no Python, dashboard or mart reader; listed in docs/02</evidence></component>
    <component class="required" requirement="FR-044" ref="transform/models/marts/mart_killchain_funnel.sql">Funnel<evidence>Dashboard panel</evidence></component>
    <component class="required" requirement="FR-044" ref="transform/models/marts/mart_technique_efficacy.sql">Efficacy<evidence>Dashboard panel</evidence></component>
    <component class="required" requirement="FR-044" ref="transform/models/marts/mart_remediation.sql">Remediation<evidence>Dashboard panel</evidence></component>
    <component class="required" requirement="FR-029" ref="transform/models/marts/fct_quarantined_events.sql">Quarantine fact<evidence>Complement of fct_attack_events</evidence></component>
    <component class="required" requirement="FR-041" ref="transform/tests/*.sql">14 singular data tests<evidence>Run by dbt build in make transform and CI</evidence></component>
    <component class="required" requirement="FR-039" ref="tests/test_no_ground_truth_leakage.py:find_leaks">Manifest lineage checker<evidence>Named CI step; synthetic-manifest tests</evidence></component>
    <component class="required" requirement="FR-051" ref="services/triage/context.py:build_session_context">LLM context assembly<evidence>Called by run_triage and triage_console_session; test_triage_context.py</evidence></component>
    <component class="required" requirement="FR-049" ref="services/triage/baseline.py">Baseline classifier<evidence>Called by run_triage and triage_console_session; test_triage_baseline.py</evidence></component>
    <component class="required" requirement="FR-052" ref="services/triage/llm.py:triage_session">Gemini call, parse, repair, validate<evidence>Called when a key is present; test_triage_llm.py</evidence></component>
    <component class="required" requirement="FR-054" ref="services/triage/prompt.py:build_system_prompt">Prompt rendering<evidence>Called when a key is present; test_triage_prompt.py</evidence></component>
    <component class="required" requirement="FR-048" ref="services/triage/store.py">Prediction table writer<evidence>Called by triage, console triage, Makefile and CI ensure_table</evidence></component>
    <component class="required" requirement="FR-047" ref="services/triage/__main__.py:main">Triage, eval and coverage CLI<evidence>Makefile triage, triage-eval-sample, eval and coverage; Dagster imports run_triage</evidence></component>
    <component class="required" requirement="FR-059" ref="services/triage/console_triage.py:triage_console_session">Threshold bypass for one console session<evidence>Called by finale.run_finale_pipeline; test_triage_console_triage.py</evidence></component>
    <component class="required" requirement="FR-056" ref="services/console/app.py">Console HTTP API<evidence>services/console/__main__; test_console_api.py</evidence></component>
    <component class="required" requirement="FR-056" ref="services/console/state.py:SessionRegistry">In-process session registry and finale thread spawner<evidence>Built in app.lifespan</evidence></component>
    <component class="required" requirement="FR-058" ref="services/console/batbot.py:BatBotConversation">Bat bot engine and keyword extractor<evidence>Created by SessionRegistry.create_batbot; test_console_batbot.py</evidence></component>
    <component class="required" requirement="FR-059" ref="services/console/finale.py:run_finale_pipeline">Background finale<evidence>Default finale_runner; test_console_finale.py</evidence></component>
    <component class="required" requirement="FR-061" ref="services/console/counterstrike.py:build_script">Readout and emitter<evidence>Called by the finale; test_console_counterstrike.py</evidence></component>
    <component class="required" requirement="FR-062" ref="console/app.js">Static SPA<evidence>Served by make console-web; no automated test</evidence></component>
    <component class="required" requirement="FR-064" ref="dashboard/app.py">Streamlit dashboard<evidence>make dashboard; test_dashboard.py (AppTest against the real warehouse, skipped if absent)</evidence></component>
    <component class="required" requirement="FR-065" ref="orchestration/definitions.py:defs">Dagster assets, job, schedule and sensor<evidence>make dagster; no test</evidence></component>
    <component class="required" requirement="FR-065" ref="orchestration/dagster_home/dagster.yaml">Queued coordinator with a concurrency of 1<evidence>Applied only when DAGSTER_HOME is set (Makefile:160)</evidence></component>
    <component class="speculative" requirement="none" ref="pyproject.toml:14 (dagster-duckdb)">Declared dependency<evidence>grep: no import of dagster_duckdb or DuckDBResource outside .venv</evidence></component>
    <component class="speculative" requirement="none" ref="docker-compose.yml:16-17,24 (schema registry :18081)">Redpanda Schema Registry listener<evidence>grep: no code references a schema registry or 18081</evidence></component>
    <component class="incidental" requirement="FR-045" ref="docs/images/generate_coverage_chart.py">SVG chart generator for the README<evidence>Not invoked by any make target</evidence></component>
    <component class="required" requirement="FR-069" ref="docker-compose.yml">Pinned local stack<evidence>test_compose_pins_image_tags</evidence></component>
    <component class="required" requirement="FR-071" ref=".github/workflows/batcave-ids.yml">CI workflow<evidence>Header: runs in the mirror repository</evidence></component>
    <component class="dead" requirement="none" ref="orchestration/.gitkeep; transform/macros/.gitkeep; transform/models/*/.gitkeep; transform/tests/.gitkeep">Placeholders in directories that now hold files<evidence>Each directory contains real files</evidence></component>
  </components>
  <constraints>
    <constraint basis="observed" area="environment">Python ≥ 3.11 managed with uv; services run in python:3.11-slim containers with uv 0.12.13.<evidence kind="code" ref="pyproject.toml:5"/></constraint>
    <constraint basis="observed" area="environment">Pinned images: redpandadata/redpanda:v26.2.2 (dev-container mode, smp 1) and redpandadata/console:v3.11.0.<evidence kind="code" ref="docker-compose.yml:3,36"/></constraint>
    <constraint basis="observed" area="environment">Host ports: 9092, 9644, 18081, 8080, 8000 (compose); 8090, 8091, 8501, 3000 (host processes).<evidence kind="code" ref="docker-compose.yml:22-25,44,78"/></constraint>
    <constraint basis="observed" area="technical">Single-file DuckDB warehouse. Concurrency control: Dagster runs and pool limited to 1; the console finale uses a process-local lock; the dashboard retries.<evidence kind="code" ref="orchestration/dagster_home/dagster.yaml:7-12"/></constraint>
    <constraint basis="observed" area="technical">Topic attack.events has 3 partitions, replication factor 1 and 86400000 ms retention.<evidence kind="code" ref="Makefile:11-12"/></constraint>
    <constraint basis="observed" area="technical">Timeouts: honeypot client 10 s; Gemini 30 s with 1 retry; finale ingest 45 s, dbt 60 s, lock 120 s; dashboard 5 × 0.5 s.<evidence kind="code" ref="services/simulator/machine.py:228"/></constraint>
    <constraint basis="observed" area="technical">Volume bounds: 400 attempts per run; flush at 5000 messages or 30 s; at most 60 sessions per triage call; 40 paths and 5 bodies × 200 chars in the LLM context.<evidence kind="code" ref="services/simulator/machine.py:71"/></constraint>
    <constraint basis="observed" area="technical">dbt and sqlfluff must run from transform/ because profile and data_root paths are relative (../data).<evidence kind="code" ref="transform/profiles.yml:9"/></constraint>
    <constraint basis="observed" area="technical">The dbt session timezone is UTC; partitions are UTC.<evidence kind="code" ref="transform/profiles.yml:18"/></constraint>
    <constraint basis="observed" area="environment">CI runs on ubuntu-latest in the mirror repository; local development targets Windows (finale code notes dbt.log contention on Windows).<evidence kind="code" ref=".github/workflows/batcave-ids.yml:2,14"/></constraint>
    <constraint basis="observed" area="technical">Synthetic attacker IPs are restricted to 192.0.2.0/24.<evidence kind="code" ref="services/simulator/identity.py:45"/></constraint>
    <constraint basis="observed" area="working">Secrets come only from the environment; .env and secret file shapes are gitignored; .env.example has an empty key.<evidence kind="code" ref=".gitignore:65"/></constraint>
    <constraint basis="observed" area="technical">Lint: ruff with line length 100 and rules E, F, I, UP; sqlfluff duckdb dialect with the dbt templater, RF04 excluded.<evidence kind="code" ref="pyproject.toml:49-54"/></constraint>
  </constraints>
  <assumptions_and_debt>
    <debt severity="high" area="schema">invalid_body_ratio treats NULL body_is_valid_json as invalid, so every session reads 1.0 (live warehouse). The constant feature is sent to the LLM as signal.<evidence kind="code" ref="transform/models/intermediate/int_session_features_observed.sql:259"/></debt>
    <debt severity="medium" area="state">Baseline centroids are built from all labeled sessions, including the one being scored, and console (human-paced) sessions. Re-scored read-only on the 31 surviving evaluated baseline sessions: exact match stays at 25.8% under every alternative; top-3 falls from 83.9% to 80.6% (reference excludes all evaluated and console sessions) or 67.7% (leave-one-out, no console). Hard rules decide 71% of those sessions.<evidence kind="code" ref="services/triage/baseline.py:152-157"/></debt>
    <debt severity="medium" area="schema">The triage_input model stg_attack_events stores the raw headers JSON with x-attempt-id, x-run-id and x-sim-pathology values. It also holds x-sim-delay-ms, which appears only on Mister Freeze's requests (377 live rows) and so identifies the villain. No model, service or dashboard reads the column from staging. assert_no_attempt_id_in_triage_input checks only a column named attempt_id in 5 hardcoded tables (mart_threat_scores is not among them).<evidence kind="code" ref="transform/tests/assert_no_attempt_id_in_triage_input.sql:15-22"/></debt>
    <debt severity="medium" area="io">The consumer uses event_kind from the message body, unvalidated, as a directory name. A crafted value such as "../.." writes outside data/raw.<evidence kind="code" ref="services/consumer/writer.py:43"/></debt>
    <debt severity="medium" area="io">Poison message: a type-coercion failure in build_table (for example a non-integer path_tier) raises out of run(), so the consumer exits without committing. Compose has no restart policy, and on restart the same batch replays and fails again.<evidence kind="code" ref="services/consumer/consumer.py:177-178"/></debt>
    <debt severity="low" area="io">A null message value (tombstone) makes json.loads(None) raise TypeError, which the consumer does not catch.<evidence kind="code" ref="services/consumer/consumer.py:122-125"/></debt>
    <debt severity="medium" area="auth">The honeypot trusts X-Forwarded-For (flag on in compose) while port 8000 is published to the host, so any host process can set source_ip.<evidence kind="code" ref="docker-compose.yml:60,78"/></debt>
    <debt severity="medium" area="io">X-Sim-Delay-Ms has no upper bound: any client can hold a honeypot request open for any duration.<evidence kind="code" ref="services/honeypot/app.py:115-123,170-171"/></debt>
    <debt severity="low" area="io">Request bodies are read fully with no size limit and stored on the event.<evidence kind="code" ref="services/honeypot/app.py:166"/></debt>
    <debt severity="medium" area="schema">Negative response_time_ms is not clamped and skews mean_response_time_ms, which reaches the LLM and the baseline centroids.<evidence kind="code" ref="transform/models/intermediate/int_session_features_observed.sql:253"/></debt>
    <debt severity="medium" area="state">raw_triage_predictions has no snapshot or run identity. Live: 16 of 83 orders have no fct_attack_runs row and are silently dropped by the evaluation inner joins.<evidence kind="code" ref="services/triage/store.py:257-261"/></debt>
    <debt severity="medium" area="io">A bat bot Gemini failure raises RuntimeError with no scripted fallback, and /batbot/reply turns it into an unhandled 500.<evidence kind="code" ref="services/console/batbot.py:generate_bot_turn"/></debt>
    <debt severity="low" area="io">BatBotReplyRequest.user_text has no length limit, and the text is published to Kafka and stored in stg_botchat_turns.<evidence kind="code" ref="services/console/app.py:373-374"/></debt>
    <debt severity="low" area="auth">The console API has no authentication and CORS allows any origin, so any web page in the local browser can drive sessions and publish events.<evidence kind="code" ref="services/console/app.py:103"/></debt>
    <debt severity="low" area="concurrency">SessionRegistry never removes sessions; each one keeps an httpx.Client and a StageMachine for the life of the process.<evidence kind="code" ref="services/console/state.py:SessionRegistry.create"/></debt>
    <debt severity="low" area="concurrency">The finale lock is per process; a dashboard query or a manual `make transform` can still collide with a finale's dbt run.<evidence kind="code" ref="services/console/finale.py:70-71"/></debt>
    <debt severity="low" area="state">The Dagster sensor digest uses Python hash(), which is randomized per process, so a restart changes the digest and triggers a run on unchanged data.<evidence kind="code" ref="orchestration/definitions.py:_raw_dir_fingerprint"/></debt>
    <debt severity="low" area="io">Producer shutdown ignores the undelivered count from flush(10), and delivery failures are only printed.<evidence kind="code" ref="services/simulator/machine.py:571"/></debt>
    <debt severity="low" area="io">The finale catches every exception broadly; the failure surfaces only as a reason string with no log or stack trace.<evidence kind="code" ref="services/console/finale.py:262"/></debt>
    <debt severity="low" area="schema">alternate_suspects is never validated against dim_villains, yet it counts toward top-3 scoring.<evidence kind="code" ref="services/triage/llm.py:validate"/></debt>
    <debt severity="low" area="io">SQL is built with f-strings from internal values (session ids, table names).<evidence kind="code" ref="services/consumer/sample_partition.py:191"/></debt>
  </assumptions_and_debt>
  <discrepancies>
    <discrepancy id="X-01">
      <doc ref="docs/01-architecture.md:control channel table">X-Forwarded-For is trusted only inside compose, where the honeypot is "reachable only from the compose-internal network".</doc>
      <code ref="docker-compose.yml:78; services/simulator/machine.py:HONEYPOT_BASE_URL">Port 8000 is published to the host, and the simulator runs on the host against localhost:8000 with trust on.</code>
    </discrepancy>
    <discrepancy id="X-02">
      <doc ref="docs/07-attack-chain.md:What makes an attempt detected">detection_probability = clamp(noise_generated/10, 0, 0.9).</doc>
      <code ref="services/simulator/probability.py:compute_detection_probability">min(0.85, 0.05·noise·(1 − 0.7·evasion)).</code>
    </discrepancy>
    <discrepancy id="X-03">
      <doc ref="docs/07-attack-chain.md:Wire formats; CLAUDE.md:Phase 2 checkpoint">The honeypot echoes an X-Session-Id response header, derived from source_ip/user_agent.</doc>
      <code ref="services/honeypot/app.py:module docstring, 244-245">Session identity travels only in the batcave_sid cookie; the header was removed.</code>
    </discrepancy>
    <discrepancy id="X-04">
      <doc ref="docs/07-attack-chain.md:deploy_batbot is never attempted; docs/02-data-model.md:mart_detection_coverage (19 of 23)">Selection is in strict catalog row order; 4 techniques, including deploy_batbot, are unreachable.</doc>
      <code ref="services/simulator/machine.py:StageMachine.enter_stage">Candidates are shuffled per stage; docs/04 and README report 23/23 reachable.</code>
    </discrepancy>
    <discrepancy id="X-05">
      <doc ref="docs/07-attack-chain.md:Detection signatures">The deploy_batbot exclusion "lifts in Track B".</doc>
      <code ref="transform/tests/assert_high_observability_techniques_leave_evidence.sql:evidence_mapping">deploy_batbot is still excluded. The headless path still POSTs /api/v1/assistant, which returns 404, and chat_turns come only from console stage-4 clears by any technique.</code>
    </discrepancy>
    <discrepancy id="X-06">
      <doc ref="docs/03-attack-simulation.md:Layer 2; services/triage/prompt.py:SIGNATURE_NOTES">Joker abandons paths just before success and sends a nonsense payload about every 8th request. Two-Face picks between two paths 50/50 by coin flip. Catwoman stays under 20 requests with exactly one tier-4 touch and zero errors. The prompt gives the LLM these notes, and docs/04 says the notes must describe the observed data.</doc>
      <code ref="services/simulator/signatures.py:_Joker, _TwoFace, signature_for">Joker: only absurd methods at 25%. Two-Face: only doubles each spec. Catwoman: only the clean_operator flag.</code>
    </discrepancy>
    <discrepancy id="X-07">
      <doc ref="docs/03-attack-simulation.md:pathology 9; transform/models/marts/mart_reconciliation.sql:ord 11 note">"Negative duration → clamp to null and count" / "clamped and counted".</doc>
      <code ref="transform/models/staging/stg_attack_events_typed.sql:63">No clamp; negative values reach fct_attack_events and mean_response_time_ms.</code>
    </discrepancy>
    <discrepancy id="X-08">
      <doc ref="transform/macros/is_valid_json.sql:header; docs/02-data-model.md">NULL means invalid_body_ratio "averages only over bodies where the question is meaningful".</doc>
      <code ref="transform/models/intermediate/int_session_features_observed.sql:259">The CASE maps NULL to 1.0; live value is 1.0 for every session.</code>
    </discrepancy>
    <discrepancy id="X-09">
      <doc ref="docs/04-llm-triage.md:Excluded; docs/02-data-model.md:attempt_id is stripped">run_id and attempt_id are excluded from triage input.</doc>
      <code ref="transform/models/staging/stg_attack_events.sql:19,34; transform/models/marts/mart_threat_scores.sql:46">The triage_input models carry run_id, and the headers JSON carries the attempt and run ids.</code>
    </discrepancy>
    <discrepancy id="X-10">
      <doc ref="docs/04-llm-triage.md:Trigger">The Dagster asset `intervention_orders` selects score ≥ 60 sessions not already in fct_intervention_orders, capped by a config default of 10.</doc>
      <code ref="services/triage/__main__.py:_select_sessions; orchestration/definitions.py:TriageConfig">The asset is triage/raw_triage_predictions, the default limit is 60, and there is no already-triaged filter (re-running overwrites).</code>
    </discrepancy>
    <discrepancy id="X-11">
      <doc ref="docs/04-llm-triage.md:Task 1, Task 2">The docs call for confidence calibration, tactic-level recall, stage reconstruction, and a hallucination rate of techniques named but never attempted.</doc>
      <code ref="services/triage/__main__.py:run_eval">None of these are computed; "hallucination_rate" prints the mean count of attack_ids missing from the catalog.</code>
    </discrepancy>
    <discrepancy id="X-12">
      <doc ref="docs/04-llm-triage.md:Output contract">"Validate every slug against dim_villains."</doc>
      <code ref="services/triage/llm.py:validate">Only suspected_villain is validated.</code>
    </discrepancy>
    <discrepancy id="X-13">
      <doc ref="services/triage/baseline.py:module docstring">Building profiles "never touches the features of the session actually being scored".</doc>
      <code ref="services/triage/baseline.py:build_reference_profiles">The centroids include every labeled session, the scored one included; console sessions are not filtered out.</code>
    </discrepancy>
    <discrepancy id="X-14">
      <doc ref="docs/02-data-model.md:Tests">Source freshness warn 1 h / error 6 h, and assert_no_future_timestamps.sql.</doc>
      <code ref="transform/models/marts/sources.yml; transform/tests/">No freshness config and no such test.</code>
    </discrepancy>
    <discrepancy id="X-15">
      <doc ref="docs/02-data-model.md:Portability note; docs/03-attack-simulation.md:pathology 5">Macros parse_json_safe(), entropy() and a source location macro.</doc>
      <code ref="transform/macros/">The macros are is_valid_json, raw_events, attack_patterns and empty_event_relation; entropy is computed inline with log2.</code>
    </discrepancy>
    <discrepancy id="X-16">
      <doc ref="docs/05-local-environment.md:Dagster">"DuckDB resource configured to data/warehouse.duckdb"; dagster-duckdb is listed as a dependency.</doc>
      <code ref="orchestration/definitions.py:defs">The only resource is dbt; the triage asset calls duckdb.connect directly.</code>
    </discrepancy>
    <discrepancy id="X-17">
      <doc ref="CLAUDE.md:Commands; docs/05-local-environment.md:Makefile targets; README.md:Quickstart">transform = dbt deps &amp;&amp; dbt run &amp;&amp; dbt test.</doc>
      <code ref="Makefile:114-117">ensure_table, then dbt deps and dbt build.</code>
    </discrepancy>
    <discrepancy id="X-18">
      <doc ref="CLAUDE.md:CURRENT POSITION; docs/Master_Engineering_Log.md:Open items">The 2026-10-08 bat-bot-payload and finale-lock changes are "NOT YET COMMITTED".</doc>
      <code ref="git:d719616">Committed 2026-10-08 (services/console/{app,state,batbot,finale}.py, tests, docs).</code>
    </discrepancy>
    <discrepancy id="X-19">
      <doc ref="README.md:Attribution; CLAUDE.md:Repository layout">The akabab dataset is vendored in data/villains/.</doc>
      <code ref="data/villains/.gitkeep">The directory is empty; the roster exists only as transform/seeds/villains.csv (12 rows).</code>
    </discrepancy>
    <discrepancy id="X-20">
      <doc ref="README.md:Architecture">Embeds docs/images/dagster-lineage.png and docs/images/redpanda-lag.png.</doc>
      <code ref="docs/images/">Only detection-coverage.svg and generate_coverage_chart.py exist.</code>
    </discrepancy>
    <discrepancy id="X-21">
      <doc ref="docs/08-interactive-experience.md:Counterstrike">attack_id goes only on the wiper and shutdown lines; the finale wiper maps to T1561.001/.002 and T1529 (docs/07).</doc>
      <code ref="services/console/counterstrike.py:build_script">T1529 is on the "CAPTURE: MIC / CAM / DISPLAY" line; there is no shutdown line and no T1561.001.</code>
    </discrepancy>
    <discrepancy id="X-22">
      <doc ref="docs/06-implementation-plan.md:Phase 9 checkpoint">"the chat endpoint doesn't silently allow entry without [consent] — checked directly".</doc>
      <code ref="services/console/app.py:batbot_start">No server-side consent state; reaching the endpoint is treated as acknowledgment.</code>
    </discrepancy>
    <discrepancy id="X-23">
      <doc ref="transform/tests/assert_no_attempt_id_in_triage_input.sql:header">"Reads information_schema rather than a fixed model list, so a triage_input model added in Phase 6 is covered."</doc>
      <code ref="transform/tests/assert_no_attempt_id_in_triage_input.sql:15-22">Hardcoded list of 5 tables; mart_threat_scores (Phase 6, triage_input) is not in it.</code>
    </discrepancy>
    <discrepancy id="X-24">
      <doc ref="CLAUDE.md:Repository layout; CLAUDE.md:k8s-data-platform note">A services/batbot/ directory, and k8s-data-platform/ "deployment code ... is tracked".</doc>
      <code ref="services/console/batbot.py; k8s-data-platform/HANDOFF.md">The bat bot lives in services/console/; k8s-data-platform/ holds only the gitignored HANDOFF.md.</code>
    </discrepancy>
    <discrepancy id="X-25">
      <doc ref="docs/03-attack-simulation.md:pivot_ratio leader is Joker">Ra's al Ghul does not lead pivot_ratio.</doc>
      <code ref="services/simulator/machine.py:_decide_next_action docstring">The docstring says the policy produces "the high pivot_ratio Ra's al Ghul is meant to show".</code>
    </discrepancy>
    <discrepancy id="X-26">
      <doc ref="Makefile:71 header; .pre-commit-config.yaml:7-10; transform/models/marts/sources.yml:7">"Stubs — not yet implemented"; "Add [sqlfluff hook] in Phase 5"; "can't call the Groq API".</doc>
      <code ref="Makefile:77-101; .pre-commit-config.yaml; services/triage/llm.py">The targets are implemented, there is no sqlfluff hook, and the provider is Gemini.</code>
    </discrepancy>
    <discrepancy id="X-27">
      <doc ref="docs/02-data-model.md:Tests (Generic)">relationships tests from fct_attack_attempts.technique_id and fct_attack_runs.villain_slug.</doc>
      <code ref="transform/models/staging/schema.yml:47-53,84-90">They are declared on stg_attack_attempts and stg_attack_runs.</code>
    </discrepancy>
  </discrepancies>
  <open_questions>
    <question blocks="FR-031">Should invalid_body_ratio leave out requests whose body_is_valid_json is NULL, as its macro documents, or is the current all-1.0 value accepted?<option>Fix the CASE so NULL is excluded from the average</option><option>Drop the feature from the context and the prompt</option><option>Keep it as is and update the docs</option></question>
    <question blocks="FR-049">Should the baseline's reference centroids leave out the session being scored and console sessions?<option>Leave-one-out centroids</option><option>Build centroids from a fixed reference corpus that is separate from the evaluated sessions</option><option>Exclude session_source='console'</option><option>Keep the current behavior and disclose it</option></question>
    <question blocks="FR-040">Should run_id and the raw headers JSON be removed from triage_input models, or only kept out of the LLM context as they are now?<option>Strip both at staging</option><option>Strip headers only (it holds attempt ids)</option><option>Keep both and document the context.py allow-list as the boundary</option></question>
    <question blocks="FR-032">Should negative response_time_ms be clamped to NULL in staging, as docs/03 states?<option>Clamp in stg_attack_events_typed</option><option>Keep raw values and correct docs/03 and the reconciliation note</option></question>
    <question blocks="FR-005">Is it acceptable that the honeypot trusts X-Forwarded-For while being reachable from the host?<option>Bind port 8000 to 127.0.0.1</option><option>Run the simulator inside the compose network</option><option>Accept it and correct docs/01</option></question>
    <question blocks="FR-016">Should the documented signatures (Joker's abandon behavior and nonsense payloads, Two-Face's coin flip, Catwoman's single tier-4 touch) be implemented, or should docs/03 and the prompt's SIGNATURE_NOTES be rewritten to match the code?<option>Implement them; this changes the corpus and the published numbers</option><option>Rewrite the docs and the prompt notes (new prompt version)</option></question>
    <question blocks="FR-012">Which detection formula is authoritative?<option>Code (intelligence-aware); update docs/07</option><option>docs/07 (noise/10)</option></question>
    <question blocks="FR-047">What should the triage trigger be?<option>Limit 60 with re-triage, as now</option><option>Limit 10 and skip already-triaged sessions, per docs/04</option></question>
    <question blocks="FR-055">Should the missing docs/04 metrics (calibration, tactic recall, stage reconstruction, never-attempted hallucination) be built or removed from docs/04?<option>Build them</option><option>Remove them from docs/04</option></question>
    <question blocks="FR-048">What shape should the Phase 12 snapshot identity for raw_triage_predictions take?<option>A run_id or snapshot column on each row</option><option>A separate snapshot table</option><option>Pin the evaluation session list in a seed</option></question>
    <question blocks="FR-075">Must consent be enforced in the backend?<option>Require an acknowledgment field on /batbot/start</option><option>Keep the gate in the frontend only and correct the docs/06 checkpoint</option></question>
    <question blocks="FR-056">Should console sessions get the pathology injector? SessionRegistry.create enables it, and docs/08 does not say.<option>Keep it enabled</option><option>Disable it for console sessions</option></question>
    <question blocks="FR-065">Should the Dagster schedule and sensor run by default? Both are defined with no default status, so Dagster treats them as stopped.<option>Set DefaultScheduleStatus/DefaultSensorStatus to RUNNING</option><option>Leave them manual</option></question>
    <question blocks="FR-022">How should the consumer handle messages with invalid fields, such as an unsafe event_kind, a type mismatch or a null value?<option>Quarantine them like undeserializable messages</option><option>Validate event_kind against the five known kinds</option><option>Leave as is</option></question>
    <question blocks="FR-053">Should slug format and alternate_suspects be validated (docs/04 reports a rising number of missing-prefix slugs)?<option>Add a regex or enum check and normalization</option><option>Flag only, as now</option></question>
    <question blocks="">Is Track C (k8s-data-platform, GKE, Airflow) in scope for this spec? Only a design handoff exists.<option>In scope as planned work</option><option>Out of scope</option></question>
    <question blocks="">Should the unused dagster-duckdb dependency and the schema-registry listener on :18081 be kept?<option>Remove both</option><option>Keep both for future use</option></question>
    <question blocks="FR-074">Should the akabab dataset be vendored as documented, or should the docs say the 12-row seed is the vendored subset?<option>Vendor the file under data/villains/</option><option>Correct README and CLAUDE.md</option></question>
  </open_questions>
  <decisions date="2026-12-12">
    <decision question="FR-031" implemented_in="467312f">Drop the feature from the context and the prompt.</decision>
    <decision question="FR-049" implemented_in="07fbc38, 467312f">Build centroids from a fixed reference corpus that is separate from the evaluated sessions. It also leaves out console sessions.</decision>
    <decision question="FR-040" implemented_in="467312f">Strip headers only. run_id stays, and docs/04 was corrected.</decision>
    <decision question="FR-032" implemented_in="467312f">Clamp in stg_attack_events_typed.</decision>
    <decision question="FR-005" implemented_in="467312f">Bind port 8000 to 127.0.0.1.</decision>
    <decision question="FR-016" implemented_in="plan step 4">Rewrite the docs and the prompt notes (new prompt version).</decision>
    <decision question="FR-012" implemented_in="plan step 5">The code (intelligence-aware) is authoritative; update docs/07.</decision>
    <decision question="FR-047" implemented_in="plan step 2">Limit 60 with re-triage, as now.</decision>
    <decision question="FR-055" implemented_in="plan step 3">Build them.</decision>
    <decision question="FR-048" implemented_in="plan step 1">A snapshot column on each row.</decision>
    <decision question="FR-075" implemented_in="plan step 6">Require an acknowledgment field on /batbot/start.</decision>
    <decision question="FR-056" implemented_in="plan step 6">Keep the pathology injector enabled for console sessions.</decision>
    <decision question="FR-065" implemented_in="plan step 8">Leave the schedule and sensor manual.</decision>
    <decision question="FR-022" implemented_in="467312f (unknown event kinds), plan step 9 (type mismatch, null value)">Quarantine them like undeserializable messages, and validate event_kind against the five known kinds.</decision>
    <decision question="FR-053" implemented_in="467312f">Normalize: restore a missing numeric prefix on the suspect and alternates. The output schema stays open, so invented villains are still measured.</decision>
    <decision question="" about="Track C" implemented_in="no change">Out of scope for this spec. Its spec is k8s-data-platform/HANDOFF.md.</decision>
    <decision question="" about="dagster-duckdb and the schema-registry listener" implemented_in="plan step 7">Remove both.</decision>
    <decision question="FR-074" implemented_in="plan step 8">Correct README and CLAUDE.md: the 12-row seed is the vendored subset.</decision>
    <accepted area="io" implemented_in="no change">SQL built with f-strings stays, because it uses only internal values.</accepted>
  </decisions>
  <gate_report stage="requirements_code" date="2026-12-08">
    <check n="1" result="pass">Each of the 75 FRs has evidence. Every confirmed FR cites doc, code and test; every tested FR cites code and test; the doc_only FRs cite docs only.</check>
    <check n="2" result="pass">All 81 components have a class and evidence (grep, call site or test).</check>
    <check n="3" result="pass">Each conflict (FR-012, 016, 031, 032, 040, 047, 049, 053, 055, 070) and each doc_only FR (072-075) maps to an X-entry or an open question.</check>
    <check n="4" result="pass">No secret values appear. .env was not read; .env.example has an empty key; a grep for hardcoded secrets found none.</check>
    <check n="5" result="pass">git status for Batcave_IDS shows only docs/KICKOFF/SPEC.audit.md as new. pytest ran with the cache provider off and no bytecode written; warehouse checks ran read_only; dbt was not run.</check>
    <summary>I read the README, CLAUDE.md, HANDOFF-PROMPT.md, docs/01-09, the Master Engineering Log, exercises.md, k8s HANDOFF.md, all source, config, CI and tests, and the last 50 commits. pytest: 284 passed. The audit lists 75 requirements: 44 confirmed, 2 tested, 15 code_only, 10 conflict and 4 doc_only. The most significant findings: invalid_body_ratio is a constant 1.0 because of NULL handling; baseline centroids include the scored session and console sessions; triage_input models carry run_id and the raw headers, which hold attempt ids (they do not reach the LLM); negative response times are not clamped; the honeypot trusts X-Forwarded-For while published to the host; and documented signatures, metrics, freshness and a test are missing. Left unknown: whether those departures are intended; the dbt test and build state (dbt was not run, to avoid mutating the warehouse); and live Kafka, Gemini and Docker behavior, which were not exercised.</summary>
  </gate_report>
</requirements_spec>

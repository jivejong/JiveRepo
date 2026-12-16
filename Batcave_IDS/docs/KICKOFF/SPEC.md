<requirements_spec source="reconciled_truth" version="1.11" project="Batcave_IDS">
  <goal>
    <idea>A local streaming pipeline that simulates villain-themed intrusions against an HTTP honeypot, lands the telemetry as Parquet, transforms it with dbt in DuckDB, and scores an LLM and a rule-based baseline at reconstructing attacker identity and MITRE ATT&amp;CK techniques against hidden ground truth. Track B adds a browser console in which a human plays the villain.</idea>
    <problem>A portfolio pipeline for data engineering leads and recruiters who read the repository. It demonstrates streaming ingestion, at-least-once landing, handling of malformed, duplicate and late data, a train/test boundary that keeps ground truth out of the triage input, and LLM triage that is measured rather than asserted.</problem>
    <success>A fresh clone runs end to end with only Docker and Python: `make dev-up &amp;&amp; make attack`, then transform, triage and eval, and the web console plays a full run through to its finale. A stranger can summarize the README in 30 seconds. No quantitative accuracy target is set.</success>
    <visibility>public (mirrored to jivejong/Batcave_IDS)</visibility>
    <actors>
      <actor>Simulator CLI driving the honeypot headlessly</actor>
      <actor>Honeypot HTTP clients on the local host (127.0.0.1:8000)</actor>
      <actor>Human player via the static console SPA (127.0.0.1:8091) and the console backend (127.0.0.1:8090)</actor>
      <actor>Operator running make targets, dbt, Dagster (:3000) and the Streamlit dashboard (127.0.0.1:8501)</actor>
      <actor>Google Gemini API (optional, GEMINI_API_KEY)</actor>
      <actor>Redpanda broker and the consumer service (docker compose)</actor>
      <actor>GitHub Actions CI in the jivejong/Batcave_IDS mirror</actor>
      <actor>Repository readers inspecting the committed sample partition</actor>
    </actors>
  </goal>

  <tier>T2</tier>

  <requirements>

    <!-- Honeypot -->
    <requirement id="R-001" priority="MUST" origin="code" source="FR-001">
      <title>Honeypot logs every request</title>
      <statement>For any HTTP request with any method token on any path except GET /healthz, the honeypot MUST return the route's canned response and publish exactly one `request` event to attack.events, keyed by session_id. It MUST run uvicorn with the h11 parser so that methods unknown to httptools reach the app and are logged.</statement>
      <verification>Given an absurd method such as PROPFIND or BREW on /admin, the system answers with the route's status (not 405 or a parser 400) and publishes one request event.</verification>
      <evidence kind="code" ref="services/honeypot/app.py:_handle_request"/>
      <evidence kind="code" ref="services/honeypot/Dockerfile (--http h11)"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py:test_absurd_http_methods_are_answered_not_405"/>
      <evidence kind="test" ref="tests/test_honeypot_wire.py"/>
    </requirement>

    <requirement id="R-002" priority="MUST" origin="code" source="FR-002">
      <title>Route table tiers and statuses</title>
      <statement>The honeypot MUST answer each path with a fixed tier and status: / 0/200; /login 1/401; /api/v1/status 1/200; /api/v1/users 2/200; /wayne-enterprises/payroll 2/403; /cave/vehicle-bay/status 2/200; /admin 3/401; /cave/archives/{id} 3/200 echoing the id; /api/v1/protocol/knightfall 4/403 with header X-Protocol-Status: exists; any other path 0/404.</statement>
      <verification>Given each listed path, the system returns the listed status and tier, and the knightfall response carries X-Protocol-Status: exists.</verification>
      <evidence kind="code" ref="services/honeypot/routes.py:_ROUTES"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py:test_route_status_codes"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py:test_knightfall_leaks_header_despite_403"/>
    </requirement>

    <requirement id="R-003" priority="MUST" origin="code" source="FR-003">
      <title>Cookie sessionization with a gap</title>
      <statement>Given a request without the batcave_sid cookie, with an unknown cookie, or idle for at least SESSION_GAP_SECONDS (default 120), the honeypot MUST mint a new UUID session_id and set it as an httponly, samesite=strict cookie. Given a known, fresh cookie it MUST continue that session regardless of source IP or user agent. State is in memory and evicted after 4x the gap.</statement>
      <verification>Given a request just over the gap, a new session starts; given a fresh cookie with a rotated IP and UA, the same session continues.</verification>
      <evidence kind="code" ref="services/honeypot/session.py:SessionTracker.session_id_for"/>
      <evidence kind="test" ref="tests/test_honeypot_session.py:test_a_known_cookie_continues_its_session_only_within_the_gap"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py:test_cookie_carries_session_across_rotated_identity"/>
    </requirement>

    <requirement id="R-004" priority="MUST" origin="code" source="FR-004">
      <title>Health probe is not traffic</title>
      <statement>GET /healthz MUST return {"status":"ok"}, publish no event and set no cookie.</statement>
      <verification>Given GET /healthz, no event is produced and no Set-Cookie header is returned.</verification>
      <evidence kind="code" ref="services/honeypot/app.py:healthz"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py:test_healthz_does_not_set_a_session_cookie"/>
    </requirement>

    <requirement id="R-005" priority="MUST" origin="code" source="FR-005">
      <title>Forwarded-for trust flag, loopback only</title>
      <statement>When HONEYPOT_TRUST_FORWARDED_FOR is 1, true or yes, source_ip MUST be the first X-Forwarded-For entry; otherwise it MUST be the TCP peer address. docker-compose sets the flag to true and MUST publish port 8000 on 127.0.0.1 only, so only local processes can set source_ip.</statement>
      <verification>Given HONEYPOT_TRUST_FORWARDED_FOR enabled with X-Forwarded-For: 192.0.2.10, 198.51.100.1, when a request hits the honeypot, then the published event's source_ip is 192.0.2.10; given the flag disabled, then source_ip is the TCP peer address; docker-compose maps 8000 as 127.0.0.1:8000:8000.</verification>
      <evidence kind="code" ref="services/honeypot/app.py:_resolve_source_ip"/>
      <evidence kind="code" ref="docker-compose.yml:81"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py:test_forwarded_for_is_trusted_only_when_flag_is_on"/>
      <evidence kind="test" ref="tests/test_scaffolding.py:test_compose_publishes_ports_on_loopback_only"/>
    </requirement>

    <requirement id="R-006" priority="MUST" origin="code" source="FR-006">
      <title>Simulator control headers</title>
      <statement>X-Client-Ts MUST populate client_ts (ISO-8601; unparseable gives null). X-Sim-Delay-Ms MUST delay the response by that many ms, clamped to [0, 5000]; negative, NaN or invalid gives 0. X-Attempt-Id MUST populate attempt_id and X-Run-Id MUST populate run_id.</statement>
      <verification>Given X-Sim-Delay-Ms of 999999, the delay is 5000 ms; given X-Run-Id, the event carries that run_id.</verification>
      <evidence kind="code" ref="services/honeypot/app.py:_parse_sim_delay_ms (MAX_SIM_DELAY_MS)"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py:test_run_id_threaded_onto_event"/>
    </requirement>

    <requirement id="R-007" priority="MUST" origin="code" source="FR-007">
      <title>Honeypot-executed pathologies</title>
      <statement>Given X-Sim-Pathology tokens, the honeypot MUST alter the published event: unkeyed gives a null key; undeserializable gives raw non-JSON bytes; duplicate_delivery produces the identical value twice; missing_source_ip and missing_path null that field; schema_drift sets schema_version v2 plus tls_fingerprint; clock_skew_future_received_at moves received_at 1 h ahead; clock_skew_negative_response makes response_time_ms negative.</statement>
      <verification>Given each token, the produced message shows the listed change; duplicate_delivery yields two byte-identical values.</verification>
      <evidence kind="code" ref="services/honeypot/app.py:_handle_request"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py:test_pathology_field_mutations"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py:test_pathology_duplicate_delivery_produces_two_identical_values"/>
    </requirement>

    <requirement id="R-008" priority="MUST" origin="code" source="FR-008">
      <title>Honeypot never acts on request content; bodies capped</title>
      <statement>The honeypot MUST NOT forward or execute a request body. It MUST read the body in chunks, keep the first 65536 bytes as a UTF-8 string (invalid bytes replaced), record the full length in body_bytes, and return the static response.</statement>
      <verification>Given a 1 MB body, request_body holds 65536 bytes, body_bytes is the full size, and the response is the route's canned one.</verification>
      <evidence kind="code" ref="services/honeypot/app.py:_read_capped (MAX_BODY_BYTES)"/>
      <evidence kind="code" ref="services/honeypot/routes.py:match_route"/>
      <evidence kind="test" ref="tests/test_honeypot_routing.py (MAX_BODY_BYTES)"/>
    </requirement>

    <!-- Simulator -->
    <requirement id="R-009" priority="MUST" origin="code" source="FR-009">
      <title>Headless attack CLI</title>
      <statement>Given `--villain SLUG` or `--all`, the simulator MUST run each villain `--runs` times (default 1) with all pathologies unless `--no-pathologies`, time scale default 0.05, seed `seed + villain_index*1000 + run`, and print one line per run. An unknown slug, or neither option, MUST exit with an argparse error. If any message was not delivered to the broker, it MUST exit nonzero with the undelivered count.</statement>
      <verification>Given a fake producer that leaves messages undelivered, the CLI exits nonzero naming the count.</verification>
      <evidence kind="code" ref="services/simulator/__main__.py:main"/>
      <evidence kind="code" ref="services/simulator/machine.py:StageMachine._delivery_report"/>
      <evidence kind="test" ref="tests/test_simulator_session.py"/>
    </requirement>

    <requirement id="R-010" priority="MUST" origin="code" source="FR-010">
      <title>Technique gating</title>
      <statement>Given a villain and a stage, the available techniques MUST be exactly those whose min_intelligence, min_power and min_strength the villain's stats meet or exceed.</statement>
      <verification>Given Ra's al Ghul, every technique except privesc_exploit is reachable; the dbt gating assertion passes.</verification>
      <evidence kind="code" ref="services/simulator/catalog.py:gated_techniques"/>
      <evidence kind="test" ref="tests/test_simulator_catalog.py:test_ras_al_ghul_reaches_everything_except_privesc_exploit"/>
      <evidence kind="test" ref="transform/tests/assert_technique_gating_respected.sql"/>
    </requirement>

    <requirement id="R-011" priority="MUST" origin="code" source="FR-011">
      <title>Success probability</title>
      <statement>For each attempt, p MUST equal base_success_rate × (0.5 + Σ weight_i × stat_i / 100) × retry_penalty^(technique_attempt_seq − 1) × stage difficulty_multiplier, clamped to [0.02, 0.95].</statement>
      <verification>Given inputs whose unclamped formula value falls below 0.02 (high technique_attempt_seq) and inputs whose unclamped value exceeds 0.95 (high base_success_rate, max stats, stage 1), when compute_probability is called, then it returns exactly 0.02 and 0.95 respectively; observed success rates fall within the calibration band of assert_probability_calibration.sql.</verification>
      <evidence kind="code" ref="services/simulator/probability.py:compute_probability"/>
      <evidence kind="test" ref="tests/test_simulator_probability.py:test_probability_clamped_to_bounds"/>
      <evidence kind="test" ref="transform/tests/assert_probability_calibration.sql"/>
    </requirement>

    <requirement id="R-012" priority="MUST" origin="code" source="FR-012">
      <title>Detection outcome</title>
      <statement>For each attempt, noise_generated MUST equal noise_level × technique_attempt_seq, and detection probability MUST equal min(0.85, 0.05 × noise × (1 − 0.7 × intelligence/100)). A detection roll below it MUST give outcome `detected`, ahead of the success roll.</statement>
      <verification>Given two villains differing only in intelligence, the higher one has the lower detection probability.</verification>
      <evidence kind="code" ref="services/simulator/probability.py:compute_detection_probability"/>
      <evidence kind="test" ref="tests/test_simulator_probability.py:test_detection_rises_with_noise_and_falls_with_evasion"/>
      <evidence kind="doc" ref="docs/07-attack-chain.md:What makes an attempt detected"/>
    </requirement>

    <requirement id="R-013" priority="MUST" origin="code" source="FR-013">
      <title>Stage machine progression</title>
      <statement>On entering a stage, gated candidates MUST be shuffled with the run's RNG and the first opens the stage. On failure the villain stalls if failures ≥ failure_tolerance; otherwise it pivots to the first untried candidate if targeting_precision ≥ 0.5, else retries while the next p ≥ 0.05, else pivots, else stalls. A stage with no candidates, or 400 attempts, MUST stall the run. `detected` MUST neither clear a stage nor count as a failure.</statement>
      <verification>Given many seeds, every gated technique is reached; the pinned seeded attempt sequence is unchanged.</verification>
      <evidence kind="code" ref="services/simulator/machine.py:StageMachine.enter_stage"/>
      <evidence kind="test" ref="tests/test_simulator_session.py:test_technique_selection_reaches_the_whole_gated_catalog_over_many_seeds"/>
      <evidence kind="test" ref="tests/test_simulator_machine.py:test_seeded_attempt_sequence_is_pinned_across_the_stage_machine_extraction"/>
    </requirement>

    <requirement id="R-014" priority="MUST" origin="code" source="FR-014">
      <title>Autopilot grind continuation</title>
      <statement>After the stage loop ends, a headless villain that is not a clean operator MUST keep repeating its last technique as `retry` attempts until attempt_seq reaches request_budget (requests_per_min × session_duration_s / 60) or 400.</statement>
      <verification>Given a non-clean-operator villain, attempts continue as retries up to the budget; Ra's al Ghul and Catwoman stop without grinding.</verification>
      <evidence kind="code" ref="services/simulator/session.py:run_scripted_session"/>
      <evidence kind="code" ref="services/simulator/machine.py:StageMachine.grind_attempt"/>
      <evidence kind="test" ref="tests/test_simulator_signatures.py (grind)"/>
    </requirement>

    <requirement id="R-015" priority="MUST" origin="code" source="FR-015">
      <title>Layer 1 behavior profile</title>
      <statement>Pacing, jitter, duration, failure tolerance (1 + int((durability/100)^2 × 30)), body size, repetition, growth, tier aggression, evasion, precision and UA rotation (intelligence ≥ 80) MUST be derived from a villain's six powerstats, never set per villain.</statement>
      <verification>Given higher durability, session duration and tolerance increase.</verification>
      <evidence kind="code" ref="services/simulator/behavior.py:BehaviorProfile.from_villain"/>
      <evidence kind="test" ref="tests/test_simulator_behavior.py:test_a_higher_stat_gives_a_higher_property"/>
    </requirement>

    <requirement id="R-016" priority="MUST" origin="code" source="FR-016">
      <title>Layer 2 villain signatures</title>
      <statement>The simulator MUST transform each villain's request specs: Riddler adds a riddle= parameter on every request; Two-Face sends every spec twice; Joker has a 25% chance per request of an absurd method; Scarecrow adds a GET /admin/NNNN 404 per spec; Bane collapses every spec to the deepest one; Penguin rotates IP; Harley has burstiness 0.8; Mister Freeze adds a 250 ms server delay; Ra's al Ghul and Catwoman exit without the grind; Poison Ivy and Killer Croc have no signature. docs/03 and the v2 prompt notes describe exactly this.</statement>
      <verification>Given Two-Face, every request is issued twice; v2 signature notes cover all 12 villains.</verification>
      <evidence kind="code" ref="services/simulator/signatures.py:signature_for"/>
      <evidence kind="test" ref="tests/test_simulator_signatures.py:test_each_villain_signature_has_its_quirk"/>
      <evidence kind="code" ref="services/triage/prompts/v2/signature_notes.json"/>
    </requirement>

    <requirement id="R-017" priority="MUST" origin="code" source="FR-017">
      <title>Synthetic per-run identity</title>
      <statement>Each run MUST present a source IP from 192.0.2.1-254 via X-Forwarded-For and a user agent from a fixed pool of six. Penguin MUST draw a new IP per request; villains with intelligence ≥ 80 MUST draw a new UA per request.</statement>
      <verification>Given any run, source_ip is in 192.0.2.0/24.</verification>
      <evidence kind="code" ref="services/simulator/identity.py:RunIdentity"/>
      <evidence kind="test" ref="tests/test_simulator_identity.py:test_source_ip_is_test_net"/>
    </requirement>

    <requirement id="R-018" priority="MUST" origin="code" source="FR-018">
      <title>Attempt events and correlated traffic</title>
      <statement>For each attempt, the simulator MUST publish one `attempt` event keyed by session_id. If the technique has produces_traffic, it MUST first send that technique's request specs (after the signature) to the honeypot, each carrying X-Attempt-Id = attempt_id, X-Run-Id and identity headers. Techniques without traffic MUST send no request. Delivery failures MUST be counted, not only printed.</statement>
      <verification>Given a run, every attempt is published with a matching key, and every request for it carries its attempt_id.</verification>
      <evidence kind="code" ref="services/simulator/machine.py:StageMachine._emit"/>
      <evidence kind="test" ref="tests/test_simulator_session.py:test_every_attempt_is_published_to_kafka_with_matching_key"/>
      <evidence kind="test" ref="tests/test_simulator_traffic.py:test_every_driven_request_carries_the_attempt_id"/>
    </requirement>

    <requirement id="R-019" priority="MUST" origin="code" source="FR-019">
      <title>One attack_run per run</title>
      <statement>At the end of each run, the simulator MUST publish one `attack_run` event keyed by run_id carrying villain_slug, timestamps, duration, requests_sent (technique-driven only), attempts_made, max_stage_reached, run_outcome (`cleared` iff max_stage_reached ≥ 4), pathologies_enabled, timing_compression_factor and session_source.</statement>
      <verification>Given a finished run, exactly one attack_run lands and the landed schema covers every model field.</verification>
      <evidence kind="code" ref="services/simulator/machine.py:StageMachine.finish"/>
      <evidence kind="test" ref="tests/test_consumer_schemas.py:test_landed_schema_covers_every_model_field"/>
    </requirement>

    <requirement id="R-020" priority="MUST" origin="code" source="FR-020">
      <title>Simulator-side pathology injection</title>
      <statement>For each outgoing request, the simulator MUST roll every enabled per-request pathology at its rate in pathologies.yml: malformed_body sends `{"truncated": `; out_of_order (±30 s) and late_arrival (1-6 h old) go through X-Client-Ts; other tokens are forwarded in X-Sim-Pathology. Burst gives a window of 10 attempts with no sleep. Schema_drift arms at a random attempt and stays on. Attempt and attack_run events MUST never be corrupted.</statement>
      <verification>Given many requests, each pathology fires at roughly its configured rate and rides headers to the honeypot.</verification>
      <evidence kind="code" ref="services/simulator/pathologies.py:PathologyInjector.decide"/>
      <evidence kind="test" ref="tests/test_simulator_pathologies.py:test_rates_fire_at_roughly_their_configured_frequency"/>
      <evidence kind="test" ref="tests/test_simulator_session.py:test_pathologies_ride_headers_to_the_honeypot_and_run_id_is_stamped"/>
    </requirement>

    <requirement id="R-021" priority="MUST" origin="code" source="FR-021">
      <title>Session warm-up</title>
      <statement>Before entering a stage, the simulator MUST send GET / with X-Attempt-Id "session-bootstrap" and take session_id from the batcave_sid cookie. If no cookie comes back it MUST raise RuntimeError.</statement>
      <verification>Given a run, the first request carries attempt id session-bootstrap and the session_id matches the cookie.</verification>
      <evidence kind="code" ref="services/simulator/machine.py:StageMachine.start"/>
      <evidence kind="test" ref="tests/test_simulator_session.py (session-bootstrap)"/>
    </requirement>

    <!-- Consumer -->
    <requirement id="R-022" priority="MUST" origin="code" source="FR-022">
      <title>Flush then commit</title>
      <statement>The consumer (group attack-events-writer, auto-commit off, earliest reset) MUST buffer messages and flush at CONSUMER_FLUSH_MAX_MESSAGES (default 5000) or CONSUMER_FLUSH_INTERVAL_S (default 30), writing every Parquet and quarantine file before a synchronous offset commit. If a write fails for a reason no single row explains, nothing MUST be committed.</statement>
      <verification>Given a batch, every write completes before the commit; given a failing write, no offset is committed.</verification>
      <evidence kind="code" ref="services/consumer/consumer.py:LandingConsumer.flush_and_commit"/>
      <evidence kind="test" ref="tests/test_consumer_loop.py:test_every_write_completes_before_the_offset_commit"/>
      <evidence kind="test" ref="tests/test_consumer_loop.py:test_a_failed_write_prevents_the_commit"/>
    </requirement>

    <requirement id="R-023" priority="MUST" origin="code" source="FR-023">
      <title>Hive-partitioned landing by received_at</title>
      <statement>Each parsed event MUST land in data/raw/&lt;event_kind&gt;/dt=YYYY-MM-DD/hour=HH/part-&lt;uuid&gt;.parquet, partitioned by received_at in UTC, never client_ts, written to a temp name and then renamed.</statement>
      <verification>Given events whose client_ts and received_at differ by hour, the partition follows received_at and no temp file remains.</verification>
      <evidence kind="code" ref="services/consumer/writer.py:partition_key"/>
      <evidence kind="test" ref="tests/test_consumer_loop.py:test_rows_are_partitioned_by_received_at_not_client_ts"/>
      <evidence kind="test" ref="tests/test_consumer_writer.py:test_write_parquet_lands_at_the_hive_path_and_leaves_no_temp_file"/>
    </requirement>

    <requirement id="R-024" priority="MUST" origin="code" source="FR-024">
      <title>Quarantine instead of crash</title>
      <statement>The consumer MUST quarantine, commit with the batch, and keep consuming: (a) to data/quarantine/undeserializable/ any message whose value is null, not JSON, not a JSON object, or whose event_kind is not one of the five known kinds; (b) to data/quarantine/invalid_fields/ any row whose field value does not convert to its declared column type, or whose received_at overflows, while the other rows of the batch land; (c) any polled Kafka message carrying a non-null message.error() MUST be logged as a warning and skipped without buffering, quarantining, or advancing offsets. Files are named partition=P-offset=O.json and a replay overwrites the same file. landing-check counts both categories.</statement>
      <verification>Given a batch with one non-integer path_tier, every other row lands, that row is quarantined, and offsets commit; given a tombstone, it is quarantined; replays write no duplicate files; given a polled Kafka message with a non-null error(), nothing is buffered, nothing is quarantined, and no offset commit occurs.</verification>
      <evidence kind="code" ref="services/consumer/consumer.py:parse_event"/>
      <evidence kind="code" ref="services/consumer/consumer.py:LandingConsumer._land"/>
      <evidence kind="code" ref="services/consumer/consumer.py:LandingConsumer.handle"/>
      <evidence kind="test" ref="tests/test_consumer_loop.py:test_undeserializable_is_quarantined_and_the_loop_continues"/>
      <evidence kind="test" ref="tests/test_consumer_writer.py:test_quarantine_is_idempotent_on_replay"/>
      <evidence kind="test" ref="tests/test_consumer_loop.py:test_a_kafka_error_message_is_skipped_without_buffering"/>
    </requirement>

    <requirement id="R-025" priority="MUST" origin="code" source="FR-025">
      <title>Unusable received_at still lands</title>
      <statement>Given a parsed event whose received_at is missing or unparseable, the consumer MUST partition it by landed_at and land it with the original value intact.</statement>
      <verification>Given a missing received_at, the row lands under its landed_at partition.</verification>
      <evidence kind="code" ref="services/consumer/consumer.py:LandingConsumer._partition_for"/>
      <evidence kind="test" ref="tests/test_consumer_loop.py:test_unusable_received_at_falls_back_to_landed_at"/>
    </requirement>

    <requirement id="R-026" priority="MUST" origin="code" source="FR-026">
      <title>Declared landed schema with drift columns</title>
      <statement>Each landed row MUST have the envelope fields, its kind's declared fields and kafka_partition, kafka_offset and landed_at. Undeclared fields MUST land as string columns; headers, parameters and extracted_intent_flags as JSON strings.</statement>
      <verification>Given a schema-drift event, tls_fingerprint lands as an extra string column.</verification>
      <evidence kind="code" ref="services/consumer/schemas.py:landed_schema"/>
      <evidence kind="test" ref="tests/test_consumer_writer.py:test_schema_drift_lands_as_an_extra_string_column"/>
    </requirement>

    <requirement id="R-027" priority="MUST" origin="code" source="FR-027">
      <title>Graceful drain on signal</title>
      <statement>Given SIGTERM or SIGINT, the consumer MUST stop polling, flush and commit what is buffered, then close.</statement>
      <verification>Given a stop with a non-empty buffer, the buffer lands and commits before exit.</verification>
      <evidence kind="test" ref="tests/test_consumer_loop.py:test_graceful_stop_drains_the_buffer_before_exit"/>
    </requirement>

    <!-- Transform -->
    <requirement id="R-028" priority="MUST" origin="code" source="FR-028">
      <title>Staging deduplication</title>
      <statement>For each landed kind, staging MUST keep one row per event_id: earliest received_at, then lowest kafka_offset; for chat_turn a non-null user_text wins remaining ties. Distinct-event_id duplicates (Two-Face) MUST survive.</statement>
      <verification>event_id is unique in staging; the Two-Face survival assertion and its non-vacuity guard pass.</verification>
      <evidence kind="code" ref="transform/models/staging/stg_attack_events_typed.sql:deduplicated"/>
      <evidence kind="test" ref="transform/tests/assert_twoface_duplicates_survive.sql"/>
      <evidence kind="test" ref="transform/tests/assert_twoface_test_is_not_vacuous.sql"/>
    </requirement>

    <requirement id="R-029" priority="MUST" origin="code" source="FR-029">
      <title>Quarantine flagging, never dropping</title>
      <statement>A request row MUST be flagged with quarantine_reason null_event_id, null_received_at, null_path or future_received_at (received_at &gt; landed_at + 1 min). Flagged rows go to fct_quarantined_events; clean rows go to fct_attack_events and the feature models.</statement>
      <verification>quarantine_reason accepts only the listed values; flagged and clean rows partition the request stream.</verification>
      <evidence kind="code" ref="transform/models/marts/fct_quarantined_events.sql"/>
      <evidence kind="test" ref="transform/models/staging/schema.yml:quarantine_reason accepted_values"/>
    </requirement>

    <requirement id="R-030" priority="MUST" origin="code" source="FR-030">
      <title>JSON body validity</title>
      <statement>body_is_valid_json MUST be null when there is no body or the body does not start with { or [; otherwise json_valid(body).</statement>
      <verification>Given a non-JSON-shaped body, the value is null; given a truncated object, false.</verification>
      <evidence kind="code" ref="transform/macros/is_valid_json.sql"/>
      <evidence kind="test" ref="tests/test_dbt_macros.py:test_only_json_shaped_bodies_are_ever_judged"/>
    </requirement>

    <requirement id="R-031" priority="MUST" origin="code" source="FR-031">
      <title>No invalid_body_ratio feature</title>
      <statement>The observed feature model and the LLM context MUST NOT carry invalid_body_ratio. Malformed bodies remain counted in reconciliation.</statement>
      <verification>Given the built warehouse, int_session_features_observed has no invalid_body_ratio column and the context feature list has 30 entries without it.</verification>
      <evidence kind="code" ref="services/triage/context.py:FEATURE_COLUMNS"/>
      <evidence kind="test" ref="tests/test_triage_context.py"/>
    </requirement>

    <requirement id="R-032" priority="MUST" origin="code" source="FR-032">
      <title>Negative response_time_ms clamped and counted</title>
      <statement>Staging MUST set a negative response_time_ms to null and flag it with response_time_was_negative; mart_reconciliation MUST count the flag.</statement>
      <verification>Given the clock-skew pathology, no negative response_time_ms reaches fct_attack_events and the reconciliation count equals the flagged rows.</verification>
      <evidence kind="code" ref="transform/models/staging/stg_attack_events_typed.sql:80-82"/>
      <evidence kind="test" ref="transform/tests/assert_no_negative_durations.sql"/>
    </requirement>

    <requirement id="R-033" priority="MUST" origin="code" source="FR-033">
      <title>Observed session features</title>
      <statement>From non-quarantined requests ordered by received_at, the model MUST emit one row per session_id with request_count, duration_s (floor 0.001), requests_per_min (cap 600), max_path_tier, error_ratio, distinct IPs and UAs, null_ip_ratio, inter_request_stddev_ms, body stats, body_bytes_trend (Pearson vs order, 0 if constant), path entropy and distinct paths, exact_duplicate_path_pairs, wasted_request_ratio, time_to_tier3_s (null if never), late_arrival_count (client_ts &gt; 30 min older than received_at), riddle_param_count and evidence counts.</statement>
      <verification>No derived duration is negative; received_at never goes backwards within a session.</verification>
      <evidence kind="code" ref="transform/models/intermediate/int_session_features_observed.sql"/>
      <evidence kind="test" ref="transform/tests/assert_no_negative_durations.sql"/>
      <evidence kind="test" ref="transform/tests/assert_session_ordering_preserved.sql"/>
    </requirement>

    <requirement id="R-034" priority="MUST" origin="code" source="FR-034">
      <title>Streak evidence features</title>
      <statement>repeated_auth_failure_runs MUST count maximal runs of ≥ 3 consecutive 401s; path_enumeration_runs runs of ≥ 3 first-seen paths; sensitive_data_access_runs runs of ≥ 2 tier ≥ 3 requests. The minimum lengths are dbt vars.</statement>
      <verification>Every high-observability technique leaves non-zero evidence.</verification>
      <evidence kind="code" ref="transform/models/intermediate/int_session_features_observed.sql:streak_counts"/>
      <evidence kind="test" ref="transform/tests/assert_high_observability_techniques_leave_evidence.sql"/>
    </requirement>

    <requirement id="R-035" priority="MUST" origin="code" source="FR-035">
      <title>Traversal and injection matchers</title>
      <statement>traversal_pattern_count and injection_pattern_count MUST count requests whose lowercased path + query + body match the traversal set (../ and its encodings) or the injection set (; or %3b followed by a command, |, backtick, $(, union select, ' or 1=1, &lt;script). The sets MUST NOT overlap on catalog payloads.</statement>
      <verification>No catalog payload matches both sets; benign catalog paths match neither.</verification>
      <evidence kind="code" ref="transform/macros/attack_patterns.sql"/>
      <evidence kind="test" ref="tests/test_dbt_attack_patterns.py:test_a_payload_matches_only_its_own_matcher"/>
    </requirement>

    <requirement id="R-036" priority="MUST" origin="code" source="FR-036">
      <title>Chat features</title>
      <statement>chat_turns_completed MUST equal count(distinct turn_number); probe_engagement_ratio the average over user rows of (not refused and at least one flag); intent_flags_triggered the sum of flag-array lengths. All MUST be 0 for sessions without chat, and none MUST feed the threat score.</statement>
      <verification>The chat-feature exclusion assertion passes and fails when a chat column is present or the table is missing.</verification>
      <evidence kind="code" ref="transform/models/intermediate/int_session_features_observed.sql:chat"/>
      <evidence kind="test" ref="tests/test_dbt_guard_tests.py"/>
      <evidence kind="test" ref="transform/tests/assert_chat_features_excluded_from_threat_score.sql"/>
    </requirement>

    <requirement id="R-037" priority="MUST" origin="code" source="FR-037">
      <title>Ground-truth session and stage features</title>
      <statement>int_session_features_truth (stages cleared, attempts, success rate, technique/attack/tactic sets, retry/pivot ratios, attempts_per_stage_reached, noise, detected count, abandoned flag) and int_stage_progression (per session-stage attempts, successes, pivots, retries, cleared_at, dwell) MUST be computed from attempts only. fct_stage_progression (tagged ground_truth) MUST publish int_stage_progression joined to dim_stages (stage_name, attack_tactic_id, attack_tactic_name) at session-stage grain.</statement>
      <verification>Given built ground-truth attempts, when dbt build runs, then no stage is entered without the previous one cleared (assert_stage_monotonic), fct_stage_progression is materialized with one row per session-stage enriched with stage dimension columns, and no triage_input model descends from it (test_no_ground_truth_leakage).</verification>
      <evidence kind="code" ref="transform/models/intermediate/int_session_features_truth.sql"/>
      <evidence kind="code" ref="transform/models/marts/fct_stage_progression.sql"/>
      <evidence kind="test" ref="transform/tests/assert_stage_monotonic.sql"/>
      <evidence kind="test" ref="tests/test_no_ground_truth_leakage.py:test_no_triage_input_model_descends_from_ground_truth"/>
    </requirement>

    <requirement id="R-038" priority="MUST" origin="code" source="FR-038">
      <title>Threat score</title>
      <statement>threat_score MUST equal 25·tier/4 + 15·enumeration + 15·exploit evidence (cap 3) + 10·auth failure (cap 1) + 10·error_ratio + 10·(1 − min(stddev/1000, 1)) + 10·evasion + 5·ln(1+rpm)/ln(601), rounded to 2 places, each component a column. above_triage_threshold MUST be score ≥ var triage_threshold (60). Chat features MUST NOT be components.</statement>
      <verification>Scores lie within bounds; the chat-feature exclusion assertion passes.</verification>
      <evidence kind="code" ref="transform/models/marts/mart_threat_scores.sql"/>
      <evidence kind="test" ref="transform/tests/assert_threat_score_bounds.sql"/>
    </requirement>

    <requirement id="R-039" priority="MUST" origin="code" source="FR-039">
      <title>Observed/truth lineage boundary</title>
      <statement>The build MUST fail if any model tagged triage_input has an ancestor tagged ground_truth or is downstream of stg_attack_attempts, stg_attack_runs, int_stage_progression or int_session_features_truth. attempt_id MUST be stripped before any triage_input model.</statement>
      <verification>The manifest lineage checker passes on the real manifest and catches the synthetic known-bad manifests.</verification>
      <evidence kind="code" ref="tests/test_no_ground_truth_leakage.py:find_leaks"/>
      <evidence kind="test" ref="tests/test_no_ground_truth_leakage.py:test_no_triage_input_model_descends_from_ground_truth"/>
    </requirement>

    <requirement id="R-040" priority="MUST" origin="code" source="FR-040">
      <title>No correlation identifiers in triage input</title>
      <statement>No triage_input model MUST carry attempt_id or the raw headers JSON. run_id MAY remain in triage_input models but MUST NOT be sent to the LLM. The column guard MUST find triage_input models by tag and fail if a tagged model is missing from its dependency list.</statement>
      <verification>Given the built warehouse, no triage_input relation has an attempt_id or headers column; adding a tagged model without listing it fails the guard.</verification>
      <evidence kind="code" ref="transform/models/staging/stg_attack_events.sql"/>
      <evidence kind="test" ref="transform/tests/assert_no_attempt_id_in_triage_input.sql"/>
      <evidence kind="test" ref="tests/test_dbt_guard_tests.py"/>
    </requirement>

    <requirement id="R-041" priority="MUST" origin="code" source="FR-041">
      <title>Data-quality assertions</title>
      <statement>`dbt build` MUST fail when any singular assertion fails: calibration gap beyond 3 binomial SE and 0.02 (techniques with ≥ 30 scoreable attempts); gating violated; a stage entered without the previous cleared; Two-Face repeated paths lost, or fewer than 50% of Two-Face sessions qualifying; a schema_version other than v1 or v2; a villain count other than 12; ambiguous villain names; received_at going backwards in a session; a negative derived duration; a non-null user_text in the committed chat_turn sample; a high-observability technique with zero evidence; any received_at more than 5 minutes ahead of the build; an eval snapshot other than exactly one row; chat features in the threat score; attempt_id or headers in triage input; a threat score out of bounds.</statement>
      <verification>The 17 singular tests in transform/tests run in `dbt build` and pass on the committed sample.</verification>
      <evidence kind="code" ref="transform/tests/"/>
      <evidence kind="test" ref="transform/tests/assert_probability_calibration.sql"/>
      <evidence kind="test" ref="transform/tests/assert_no_future_timestamps.sql"/>
    </requirement>

    <requirement id="R-042" priority="MUST" origin="code" source="FR-042">
      <title>Tolerant raw source read</title>
      <statement>Given an event kind with no landed Parquet, staging MUST read a typed empty relation; otherwise it MUST read the glob with hive_partitioning, union_by_name and pinned dt DATE / hour VARCHAR. An unknown kind with no column list MUST fail compilation.</statement>
      <verification>The empty relation is valid SQL returning no rows.</verification>
      <evidence kind="code" ref="transform/macros/raw_events.sql"/>
      <evidence kind="test" ref="tests/test_dbt_empty_relations.py:test_empty_relation_is_valid_sql_and_returns_no_rows"/>
    </requirement>

    <requirement id="R-043" priority="MUST" origin="code" source="FR-043">
      <title>Reconciliation mart</title>
      <statement>mart_reconciliation MUST emit 19 ordered metric rows: requests sent, landed (distinct partition/offset), deduped, duplicate copies, quarantined by reason, clean, invalid bodies, null IPs, negative response times (raw and deduped), drifted schema, late arrivals (raw and post-quarantine), attempts vs attempts_made, runs and sessions. `make reconcile` prints it.</statement>
      <verification>Given an isolated tmp_path dbt run --select +mart_reconciliation over the committed sample-0.parquet files, when mart_reconciliation is queried, then it returns all 19 ordered rows matching the committed sample's known counts.</verification>
      <evidence kind="code" ref="transform/models/marts/mart_reconciliation.sql"/>
      <evidence kind="code" ref="Makefile (reconcile)"/>
      <evidence kind="test" ref="tests/test_dbt_reconciliation.py:test_mart_reconciliation_matches_committed_sample"/>
    </requirement>

    <requirement id="R-044" priority="MUST" origin="code" source="FR-044">
      <title>Ground-truth analytic marts</title>
      <statement>The project MUST build mart_killchain_funnel (stage × villain enter/clear counts, mean attempts, dwell, clear_rate), mart_technique_efficacy (technique × villain observed vs computed rate over non-detected attempts), mart_detection_correlation (evidence volume per technique via attempt_id, plus left_evidence) and mart_remediation (predicted techniques joined to the mitigations seed, keeping null mitigations).</statement>
      <verification>Given dbt test, schema and singular tests assert non-null keys, composite key uniqueness, and rate bounds on mart_killchain_funnel, mart_technique_efficacy, mart_detection_correlation, and mart_remediation.</verification>
      <evidence kind="code" ref="transform/models/marts/mart_killchain_funnel.sql"/>
      <evidence kind="code" ref="transform/models/marts/mart_technique_efficacy.sql"/>
      <evidence kind="code" ref="transform/models/marts/mart_detection_correlation.sql"/>
      <evidence kind="code" ref="transform/models/marts/mart_remediation.sql"/>
      <evidence kind="test" ref="transform/models/marts/schema.yml"/>
      <evidence kind="test" ref="transform/tests/assert_analytic_mart_bounds.sql"/>
    </requirement>

    <requirement id="R-045" priority="MUST" origin="code" source="FR-045">
      <title>Evaluation marts scoped to one snapshot</title>
      <statement>int_eval_snapshot MUST return exactly one snapshot_id: var eval_snapshot when set, else the non-console snapshot with the latest issued_at. fct_triage_evaluations (exact, top-3, archetype, true_max_stage, stage_exact, stage_within_one), fct_technique_evaluations (predicted vs attempted per order × the 23 catalog techniques, with outcome_class) and fct_tactic_evaluations (per order × tactic, predicted from identified_tactics or a predicted technique) MUST read only that snapshot, inner-join fct_attack_runs and keep only session_source='headless'. mart_detection_coverage MUST report recall per source by tier (high, partial, low_camouflaged, low_no_evidence).</statement>
      <verification>Given two snapshots, the marts see only the chosen one and the var overrides the default; the one-row assertion passes.</verification>
      <evidence kind="code" ref="transform/models/marts/int_eval_snapshot.sql"/>
      <evidence kind="code" ref="transform/models/marts/fct_tactic_evaluations.sql"/>
      <evidence kind="test" ref="tests/test_eval_snapshot.py"/>
      <evidence kind="test" ref="tests/test_eval_reconstruction.py"/>
    </requirement>

    <requirement id="R-046" priority="MUST" origin="code" source="FR-046">
      <title>Warehouse materialization</title>
      <statement>All dbt models except the ephemeral stg_attack_events_typed MUST materialize as tables in data/warehouse.duckdb with session TimeZone UTC.</statement>
      <verification>dbt_project.yml sets table materialization and profiles.yml sets TimeZone UTC; the dbt pytests build against them.</verification>
      <evidence kind="code" ref="transform/dbt_project.yml"/>
      <evidence kind="code" ref="transform/profiles.yml"/>
    </requirement>

    <!-- Triage -->
    <requirement id="R-047" priority="MUST" origin="code" source="FR-047">
      <title>Batch triage trigger</title>
      <statement>`make triage` MUST select up to LIMIT (default 60) sessions with above_triage_threshold, highest score first, skipping the baseline's reference sessions, into one new snapshot. `make triage-eval-sample` (`--stratified-per-villain N`, default 3) MUST take the top N per villain regardless of threshold, also skipping reference and console sessions. Each selected session gets a baseline order, plus an LLM order when GEMINI_API_KEY is set; then `dbt run --select fct_intervention_orders+` runs. When an LLM call fails (transport or parse failure), run_triage MUST print error=&lt;reason&gt; on that session's status line.</statement>
      <verification>Given a warehouse with above-threshold, below-threshold, and reference sessions, when run_triage runs without GEMINI_API_KEY, then it creates a new snapshot, writes one baseline row (and zero llm rows) per eligible non-reference session; when GEMINI_API_KEY is set with a scripted Gemini client, then it writes both baseline and llm rows into that same snapshot. Given a failing Gemini client, when run_triage runs, then stdout includes llm=parse_failed and error= with the failure cause.</verification>
      <evidence kind="code" ref="services/triage/__main__.py:run_triage"/>
      <evidence kind="code" ref="services/triage/__main__.py:_select_sessions"/>
      <evidence kind="code" ref="Makefile (triage, triage-eval-sample)"/>
      <evidence kind="test" ref="tests/test_triage_store.py"/>
    </requirement>

    <requirement id="R-048" priority="MUST" origin="code" source="FR-048">
      <title>Prediction store keyed per snapshot, session and source</title>
      <statement>Each prediction MUST be written to raw_triage_predictions with order_id "&lt;snapshot_id&gt;:&lt;session_id&gt;:&lt;source&gt;" using a named column list. Re-triaging in the same snapshot replaces the row; a new snapshot adds rows. Rows written before snapshots existed MUST be backfilled with snapshot_id 'legacy'; console finale orders use 'console'. A parse-failed LLM result still writes a row.</statement>
      <verification>Two snapshots for one session give two rows; the same snapshot twice gives one; legacy rows are backfilled; inserts survive a reordered schema.</verification>
      <evidence kind="code" ref="services/triage/store.py:_order_id"/>
      <evidence kind="test" ref="tests/test_triage_store.py"/>
      <evidence kind="test" ref="tests/test_triage_console_triage.py:test_re_triaging_the_same_session_overwrites_rather_than_duplicates"/>
    </requirement>

    <requirement id="R-049" priority="MUST" origin="code" source="FR-049">
      <title>Baseline attribution from a fixed reference</title>
      <statement>The baseline MUST z-score 13 observed features against per-villain centroids loaded from the committed reference_profiles.json, built by `make baseline-reference` from headless sessions that are never evaluated (excluding predicted, sample and console sessions); loading MUST raise if the file's features differ from CENTROID_FEATURES. Six hard rules (Riddler, Penguin, Poison Ivy, Scarecrow, Ra's al Ghul, Killer Croc) are checked in order and the first match wins with confidence 0.9; otherwise the nearest centroid wins with confidence 1/(1+d). Alternates are the next two nearest; suspected_archetype is looked up from the predicted villain.</statement>
      <verification>Given feature dicts meeting or failing each of the six hard rules (Riddler, Penguin, Poison Ivy, Scarecrow, Ra's al Ghul, Killer Croc), when classified, then each rule fires only on its declared thresholds and overrides the nearest centroid with confidence 0.9; the reference and the evaluated sessions are disjoint.</verification>
      <evidence kind="code" ref="services/triage/baseline.py:load_reference_profiles"/>
      <evidence kind="code" ref="services/triage/reference.py:build"/>
      <evidence kind="test" ref="tests/test_triage_baseline.py:test_hard_discriminator_overrides_nearest_centroid"/>
      <evidence kind="test" ref="tests/test_triage_baseline.py:test_a_hard_discriminator_fires_only_on_its_own_evidence"/>
    </requirement>

    <requirement id="R-050" priority="MUST" origin="code" source="FR-050">
      <title>Baseline technique reconstruction</title>
      <statement>The baseline MUST predict a technique only when its mapped evidence feature is &gt; 0: active_scan and account_discovery → path_enumeration_runs; brute_force → repeated_auth_failure_runs; exploit_public_app → traversal; exploit_remote_svc → injection; data_local_system → sensitive_data_access_runs.</statement>
      <verification>The technique rules match the enforced evidence mapping.</verification>
      <evidence kind="code" ref="services/triage/baseline.py:classify_techniques"/>
      <evidence kind="test" ref="tests/test_triage_baseline.py:test_a_technique_is_predicted_only_from_its_own_evidence"/>
    </requirement>

    <requirement id="R-051" priority="MUST" origin="code" source="FR-051">
      <title>LLM input context</title>
      <statement>For each session the LLM MUST receive session_id, 30 named observed features, the threat score and its components, the path sequence (all if ≤ 40, else first 20 + marker + last 20), the status-code distribution, distinct UAs, up to 5 bodies truncated to 200 chars, one source IP as an a.b.c.x prefix, and chat turn metadata (no user_text, no bot_text). For prompt versions after v1 it MUST also receive the HTTP method distribution; v1 MUST receive exactly the input it was measured on.</statement>
      <verification>Given 41+ paths, the sequence keeps the first and last 20; given v1, no method distribution is sent.</verification>
      <evidence kind="code" ref="services/triage/context.py:build_session_context"/>
      <evidence kind="test" ref="tests/test_triage_context.py:test_path_sequence_truncates_at_forty_keeping_first_and_last_twenty"/>
    </requirement>

    <requirement id="R-052" priority="MUST" origin="code" source="FR-052">
      <title>LLM call and defensive parse</title>
      <statement>The triage call MUST use Gemini model TRIAGE_MODEL (default gemini-3.1-flash-lite), temperature 0, response_schema TriageOutput and TRIAGE_TIMEOUT_S (default 30 s). A transport error gets one retry after 2 s; a parse failure gets one repair retry; if both fail the result is parse_failed=true and nothing is raised.</statement>
      <verification>Given a transport that always fails, triage_session returns parse_failed and does not raise.</verification>
      <evidence kind="code" ref="services/triage/llm.py:triage_session"/>
      <evidence kind="test" ref="tests/test_triage_llm.py:test_triage_session_never_raises_on_transport_failure"/>
    </requirement>

    <requirement id="R-053" priority="MUST" origin="code" source="FR-053">
      <title>Hallucination validation and name resolution</title>
      <statement>hallucinated_villain MUST be true when suspected_villain is not a known slug and is not "unknown"; hallucinated_technique_count MUST count attack_ids not in the catalog; raw values are kept. A villain name missing only its numeric prefix MUST resolve to the unique matching slug (suspect at write time; suspect and alternates in fct_intervention_orders). alternate_suspects are not flagged.</statement>
      <verification>Given "bane", the stored suspect is "60-bane"; given an invented villain, it is flagged and kept.</verification>
      <evidence kind="code" ref="services/triage/llm.py:validate"/>
      <evidence kind="code" ref="services/triage/llm.py:resolve_villain_slug"/>
      <evidence kind="test" ref="tests/test_triage_llm.py:test_validate_flags_an_unknown_villain_but_keeps_the_value"/>
      <evidence kind="test" ref="tests/test_dbt_villain_names.py"/>
    </requirement>

    <requirement id="R-054" priority="MUST" origin="code" source="FR-054">
      <title>Versioned system prompt</title>
      <statement>The system prompt MUST be rendered from prompts/&lt;PROMPT_VERSION&gt;/ (template plus signature_notes.json) with the roster, archetypes, 12 signature notes and the technique catalog without the observability column. A roster villain with no note MUST raise. PROMPT_VERSION is v2 and every order records it. The rendered v1 prompt MUST stay byte-identical to tests/fixtures/system_prompt_v1.txt, which is never regenerated.</statement>
      <verification>v1 and v2 both load and cover all 12 villains; v1 renders identically to the fixture; observability never appears.</verification>
      <evidence kind="code" ref="services/triage/prompt.py:build_system_prompt"/>
      <evidence kind="test" ref="tests/test_triage_prompt.py:test_observability_is_never_leaked"/>
      <evidence kind="test" ref="tests/test_triage_prompt.py:test_missing_signature_note_raises_rather_than_silently_omitting"/>
    </requirement>

    <requirement id="R-055" priority="MUST" origin="code" source="FR-055">
      <title>Evaluation report</title>
      <statement>`make eval` (with optional SNAPSHOT=&lt;id&gt;) MUST print the snapshot and its n per source, then attribution by source, a confusion matrix per source, technique precision/recall/F1 with unknown_ids_per_order, tactic-level recall, stage reconstruction (exact and within one), named-but-never-attempted rate, confidence calibration (saying "confidence is uninformative" when the gap is under 0.05), and detection coverage. It MUST exit nonzero when the chosen snapshot has orders with no attack run, unless --allow-orphans. `make coverage` prints coverage only.</statement>
      <verification>Given orphaned orders, eval exits 1 naming the count and snapshot; given --allow-orphans, it warns.</verification>
      <evidence kind="code" ref="services/triage/__main__.py:run_eval"/>
      <evidence kind="test" ref="tests/test_eval_snapshot.py"/>
      <evidence kind="test" ref="tests/test_eval_reconstruction.py"/>
    </requirement>

    <!-- Console (Track B) -->
    <requirement id="R-056" priority="MUST" origin="code" source="FR-056">
      <title>Console session lifecycle</title>
      <statement>GET /api/villains MUST return 12 villains with stats and per-stage gating reach. POST /api/session with a known slug MUST create a StageMachine (unseeded RNG, pathologies enabled, timing factor 1.0, no sleeps, session_source console), run the warm-up and enter stage 1. An unknown slug or session gets 404.</statement>
      <verification>The villain list has 12 entries with live gating; an unknown villain is rejected; pathologies are pinned on.</verification>
      <evidence kind="code" ref="services/console/state.py:SessionRegistry.create"/>
      <evidence kind="test" ref="tests/test_console_api.py:test_list_villains_returns_all_twelve_with_live_gating"/>
      <evidence kind="test" ref="tests/test_console_api.py:test_create_session_rejects_unknown_villain"/>
    </requirement>

    <requirement id="R-057" priority="MUST" origin="code" source="FR-057">
      <title>Player attempts</title>
      <statement>POST /attempt with a technique outside the current candidates, or one already abandoned this stage, MUST return 400; on a finished or released run, 409. The server labels each attempt initial, retry or pivot. A stage-4 success sets batbot_pending; a lower-stage success enters the next stage. A stall (tolerance, no alternatives, 400 attempts) finishes the run and starts the finale.</statement>
      <verification>An off-stage technique gets 400; clearing stage 4 delivers the bat bot instead of finishing.</verification>
      <evidence kind="code" ref="services/console/app.py:attempt"/>
      <evidence kind="test" ref="tests/test_console_api.py:test_attempt_rejects_a_technique_not_offered_this_stage"/>
      <evidence kind="test" ref="tests/test_console_api.py:test_clearing_stage_four_delivers_the_bat_bot_instead_of_finishing"/>
    </requirement>

    <requirement id="R-058" priority="MUST" origin="code" source="FR-058">
      <title>Bat bot conversation with consent and fallback</title>
      <statement>/batbot/start MUST return 400 and create no conversation unless the body is {"acknowledged": true}, and 409 unless batbot_pending is set and no conversation exists; on success it records consent_acknowledged_at (UTC) on the session. Each /batbot/reply (user_text ≤ 2000 chars, else 422) is classified by the v1 keyword module and emits a user row and the next bot row with the same turn_number. The sequence is rapport, probe 1 always, further probes only while engaged (max 3), then reveal: 3 to 5 bot turns; reveal finishes the run as cleared. Without a key bot_text is scripted; with one Gemini runs at temperature 0.7, and a Gemini failure or empty reply MUST fall back to the scripted turn with fallback=true, never a 500.</statement>
      <verification>No body or false gives 400 with no conversation; always-engaged input ends at exactly five turns; always-refused at three; a client that always raises still completes the conversation.</verification>
      <evidence kind="code" ref="services/console/app.py:batbot_start"/>
      <evidence kind="code" ref="services/console/batbot.py:BatBotConversation.reply"/>
      <evidence kind="test" ref="tests/test_console_batbot.py:test_always_engaged_input_terminates_at_exactly_five_turns"/>
      <evidence kind="test" ref="tests/test_console_api.py"/>
    </requirement>

    <requirement id="R-059" priority="MUST" origin="code" source="FR-059">
      <title>Finale pipeline</title>
      <statement>When a console run finishes, a daemon thread MUST poll raw attack_run Parquet for the session (≤ 45 s), take a process-wide warehouse lock (≤ 120 s), run a dbt subset (timeout 60 s), check for a mart_threat_scores row, triage that console session alone into snapshot 'console' with no threshold, and publish 11 counterstrike events. Any failure gives state `failed` with a reason including dbt's stdout, a degraded script, and a logged stack trace. GET /finale/status reports the state, terminal true only on ready or failed. When an LLM call fails during console triage and the baseline stands in, the finale MUST still finish ready with reason naming the LLM failure.</statement>
      <verification>Concurrent finales never run the warehouse phases at once; a headless session is refused by console triage. Given a console session whose LLM call fails, when run_finale_pipeline runs, then the terminal FinaleResult has state='ready', prediction.source='baseline', and reason containing the LLM error.</verification>
      <evidence kind="code" ref="services/console/finale.py:run_finale_pipeline"/>
      <evidence kind="test" ref="tests/test_console_finale.py:test_concurrent_finales_never_run_the_warehouse_phases_at_once"/>
      <evidence kind="test" ref="tests/test_console_finale.py:test_finale_reports_llm_fallback_reason_on_ready"/>
      <evidence kind="test" ref="tests/test_triage_console_triage.py:test_refuses_a_headless_session"/>
      <evidence kind="test" ref="tests/test_triage_console_triage.py:test_console_triage_falls_back_to_baseline_with_llm_error"/>
    </requirement>

    <requirement id="R-060" priority="MUST" origin="code" source="FR-060">
      <title>Idempotent finish and release</title>
      <statement>POST /finish on an unfinished session MUST set the outcome to cleared if max_stage ≥ 4, else stalled, publish attack_run and start the finale once; on a finished session it only returns state. Once a finale is terminal the session's HTTP client and machine MUST be released, keeping a record so /state and /finale/status still answer.</statement>
      <verification>A played session finishes exactly once; after release, the client is closed and status still answers.</verification>
      <evidence kind="code" ref="services/console/app.py:finish"/>
      <evidence kind="code" ref="services/console/state.py:ReleasedSession"/>
      <evidence kind="test" ref="tests/test_console_api.py:test_a_played_session_reaches_a_terminal_state_and_finishes_exactly_once"/>
    </requirement>

    <requirement id="R-061" priority="MUST" origin="code" source="FR-061">
      <title>Counterstrike readout</title>
      <statement>Every readout line MUST start with "[BATCOMPUTER → LUTHOR-RELAY-07]". Only the SUSPECT line carries attributed_villain_slug and confidence, from the triage prediction. attack_id MUST appear only on the disk-structure wiper line (T1561.002) and on a system-shutdown line (T1529); line 9 MUST be that shutdown line, and the readout stays 11 lines. An empty technique list renders "NONE".</statement>
      <verification>Given a valid prediction, when build_script renders the readout, then it returns 11 [BATCOMPUTER → LUTHOR-RELAY-07]-prefixed lines, only line 2 carries attributed_villain_slug/attributed_confidence, attack_id is T1561.002 on line 8 (wiper) and T1529 on line 9 ("SYSTEM SHUTDOWN IN 00:00:05 ...") and null on all other lines, and an empty attack_ids list renders NONE.</verification>
      <evidence kind="code" ref="services/console/counterstrike.py:build_script"/>
      <evidence kind="test" ref="tests/test_console_counterstrike.py:test_build_script_reads_out_the_prediction"/>
    </requirement>

    <requirement id="R-062" priority="MUST" origin="code" source="FR-062">
      <title>Static console SPA</title>
      <statement>console/ MUST be a no-build SPA served by `make console-web` on 127.0.0.1:8091 that calls http://127.0.0.1:8090. A SIMULATION frame is present from first paint; it never requests fullscreen; it shows a blocking consent panel and sends {"acknowledged": true} before the chat opens; its reply input has maxlength 2000; it polls finale status until terminal. Opening index.html from disk is not supported.</statement>
      <verification>Covered by the end-to-end smoke (R-077) and its manual browser checklist.</verification>
      <evidence kind="code" ref="console/app.js"/>
      <evidence kind="code" ref="console/index.html"/>
      <evidence kind="doc" ref="docs/exercises.md"/>
      <evidence kind="test" ref="tests/test_e2e.py:test_e2e_scaffolding_and_browser_checklist"/>
    </requirement>

    <requirement id="R-063" priority="MUST" origin="code" source="FR-063">
      <title>Console stack overrides</title>
      <statement>`make console` MUST recreate the honeypot with SESSION_GAP_SECONDS=900 and the consumer with CONSUMER_FLUSH_INTERVAL_S=3, then start the backend on 127.0.0.1:8090.</statement>
      <verification>Given Makefile, a scaffolding pytest asserts the console target exports SESSION_GAP_SECONDS = 900 and CONSUMER_FLUSH_INTERVAL_S = 3 and recreates both honeypot and consumer.</verification>
      <evidence kind="code" ref="Makefile:60-63"/>
      <evidence kind="code" ref="services/console/__main__.py"/>
      <evidence kind="test" ref="tests/test_scaffolding.py:test_makefile_console_target_sets_stack_overrides"/>
    </requirement>

    <!-- Tooling and operations -->
    <requirement id="R-064" priority="SHOULD" origin="code" source="FR-064">
      <title>Read-only dashboard</title>
      <statement>The Streamlit app on 127.0.0.1:8501 SHOULD open the warehouse read_only for each query, retry duckdb.IOException 5 times at 0.5 s before showing "Warehouse busy", and render seven panels: funnel, efficacy, retry vs pivot (labelled ground truth), detection coverage, suspect ranking, reconstruction comparison and remediation.</statement>
      <verification>All seven panels render against the real warehouse (skipped if absent).</verification>
      <evidence kind="code" ref="dashboard/app.py:_query"/>
      <evidence kind="test" ref="tests/test_dashboard.py:test_dashboard_renders_all_seven_panels"/>
    </requirement>

    <requirement id="R-065" priority="SHOULD" origin="code" source="FR-065">
      <title>Dagster orchestration, manual by default</title>
      <statement>Dagster SHOULD define a raw_events observable asset (a sha256 digest of data/raw that is stable across processes), dbt_upstream, the triage/raw_triage_predictions asset (run_triage, limit 60), dbt_evaluation, a batcave_pipeline job, a */15 schedule and a ≥ 60 s sensor, with the schedule and sensor explicitly STOPPED by default. Pool duckdb_writer is limited to 1, and runs to 1 when DAGSTER_HOME is set.</statement>
      <verification>The same directory gives the same digest across two calls and in a subprocess.</verification>
      <evidence kind="code" ref="orchestration/definitions.py:defs"/>
      <evidence kind="code" ref="orchestration/fingerprint.py"/>
      <evidence kind="test" ref="tests/test_orchestration_fingerprint.py"/>
    </requirement>

    <requirement id="R-066" priority="SHOULD" origin="code" source="FR-066">
      <title>Sample partition regeneration</title>
      <statement>`make sample-partition` SHOULD require a warehouse and at least one part-*.parquet, delete every sample-0.parquet, pick one session per villain (priority: has chat_turn, has counterstrike, new rare high-observability technique, pathology variety, fewer rows), and copy all five kinds raw into sample-0.parquet with user_text set to null.</statement>
      <verification>The committed sample has no non-null user_text.</verification>
      <evidence kind="code" ref="services/consumer/sample_partition.py:choose_sessions"/>
      <evidence kind="test" ref="transform/tests/assert_no_user_text_in_sample.sql"/>
    </requirement>

    <requirement id="R-067" priority="SHOULD" origin="code" source="FR-067">
      <title>Landing verification</title>
      <statement>`make landing-check` SHOULD read landed Parquet and the topic without writing, and report partitions, counts reconciled against attack_runs, delivery duplicates vs Two-Face duplicates (villain-scoped), quarantine survival per category, and topic-vs-disk agreement, classifying messages with the consumer's own parser.</statement>
      <verification>Replayed and Two-Face duplicates are counted separately.</verification>
      <evidence kind="code" ref="services/consumer/landing_check.py:report"/>
      <evidence kind="test" ref="tests/test_consumer_landing_check.py:test_replayed_duplicate_and_twoface_duplicate_are_counted_separately"/>
    </requirement>

    <requirement id="R-068" priority="SHOULD" origin="code" source="FR-068">
      <title>Verification harnesses</title>
      <statement>`make pathology-check` SHOULD run a seeded corpus, list all twelve pathology counts (even when zero), and fail (exit nonzero) if any pathology count is zero or any session spans multiple runs; `make separability` SHOULD report villain effect sizes from SQL features, then its diagnostics (request count, attempts per stage, wasted-request ratio and its correlation with error ratio), the mid-stat cluster comparison and feature ablation (full roster only) and the Riddler / Two-Face signature check; its `--villains` option runs a subset and `--consume-only` re-analyzes the topic without a new corpus; `make feature-crosscheck` SHOULD compare harness features with the dbt features in the warehouse.</statement>
      <verification>Given synthetic raw topic/run fixtures, test_simulator_pathology_check.py verifies all twelve pathology counts and confirms report() prints 0 (&lt;-- ABSENT) and returns False when any one of the twelve is missing; test_simulator_separability.py verifies separability scoping; each target runs against the live stack.</verification>
      <evidence kind="code" ref="services/simulator/pathology_check.py"/>
      <evidence kind="code" ref="services/simulator/separability.py"/>
      <evidence kind="code" ref="services/simulator/feature_crosscheck.py"/>
      <evidence kind="test" ref="tests/test_simulator_pathology_check.py"/>
      <evidence kind="test" ref="tests/test_simulator_separability.py"/>
    </requirement>

    <requirement id="R-069" priority="MUST" origin="code" source="FR-069">
      <title>Local stack bring-up</title>
      <statement>`make dev-up` MUST build and start Redpanda, Redpanda Console, the honeypot and the consumer with every published port bound to 127.0.0.1, wait for health, create attack.events with 3 partitions and replication factor 1, and set 24 h retention. `make dev-reset` MUST delete generated raw files except sample-*, plus the quarantine and the warehouse.</statement>
      <verification>The Makefile creates the topic with three partitions; compose pins image tags.</verification>
      <evidence kind="code" ref="Makefile:9-23"/>
      <evidence kind="code" ref="docker-compose.yml"/>
      <evidence kind="test" ref="tests/test_scaffolding.py:test_makefile_creates_topic_with_three_partitions"/>
    </requirement>

    <requirement id="R-070" priority="MUST" origin="code" source="FR-070">
      <title>Transform target</title>
      <statement>`make transform` MUST create raw_triage_predictions if missing, then run `dbt deps` and `dbt build` (seeds, models and tests in dependency order, so a failing test stops its downstream models). Every doc describing the target MUST say so.</statement>
      <verification>The Makefile runs ensure_table, dbt deps, dbt build; no doc says `dbt run &amp;&amp; dbt test` for this target (doc fix in R-079).</verification>
      <evidence kind="code" ref="Makefile:114-117"/>
    </requirement>

    <requirement id="R-071" priority="MUST" origin="code" source="FR-071">
      <title>CI pipeline</title>
      <statement>On push, pull request or dispatch, CI MUST run ruff check and format --check, pytest, dbt deps and compile, sqlfluff lint, the raw_triage_predictions setup, dbt build on the committed sample, and a step named assert_no_ground_truth_leakage.</statement>
      <verification>The workflow file contains each listed step.</verification>
      <evidence kind="code" ref=".github/workflows/batcave-ids.yml"/>
    </requirement>

    <requirement id="R-072" priority="SHOULD" origin="code" source="FR-072">
      <title>Source freshness</title>
      <statement>The landed sources SHOULD declare freshness on received_at, warn after 1 hour and error after 6, checked by `make freshness` (dbt source freshness) and kept out of `make test`.</statement>
      <verification>sources.yml declares warn_after 1 h and error_after 6 h; `make freshness` runs dbt source freshness.</verification>
      <evidence kind="code" ref="transform/models/staging/sources.yml:18-20"/>
      <evidence kind="code" ref="Makefile (freshness)"/>
    </requirement>

    <requirement id="R-073" priority="MUST" origin="code" source="FR-073">
      <title>Reconstruction metrics computed from stored predictions</title>
      <statement>Calibration, tactic-level recall, stage reconstruction and the named-but-never-attempted rate MUST be computed from stored predictions with no new model calls, each with n per source, reporting "n/a" where the baseline has no such field.</statement>
      <verification>Fixture tests cover each metric, including the baseline's empty tactics and null stage.</verification>
      <evidence kind="code" ref="transform/models/marts/fct_tactic_evaluations.sql"/>
      <evidence kind="test" ref="tests/test_eval_reconstruction.py"/>
    </requirement>

    <requirement id="R-074" priority="MUST" origin="code" source="FR-074">
      <title>Villain roster</title>
      <statement>The roster MUST be the 12-row transform/seeds/villains.csv, a subset of the akabab superhero dataset credited in the README; data/villains/ holds only .gitkeep.</statement>
      <verification>The twelve-villain assertion passes; the README credits akabab for the seed.</verification>
      <evidence kind="code" ref="transform/seeds/villains.csv"/>
      <evidence kind="test" ref="transform/tests/assert_twelve_villains_seeded.sql"/>
    </requirement>

    <requirement id="R-075" priority="MUST" origin="code" source="FR-075">
      <title>Server-side consent gate</title>
      <statement>The backend MUST NOT open the bat bot chat without an explicit acknowledgment (see R-058).</statement>
      <verification>POST /batbot/start without {"acknowledged": true} returns 400 and leaves session.batbot unset.</verification>
      <evidence kind="code" ref="services/console/app.py:BatBotStartRequest"/>
      <evidence kind="test" ref="tests/test_console_api.py"/>
    </requirement>

    <!-- New from reconciliation -->
    <requirement id="R-076" priority="MUST" origin="code" source="reconciliation:DEC-2">
      <title>Live-session cap never drops a run silently</title>
      <statement>The console MUST hold at most 20 live sessions, evicting finished sessions first, then the oldest idle one. Before evicting an unfinished session it MUST finish it with run_outcome stalled and publish its attack_run (no finale), log the eviction, and keep a released record so /state and /finale/status answer from it instead of 404.</statement>
      <verification>Given MAX_LIVE_SESSIONS unfinished sessions (including an idle batbot_pending session), when one more session is created, then the longest-idle unfinished session is marked finished=True and run_outcome='stalled', one attack_run event with run_outcome='stalled' is published to Kafka without starting a finale, a warning is logged, its HTTP client is closed, and GET /api/session/{id}/state returns 200 with the final stalled payload (precedence over R-019's max_stage_reached >= 4 rule for evicted unfinished sessions).</verification>
      <evidence kind="code" ref="services/console/state.py:SessionRegistry._enforce_cap"/>
      <evidence kind="code" ref="services/simulator/machine.py:StageMachine.finish"/>
      <evidence kind="test" ref="tests/test_console_api.py:test_live_sessions_are_capped_finished_ones_going_first"/>
      <evidence kind="test" ref="tests/test_console_api.py:test_evicting_batbot_pending_session_finishes_as_stalled"/>
    </requirement>

    <requirement id="R-077" priority="MUST" origin="code" source="reconciliation:DEC-3">
      <title>End-to-end smoke including the web console</title>
      <statement>`make e2e` MUST, from a fresh clone with only Docker and Python: bring the stack up (`make dev-up`), run `make attack-all`, `make transform`, `make triage-eval-sample` without a key and `make eval` (exit 0); then start the console stack, check that :8091 serves index.html, and drive the console API through a full run (session, attempts until finished or stage 4 cleared; if cleared, consent, bat bot replies to reveal) until /finale/status is terminal with state ready. It MUST report which path (stall or bat bot) the run took. docs/exercises.md MUST hold a manual browser checklist: SIMULATION frame always visible, no fullscreen, consent panel blocks the chat.</statement>
      <verification>Given a fresh stack with Docker and Python, make e2e runs the zero-key headless pipeline (dev-up, attack-all, transform, triage-eval-sample, eval), starts :8090 and :8091, checks :8091 serves index.html, drives a full console run to terminal finale ready, prints the path (stall or bat bot) and finale state, and exits 0; tests/test_e2e.py verifies both console paths, finale-failure error handling, Makefile e2e target, SPA safety invariants, and the docs/exercises.md manual browser checklist.</verification>
      <evidence kind="code" ref="Makefile"/>
      <evidence kind="code" ref="services/e2e.py"/>
      <evidence kind="doc" ref="docs/06-implementation-plan.md:Phase 7 checkpoint"/>
      <evidence kind="doc" ref="docs/exercises.md"/>
      <evidence kind="test" ref="tests/test_e2e.py"/>
    </requirement>

    <requirement id="R-078" priority="MUST" origin="code" source="reconciliation:DEC-9">
      <title>README images exist</title>
      <statement>Every image the README embeds MUST exist in the repository. docs/images/dagster-lineage.png and docs/images/redpanda-lag.png MUST be captured from a live run (the R-077 run).</statement>
      <verification>Given README.md, when the image-existence pytest scans all markdown image links, then every referenced relative path (including docs/images/detection-coverage.svg, docs/images/dagster-lineage.png, and docs/images/redpanda-lag.png) exists as a non-empty committed file.</verification>
      <evidence kind="doc" ref="README.md:331,342"/>
      <evidence kind="test" ref="tests/test_scaffolding.py:test_readme_images_exist"/>
    </requirement>

    <requirement id="R-079" priority="MUST" origin="code" source="reconciliation:DEC-1,DEC-7,DEC-8">
      <title>The docs match the code</title>
      <statement>The docs MUST describe the code as built: `make transform` runs dbt build (docs/05-local-environment.md, CLAUDE.md commands); session identity travels only in the batcave_sid cookie, with no X-Session-Id header (docs/07 wire formats, CLAUDE.md Phase 2 notes); all 23 techniques are reachable and deploy_batbot's evidence exclusion is permanent because chat turns come from any stage-4 clear (docs/07, docs/02 coverage note); the macros are is_valid_json, raw_events, attack_patterns and empty_event_relation with entropy inline (docs/02 portability note, docs/03 pathology 5); the bat bot lives in services/console/ and k8s-data-platform/ holds only HANDOFF.md (CLAUDE.md layout); the finale wiper maps to T1561.002 and the shutdown line to T1529 (docs/07, docs/08).</statement>
      <verification>A grep of docs/ and CLAUDE.md finds none of: "dbt run &amp;&amp; dbt test" for transform, an X-Session-Id response header, "never attempted" for deploy_batbot, "19 of 23", "lifts in Track B", parse_json_safe, T1561.001, a services/batbot/ directory.</verification>
      <evidence kind="doc" ref="docs/KICKOFF/SPEC.audit.md:discrepancies"/>
    </requirement>

  </requirements>

  <data_contracts>
    <contract id="DC-01" external="false">
      Kafka topic attack.events (3 partitions, replication 1, retention 86400000 ms). Value: UTF-8 JSON. Envelope: event_id uuid, event_kind ∈ {request, attempt, chat_turn, counterstrike, attack_run}, run_id?, session_id, received_at ISO-8601, client_ts?, schema_version "v1" (v2 under drift, plus tls_fingerprint). Key: session_id for request, attempt, chat_turn and counterstrike; run_id for attack_run; null under the unkeyed pathology. request: source_ip, user_agent, http_method, path, query_string, path_tier, request_body (first 65536 bytes), body_bytes (full size; above 65536 means the body was cut), status_returned, response_time_ms, headers JSON string, attempt_id. attempt: attempt_id, stage, technique_id, attack_id, attempt_seq, technique_attempt_seq, decision, parameters, computed_probability, roll, outcome, noise_generated, stage_entered_at, attempt_at. attack_run: villain_slug, started_at, ended_at, duration_s, requests_sent, attempts_made, max_stage_reached, run_outcome, pathologies_enabled[], timing_compression_factor, session_source. chat_turn: turn_number, speaker, objective, bot_text, user_text, extracted_intent_flags[], refused, latency_ms, input_tokens, output_tokens, fallback (bool on bot rows, null on user rows). counterstrike: sequence, readout_line, attributed_villain_slug, attributed_confidence, attack_id. Producers: acks=all, idempotence off.
      <evidence kind="code" ref="services/common/envelope.py:EventEnvelope"/>
      <evidence kind="code" ref="services/console/batbot.py:ChatTurnEvent"/>
    </contract>
    <contract id="DC-02" external="true">
      Honeypot HTTP on 127.0.0.1:8000. Routes per R-002; any method token accepted (h11). GET /healthz returns {"status":"ok"}. JSON canned bodies. Cookie batcave_sid (UUID, httponly, samesite strict). Request headers: X-Forwarded-For (trusted only with the flag), X-Client-Ts, X-Sim-Delay-Ms (clamped 0-5000), X-Attempt-Id, X-Run-Id, X-Sim-Pathology (comma-separated). Bodies kept to 65536 bytes. OpenAPI and docs routes disabled.
      <evidence kind="code" ref="services/honeypot/app.py:app"/>
    </contract>
    <contract id="DC-03" external="false">
      Landing zone: data/raw/&lt;event_kind&gt;/dt=YYYY-MM-DD/hour=HH/part-&lt;uuid&gt;.parquet (snappy). Declared Arrow types per kind; microsecond UTC timestamps; drift fields as strings. Consumer columns kafka_partition int32, kafka_offset int64, landed_at. No retention: files accumulate until `make dev-reset`. Read by dbt with union_by_name and hive_types {dt: DATE, hour: VARCHAR}.
      <evidence kind="code" ref="services/consumer/schemas.py:KIND_FIELDS"/>
    </contract>
    <contract id="DC-04" external="false">
      Quarantine files: data/quarantine/{undeserializable,invalid_fields}/partition=P-offset=O.json, a JSON object {kafka_partition, kafka_offset, landed_at, kafka_key, error, raw_b64}. Flat; overwritten on replay.
      <evidence kind="code" ref="services/consumer/writer.py:write_quarantine"/>
    </contract>
    <contract id="DC-05" external="true">
      Committed sample partition: data/raw/&lt;kind&gt;/dt=/hour=/sample-0.parquet for 5 kinds, whole sessions (one per villain), pathologies intact, chat_turn.user_text null, bot_text not redacted. Tracked through a .gitignore negation; CI's dbt build runs against it. Built before chat_turn.fallback existed; staging declares the column for it.
      <evidence kind="code" ref="services/consumer/sample_partition.py:write_sample"/>
    </contract>
    <contract id="DC-06" external="false">
      Table raw_triage_predictions in data/warehouse.duckdb, dbt source triage. Columns: order_id PK "snapshot_id:session_id:source", snapshot_id, session_id, run_id, source llm|baseline, prompt_version, model_name, issued_at, threat_level, suspected_villain, alternate_suspects JSON, suspected_archetype, confidence, identified_techniques JSON [{attack_id, confidence, evidence}], identified_tactics JSON, reconstructed_stage_reached, reasoning, in_person_intervention_required, recommended_countermeasures JSON, attack_pattern_summary, parse_failed, hallucinated_villain, hallucinated_technique_count, latency_ms, input_tokens, output_tokens. Snapshot ids: "&lt;UTC %Y%m%dT%H%M%SZ&gt;-&lt;kind&gt;" per triage run, 'console' for finale orders, 'legacy' for pre-snapshot rows. Baseline rows use prompt_version 'rule-based-v1' and model_name 'nearest-centroid+keyword'.
      <evidence kind="code" ref="services/triage/store.py:_SCHEMA"/>
    </contract>
    <contract id="DC-07" external="true">
      Gemini response schema TriageOutput: threat_level enum low|moderate|high|critical; suspected_villain str; alternate_suspects [str]; suspected_archetype enum of 5; confidence float; identified_techniques [{attack_id str, confidence float, evidence str}]; identified_tactics [str]; reconstructed_stage_reached int; reasoning str; in_person_intervention_required bool; recommended_countermeasures [str]; attack_pattern_summary str. Request body: the JSON context of R-051 (v2 adds http_method_distribution).
      <evidence kind="code" ref="services/triage/llm.py:TriageOutput"/>
    </contract>
    <contract id="DC-08" external="true">
      Console backend HTTP on 127.0.0.1:8090. CORS origins http://127.0.0.1:8091 and http://localhost:8091 only (no null origin), methods GET and POST, header Content-Type; Host must be 127.0.0.1 or localhost. GET /api/villains; POST /api/session {villain_slug}; GET /api/session/{id}/state (includes consent_acknowledged_at); POST /api/session/{id}/attempt {technique_id, parameters}; POST /api/session/{id}/batbot/start {acknowledged: true}; POST /api/session/{id}/batbot/reply {user_text ≤ 2000}; POST /api/session/{id}/finish; GET /api/session/{id}/finale/status → {state, reason, terminal, prediction, lines}; GET /healthz. Errors: 400, 404, 409, 422.
      <evidence kind="code" ref="services/console/app.py"/>
    </contract>
    <contract id="DC-09" external="false">
      Seed CSVs: villains (slug, name, archetype, six stats; 12 rows); techniques (23 rows: ids, ATT&amp;CK id, name, tactic, stage, display_name, min_int/power/strength, base rate, six weights, noise_level, retry_penalty, observability, detection_signature, produces_traffic); stages (0-4); mitigations (attack_id, mitigation_id, mitigation_name; blank = none). The simulator reads them directly.
      <evidence kind="code" ref="services/simulator/catalog.py:load_techniques"/>
    </contract>
    <contract id="DC-10" external="false">
      Warehouse relations read by Python: int_session_features_observed (FEATURE_COLUMNS), mart_threat_scores, fct_attack_events, fct_botchat_turns, fct_attack_runs, dim_villains, dim_techniques, int_eval_snapshot and the evaluation marts. The dashboard reads the marts of R-064. Tables are fully rebuilt on each dbt run.
      <evidence kind="code" ref="services/triage/context.py:build_session_context"/>
    </contract>
    <contract id="DC-11" external="false">
      pathologies.yml: map token → {enabled bool, rate float | per_run true}. Loaded tokens are recorded in attack_run.pathologies_enabled.
      <evidence kind="code" ref="services/simulator/pathologies.py:PathologyConfig.load"/>
    </contract>
    <contract id="DC-12" external="true">
      Environment configuration: GEMINI_API_KEY, TRIAGE_MODEL, TRIAGE_TIMEOUT_S, KAFKA_BOOTSTRAP_SERVERS (default 127.0.0.1:9092), KAFKA_TOPIC, SESSION_GAP_SECONDS, HONEYPOT_TRUST_FORWARDED_FOR, HONEYPOT_DISABLE_KAFKA, HONEYPOT_BASE_URL (default http://127.0.0.1:8000), CONSUMER_GROUP, CONSUMER_FLUSH_MAX_MESSAGES, CONSUMER_FLUSH_INTERVAL_S, CONSUMER_DEBUG_PRE_COMMIT_DELAY_S, DATA_ROOT, LOG_LEVEL, DAGSTER_HOME.
      <evidence kind="code" ref=".env.example"/>
    </contract>
  </data_contracts>

  <non_goals>
    <non_goal>Track C (k8s-data-platform, GKE, Airflow). Its spec is k8s-data-platform/HANDOFF.md.</non_goal>
    <non_goal>Structured (JSON) logging. Logs stay plain text; the counts that matter go to tables (reconciliation, quarantine, finale reason).</non_goal>
    <non_goal>The honeypot proxying, forwarding or executing anything from a request.</non_goal>
    <non_goal>Any cloud account, trial credential or expiring service in Tracks A and B.</non_goal>
    <non_goal>A schema registry or a Dagster DuckDB resource.</non_goal>
  </non_goals>

  <later>
    <item>Browser automation (for example Playwright) for the console SPA, replacing the manual checklist of R-077.</item>
    <item>Measuring prompt v2 with `make triage-eval-sample` and a key; published LLM figures are v1's.</item>
    <item>Regenerating the corpus and the sample partition so Joker's absurd methods beyond PROPFIND appear.</item>
  </later>

  <constraints>
    <constraint basis="observed" area="environment">Python ≥ 3.11 managed with uv; services run in python:3.11-slim containers with uv 0.12.13.</constraint>
    <constraint basis="observed" area="environment">Pinned images: redpandadata/redpanda:v26.2.2 (dev-container mode, smp 1) and redpandadata/console:v3.11.0.</constraint>
    <constraint basis="observed" area="environment">Every port is bound to 127.0.0.1: 9092, 9644, 8080, 8000 (compose); 8090, 8091, 8501 (host processes); Dagster on 3000. The schema-registry port is no longer published.</constraint>
    <constraint basis="observed" area="technical">Single-file DuckDB warehouse. Concurrency control: Dagster runs and pool limited to 1; the console finale uses a process-local lock; the dashboard retries.</constraint>
    <constraint basis="observed" area="technical">Topic attack.events has 3 partitions, replication factor 1 and 86400000 ms retention.</constraint>
    <constraint basis="observed" area="technical">Timeouts: honeypot client 10 s; X-Sim-Delay-Ms ≤ 5000 ms; Gemini 30 s with 1 retry; finale ingest 45 s, dbt 60 s, lock 120 s; dashboard 5 × 0.5 s.</constraint>
    <constraint basis="observed" area="technical">Volume bounds: 400 attempts per run; flush at 5000 messages or 30 s; 60 sessions per triage call by default; 40 paths and 5 bodies × 200 chars in the LLM context; request bodies kept to 65536 bytes; user_text ≤ 2000 chars; 20 live console sessions.</constraint>
    <constraint basis="observed" area="technical">dbt and sqlfluff run from transform/ because profile and data_root paths are relative (../data).</constraint>
    <constraint basis="observed" area="technical">The dbt session timezone is UTC; partitions are UTC.</constraint>
    <constraint basis="observed" area="environment">CI runs on ubuntu-latest in the mirror repository; local development targets Windows.</constraint>
    <constraint basis="observed" area="technical">Synthetic attacker IPs are restricted to 192.0.2.0/24.</constraint>
    <constraint basis="observed" area="working">Secrets come only from the environment; .env and secret file shapes are gitignored; .env.example has an empty key.</constraint>
    <constraint basis="observed" area="technical">Lint: ruff with line length 100 and rules E, F, I, UP; sqlfluff duckdb dialect with the dbt templater, RF04 excluded.</constraint>
    <constraint basis="observed" area="working">prompts v1 is frozen: tests/fixtures/system_prompt_v1.txt is never regenerated to make a v1 edit pass.</constraint>
  </constraints>

  <assumptions_and_debt>
    <debt severity="low" area="concurrency" status="accepted">The finale lock is per process; a dashboard query or a manual `make transform` can still collide with a finale's dbt run. docs/05 says not to run them during a finale.<evidence kind="code" ref="services/console/finale.py:73"/></debt>
    <debt severity="low" area="io" status="accepted">SQL is built with f-strings from internal values only (session ids, table names).<evidence kind="code" ref="services/consumer/sample_partition.py"/></debt>
    <debt severity="low" area="schema">The committed sample and the corpus predate the h11 parser and the chat_turn fallback field: Joker shows only PROPFIND, and old chat_turn files lack fallback (staging declares it).<evidence kind="doc" ref="CLAUDE.md:CURRENT POSITION"/></debt>
    <assumption>Prompt v2 is current and unmeasured; published LLM figures belong to v1.</assumption>
    <assumption>CLAUDE.md is gitignored; corrections to it keep the local working context true but do not reach the public mirror.</assumption>
  </assumptions_and_debt>

  <open_questions/>

  <components>
    <component class="required" requirement="R-001" ref="services/honeypot/app.py:_handle_request">Request logging, event build, body cap and pathology application</component>
    <component class="required" requirement="R-002" ref="services/honeypot/routes.py:match_route">Route table</component>
    <component class="required" requirement="R-003" ref="services/honeypot/session.py:SessionTracker">Cookie sessions with gap and eviction</component>
    <component class="required" requirement="R-001" ref="services/common/envelope.py:EventEnvelope">Shared event model</component>
    <component class="incidental" requirement="R-001" ref="services/honeypot/app.py:_NullProducer">Test seam enabled by HONEYPOT_DISABLE_KAFKA</component>
    <component class="required" requirement="R-013" ref="services/simulator/machine.py:StageMachine">Resumable stage machine shared by the autopilot and the console</component>
    <component class="required" requirement="R-014" ref="services/simulator/session.py:run_scripted_session">Headless autopilot loop plus grind</component>
    <component class="required" requirement="R-010" ref="services/simulator/catalog.py:gated_techniques">Seed loaders and gating</component>
    <component class="required" requirement="R-011" ref="services/simulator/probability.py:resolve_attempt">Probability, noise and detection</component>
    <component class="required" requirement="R-015" ref="services/simulator/behavior.py:BehaviorProfile">Stat-derived behavior</component>
    <component class="required" requirement="R-016" ref="services/simulator/signatures.py:signature_for">Per-villain request transforms</component>
    <component class="required" requirement="R-017" ref="services/simulator/identity.py:RunIdentity">Synthetic IP and UA identity</component>
    <component class="required" requirement="R-018" ref="services/simulator/traffic.py:send_requests">Technique → HTTP specs and sender</component>
    <component class="required" requirement="R-020" ref="services/simulator/pathologies.py:PathologyInjector">Per-request and per-run pathology decisions</component>
    <component class="required" requirement="R-009" ref="services/simulator/__main__.py:main">Attack CLI</component>
    <component class="required" requirement="R-068" ref="services/simulator/separability.py">Separability harness</component>
    <component class="required" requirement="R-068" ref="services/simulator/pathology_check.py">Pathology presence harness</component>
    <component class="required" requirement="R-068" ref="services/simulator/feature_crosscheck.py">Harness-vs-dbt feature diff</component>
    <component class="required" requirement="R-022" ref="services/consumer/consumer.py:LandingConsumer">Poll, parse, buffer, flush, quarantine, commit</component>
    <component class="required" requirement="R-023" ref="services/consumer/writer.py">Parquet and quarantine writers, row-level split on conversion failure</component>
    <component class="required" requirement="R-026" ref="services/consumer/schemas.py:landed_schema">Declared per-kind Arrow schema</component>
    <component class="incidental" requirement="R-022" ref="services/consumer/consumer.py:debug_pre_commit_delay_s">Debug delay for the restart exercise (default 0)</component>
    <component class="required" requirement="R-067" ref="services/consumer/landing_check.py:report">Landing verification</component>
    <component class="required" requirement="R-066" ref="services/consumer/sample_partition.py">Sample regeneration with user_text redaction</component>
    <component class="required" requirement="R-042" ref="transform/macros/raw_events.sql">Tolerant lakehouse reader</component>
    <component class="required" requirement="R-042" ref="transform/macros/empty_event_relation.sql">Typed empty relations</component>
    <component class="required" requirement="R-030" ref="transform/macros/is_valid_json.sql">JSON-shaped validity check</component>
    <component class="required" requirement="R-035" ref="transform/macros/attack_patterns.sql:is_traversal_pattern">Traversal and injection matchers</component>
    <component class="speculative" requirement="R-035" ref="transform/macros/attack_patterns.sql:union select, or 1=1, script">Injection patterns no catalog technique emits; kept by decision so a future technique is detected</component>
    <component class="required" requirement="R-028" ref="transform/models/staging/stg_attack_events_typed.sql">Ephemeral dedupe, typing, clamp and quarantine; only holder of attempt_id</component>
    <component class="required" requirement="R-040" ref="transform/models/staging/stg_attack_events.sql">Observed request stream without attempt_id or headers</component>
    <component class="required" requirement="R-028" ref="transform/models/staging/stg_attack_attempts.sql">Ground-truth attempts</component>
    <component class="required" requirement="R-028" ref="transform/models/staging/stg_attack_runs.sql">Ground-truth runs</component>
    <component class="required" requirement="R-036" ref="transform/models/staging/stg_botchat_turns.sql">Chat turns (only model holding user_text), fallback declared</component>
    <component class="required" requirement="R-061" ref="transform/models/staging/stg_counterstrike_events.sql">Counterstrike events</component>
    <component class="required" requirement="R-044" ref="transform/models/staging/stg_mitigations.sql">Mitigation reference</component>
    <component class="required" requirement="R-033" ref="transform/models/intermediate/int_session_events.sql">Per-request windows</component>
    <component class="required" requirement="R-033" ref="transform/models/intermediate/int_session_features_observed.sql">Triage feature vector</component>
    <component class="required" requirement="R-037" ref="transform/models/intermediate/int_session_features_truth.sql">Truth features</component>
    <component class="required" requirement="R-037" ref="transform/models/intermediate/int_stage_progression.sql">Stage progression</component>
    <component class="required" requirement="R-044" ref="transform/models/intermediate/int_request_attempt_link.sql">event_id → attempt_id link</component>
    <component class="required" requirement="R-038" ref="transform/models/marts/mart_threat_scores.sql">Threat score</component>
    <component class="required" requirement="R-045" ref="transform/models/marts/fct_intervention_orders.sql">Orders with snapshot_id and resolved names, joined to threat score</component>
    <component class="required" requirement="R-045" ref="transform/models/marts/int_eval_snapshot.sql">The one evaluated snapshot</component>
    <component class="required" requirement="R-045" ref="transform/models/marts/fct_triage_evaluations.sql">Attribution and stage scoring</component>
    <component class="required" requirement="R-045" ref="transform/models/marts/fct_technique_evaluations.sql">Technique scoring</component>
    <component class="required" requirement="R-073" ref="transform/models/marts/fct_tactic_evaluations.sql">Tactic scoring</component>
    <component class="required" requirement="R-045" ref="transform/models/marts/mart_detection_coverage.sql">Recall by tier</component>
    <component class="required" requirement="R-043" ref="transform/models/marts/mart_reconciliation.sql">Reconciliation counts</component>
    <component class="required" requirement="R-044" ref="transform/models/marts/mart_detection_correlation.sql">Evidence per technique</component>
    <component class="required" requirement="R-037" ref="transform/models/marts/fct_stage_progression.sql">Stage fact with stage dimension</component>
    <component class="required" requirement="R-044" ref="transform/models/marts/mart_killchain_funnel.sql">Funnel</component>
    <component class="required" requirement="R-044" ref="transform/models/marts/mart_technique_efficacy.sql">Efficacy</component>
    <component class="required" requirement="R-044" ref="transform/models/marts/mart_remediation.sql">Remediation</component>
    <component class="required" requirement="R-029" ref="transform/models/marts/fct_quarantined_events.sql">Quarantine fact</component>
    <component class="required" requirement="R-041" ref="transform/tests/*.sql">17 singular data tests</component>
    <component class="required" requirement="R-039" ref="tests/test_no_ground_truth_leakage.py:find_leaks">Manifest lineage checker</component>
    <component class="required" requirement="R-051" ref="services/triage/context.py:build_session_context">LLM context assembly</component>
    <component class="required" requirement="R-049" ref="services/triage/baseline.py">Baseline classifier</component>
    <component class="required" requirement="R-049" ref="services/triage/reference.py">Reference profile builder (make baseline-reference)</component>
    <component class="required" requirement="R-049" ref="services/triage/reference_profiles.json">Committed reference profiles</component>
    <component class="required" requirement="R-052" ref="services/triage/llm.py:triage_session">Gemini call, parse, repair, validate</component>
    <component class="required" requirement="R-054" ref="services/triage/prompt.py:build_system_prompt">Prompt rendering</component>
    <component class="required" requirement="R-054" ref="services/triage/prompts/v1, services/triage/prompts/v2">Versioned templates and signature notes</component>
    <component class="required" requirement="R-048" ref="services/triage/store.py">Prediction table writer with snapshots</component>
    <component class="required" requirement="R-047" ref="services/triage/__main__.py:main">Triage, eval and coverage CLI</component>
    <component class="required" requirement="R-059" ref="services/triage/console_triage.py:triage_console_session">Threshold bypass for one console session</component>
    <component class="required" requirement="R-056" ref="services/console/app.py">Console HTTP API</component>
    <component class="required" requirement="R-056" ref="services/console/state.py:SessionRegistry">Session registry, cap, release and finale spawner</component>
    <component class="required" requirement="R-058" ref="services/console/batbot.py:BatBotConversation">Bat bot engine, keyword extractor, scripted fallback</component>
    <component class="required" requirement="R-059" ref="services/console/finale.py:run_finale_pipeline">Background finale</component>
    <component class="required" requirement="R-061" ref="services/console/counterstrike.py:build_script">Readout and emitter</component>
    <component class="required" requirement="R-062" ref="console/app.js">Static SPA</component>
    <component class="required" requirement="R-064" ref="dashboard/app.py">Streamlit dashboard</component>
    <component class="required" requirement="R-065" ref="orchestration/definitions.py:defs">Dagster assets, job, schedule and sensor</component>
    <component class="required" requirement="R-065" ref="orchestration/fingerprint.py">Stable sha256 landing-zone digest</component>
    <component class="required" requirement="R-065" ref="orchestration/dagster_home/dagster.yaml">Queued coordinator with a concurrency of 1</component>
    <component class="incidental" requirement="R-045" ref="docs/images/generate_coverage_chart.py">SVG chart generator for the README</component>
    <component class="required" requirement="R-069" ref="docker-compose.yml">Pinned local stack, loopback ports</component>
    <component class="required" requirement="R-071" ref=".github/workflows/batcave-ids.yml">CI workflow</component>
    <component class="required" requirement="R-077" ref="services/e2e.py">End-to-end smoke runner (make e2e)</component>
  </components>

  <decisions>
    <!-- Reconciliation, 2026-12-14 -->
    <decision id="DEC-1" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="R-070, R-079, FR-070, X-17">`make transform` is ensure_table + dbt deps + dbt build; docs/05 and CLAUDE.md are corrected.</decision>
    <decision id="DEC-2" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST, amended" refs="R-076">The 20-session cap stays; evicting an unfinished session first finishes it as stalled and publishes its attack_run.</decision>
    <decision id="DEC-3" bucket="MISSING_IN_CODE" choice="BUILD NOW" refs="R-077, R-062">`make e2e` smoke over the pipeline and the console API, plus a manual browser checklist; browser automation moved to later.</decision>
    <decision id="DEC-4" bucket="MISSING_IN_CODE" choice="BUILD NOW (tests); OUT (structured logging)" refs="R-005, R-043, R-044, R-063, FR-005, FR-043, FR-044, FR-063">Missing tests are built for T2; structured logging is a non-goal, with the reason recorded.</decision>
    <decision id="DEC-5" bucket="UNDOCUMENTED_IN_CODE" choice="DELETE SIMULATOR_TOKENS and the 6 .gitkeep files; keep the injection patterns" refs="R-035">Dead code removed; speculative injection patterns kept so a future technique is detected.</decision>
    <decision id="DEC-6" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP; SHOULD for R-064, R-065, R-066, R-067, R-068, R-072; MUST for the rest" refs="R-001..R-075, FR-001..FR-075">The code as it stands is the requirements; tooling is SHOULD.</decision>
    <decision id="DEC-7" bucket="DIRECT_CONFLICT" choice="KEEP CODE, correct the docs" refs="R-079, X-03, X-04, X-05, X-15, X-24">Docs updated to match the cookie session, full reachability, the permanent deploy_batbot exclusion, the real macro names and the real layout.</decision>
    <decision id="DEC-8" bucket="DIRECT_CONFLICT" choice="CUSTOM" refs="R-061, R-079, X-21">Line 9 becomes a shutdown line carrying T1529; docs list only T1561.002 for the wiper.</decision>
    <decision id="DEC-9" bucket="MISSING_IN_CODE" choice="BUILD NOW" refs="R-078, X-20">Capture the Dagster lineage and Redpanda lag screenshots during the end-to-end run.</decision>
    <!-- Audit decisions of 2026-12-12, already implemented -->
    <decision id="DEC-10" bucket="DIRECT_CONFLICT" choice="Drop the feature from the context and the prompt" refs="R-031, FR-031, X-08">Implemented in 467312f.</decision>
    <decision id="DEC-11" bucket="DIRECT_CONFLICT" choice="Fixed reference corpus, separate from evaluated sessions, no console sessions" refs="R-049, FR-049, X-13">Implemented in 07fbc38, 467312f.</decision>
    <decision id="DEC-12" bucket="DIRECT_CONFLICT" choice="Strip headers only; run_id stays" refs="R-040, FR-040, X-09, X-23">Implemented in 467312f; the column guard now finds models by tag.</decision>
    <decision id="DEC-13" bucket="DIRECT_CONFLICT" choice="Clamp in stg_attack_events_typed" refs="R-032, FR-032, X-07">Implemented in 467312f.</decision>
    <decision id="DEC-14" bucket="DIRECT_CONFLICT" choice="Bind port 8000 to 127.0.0.1" refs="R-005, FR-005, X-01">Implemented in 467312f; every other port followed.</decision>
    <decision id="DEC-15" bucket="DIRECT_CONFLICT" choice="Rewrite the docs and the prompt notes (new prompt version)" refs="R-016, R-054, FR-016, X-06, X-25">Implemented as prompt v2 (f93ef2c, c85fc7c).</decision>
    <decision id="DEC-16" bucket="DIRECT_CONFLICT" choice="Code is authoritative; update docs/07" refs="R-012, FR-012, X-02">Implemented in abfdcbb.</decision>
    <decision id="DEC-17" bucket="DIRECT_CONFLICT" choice="Limit 60 with re-triage, as now" refs="R-047, FR-047, X-10">Docs corrected in 7fc6b45.</decision>
    <decision id="DEC-18" bucket="MISSING_IN_CODE" choice="Build the missing evaluation metrics" refs="R-055, R-073, FR-055, FR-073, X-11">Implemented in 38b69ce.</decision>
    <decision id="DEC-19" bucket="UNDOCUMENTED_IN_CODE" choice="A snapshot column on each row" refs="R-048, FR-048">Implemented in a9eebcd.</decision>
    <decision id="DEC-20" bucket="MISSING_IN_CODE" choice="Require an acknowledgment field on /batbot/start" refs="R-058, R-075, FR-075, X-22">Implemented in 1c53b24.</decision>
    <decision id="DEC-21" bucket="UNDOCUMENTED_IN_CODE" choice="Keep the pathology injector on for console sessions" refs="R-056, FR-056">Pinned by test in 1c53b24.</decision>
    <decision id="DEC-22" bucket="UNDOCUMENTED_IN_CODE" choice="Leave the schedule and sensor manual" refs="R-065, FR-065">Explicit STOPPED defaults in ad5e467.</decision>
    <decision id="DEC-23" bucket="UNDOCUMENTED_IN_CODE" choice="Quarantine invalid messages and validate event_kind" refs="R-024, FR-022">Implemented in 467312f and 6551b40 (unknown kinds, type mismatches, tombstones, the event_kind path-traversal debt and the poison-batch debt).</decision>
    <decision id="DEC-24" bucket="DIRECT_CONFLICT" choice="Normalize missing prefixes; output schema stays open" refs="R-053, FR-053, X-12">Implemented in 467312f. Alternates are not flagged: an invented alternate can never match truth, so it cannot inflate top-3.</decision>
    <decision id="DEC-25" bucket="UNDOCUMENTED_IN_CODE" choice="Out of scope" refs="Track C">Its spec is k8s-data-platform/HANDOFF.md.</decision>
    <decision id="DEC-26" bucket="UNDOCUMENTED_IN_CODE" choice="Remove both" refs="pyproject.toml:dagster-duckdb, docker-compose.yml:schema registry, X-16">Removed in df92879.</decision>
    <decision id="DEC-27" bucket="MISSING_IN_CODE" choice="Correct README and CLAUDE.md" refs="R-074, FR-074, X-19">The 12-row seed is the vendored subset (ad5e467).</decision>
    <decision id="DEC-28" bucket="UNDOCUMENTED_IN_CODE" choice="Accepted, no change" refs="assumptions_and_debt">f-string SQL over internal values stays.</decision>
    <!-- Audit debt and discrepancies resolved by the 2026-12-12 plan -->
    <decision id="DEC-29" bucket="UNDOCUMENTED_IN_CODE" choice="Fixed (plan step 10, 068af3c)" refs="R-006, R-008, R-009, R-018, R-058, R-059, R-060, R-062, R-065, DC-08">Debt resolved: X-Sim-Delay-Ms capped at 5000 ms; bodies capped at 65536 bytes; bat bot falls back on Gemini failure; user_text ≤ 2000; console CORS and hosts locked to the SPA; finished sessions released; undelivered messages counted and exit nonzero; finale logs its stack trace; Dagster digest uses sha256.</decision>
    <decision id="DEC-30" bucket="MISSING_IN_CODE" choice="Built (plan step 11, 6ea65c0)" refs="R-041, R-072, FR-072, X-14">Source freshness and assert_no_future_timestamps added; the chat-feature guard made non-vacuous (plan step 9).</decision>
    <decision id="DEC-31" bucket="UNDOCUMENTED_IN_CODE" choice="Accepted, documented" refs="assumptions_and_debt">The per-process finale lock stays; docs/05 says not to run transform or the dashboard during a finale.</decision>
    <decision id="DEC-32" bucket="DIRECT_CONFLICT" choice="Docs corrected" refs="X-18, X-26, X-27">Stale "NOT YET COMMITTED", Makefile "Stubs" header, pre-commit "Add in Phase 5", Groq wording and relationships-test location fixed (ad5e467, a9eebcd).</decision>
  </decisions>

  <execution_directives>
    <to_build>
      <ref id="R-079"/>
    </to_build>
    <to_delete>
      <item ref="services/simulator/pathologies.py:SIMULATOR_TOKENS" evidence="grep: defined at line 42, never referenced">Unused constant listing simulator-side tokens</item>
      <item ref="orchestration/.gitkeep" evidence="Directory contains real files">Placeholder</item>
      <item ref="transform/macros/.gitkeep" evidence="Directory contains real files">Placeholder</item>
      <item ref="transform/models/staging/.gitkeep" evidence="Directory contains real files">Placeholder</item>
      <item ref="transform/models/intermediate/.gitkeep" evidence="Directory contains real files">Placeholder</item>
      <item ref="transform/models/marts/.gitkeep" evidence="Directory contains real files">Placeholder</item>
      <item ref="transform/tests/.gitkeep" evidence="Directory contains real files">Placeholder</item>
    </to_delete>
    <invariants_to_preserve>
      <ref id="R-001"/><ref id="R-002"/><ref id="R-003"/><ref id="R-004"/><ref id="R-006"/>
      <ref id="R-007"/><ref id="R-008"/><ref id="R-009"/><ref id="R-010"/><ref id="R-011"/>
      <ref id="R-012"/><ref id="R-013"/><ref id="R-014"/><ref id="R-015"/><ref id="R-016"/>
      <ref id="R-017"/><ref id="R-018"/><ref id="R-019"/><ref id="R-020"/><ref id="R-021"/>
      <ref id="R-022"/><ref id="R-023"/><ref id="R-024"/><ref id="R-025"/><ref id="R-026"/>
      <ref id="R-027"/><ref id="R-028"/><ref id="R-029"/><ref id="R-030"/><ref id="R-031"/>
      <ref id="R-032"/><ref id="R-033"/><ref id="R-034"/><ref id="R-035"/><ref id="R-036"/>
      <ref id="R-037"/><ref id="R-038"/><ref id="R-039"/><ref id="R-040"/><ref id="R-041"/>
      <ref id="R-042"/><ref id="R-045"/><ref id="R-046"/><ref id="R-047"/><ref id="R-048"/>
      <ref id="R-049"/><ref id="R-050"/><ref id="R-051"/><ref id="R-052"/><ref id="R-053"/>
      <ref id="R-054"/><ref id="R-055"/><ref id="R-056"/><ref id="R-057"/><ref id="R-058"/>
      <ref id="R-059"/><ref id="R-060"/><ref id="R-062"/><ref id="R-064"/><ref id="R-065"/>
      <ref id="R-066"/><ref id="R-067"/><ref id="R-068"/><ref id="R-069"/><ref id="R-070"/>
      <ref id="R-071"/><ref id="R-072"/><ref id="R-073"/><ref id="R-074"/><ref id="R-075"/>
      <ref id="DC-01"/><ref id="DC-02"/><ref id="DC-03"/><ref id="DC-04"/><ref id="DC-05"/>
      <ref id="DC-06"/><ref id="DC-07"/><ref id="DC-08"/><ref id="DC-09"/><ref id="DC-10"/>
      <ref id="DC-11"/><ref id="DC-12"/>
    </invariants_to_preserve>
  </execution_directives>

  <change_log>
    <entry date="2026-12-08">Codebase audit (docs/KICKOFF/SPEC.audit.md): 75 requirements, 81 components, 27 discrepancies, 18 open questions.</entry>
    <entry date="2026-12-12">Audit decisions recorded and implemented by PLAN.audit-decisions.md steps 0-11 (through 6ea65c0, closed in 5c78d2c).</entry>
    <entry date="2026-12-14">Reconciled against the code as of 5c78d2c in audit-only mode: tier T2, visibility public, nine new decisions.</entry>
    <entry date="2026-12-14">Trim U-001: R-068 now names the separability diagnostics and the --villains and --consume-only options the code already has.</entry>
    <entry date="2026-12-15">Follow-up v1.1 (FU-003..FU-006): removed deleted trim components (R-013, R-018, R-020), added unit-test evidence to R-068, promoted fct_stage_progression into R-037, and promoted Kafka broker error skipping into R-024.</entry>
    <entry date="2026-12-15">Follow-up v1.2 (FU-010): tightened R-011 verification criteria so both 0.02 and 0.95 clamp bounds are exercised directly.</entry>
    <entry date="2026-12-15">Follow-up v1.3 (FU-011): expanded R-049 verification and evidence to cover all six baseline hard discriminators (added Poison Ivy, Scarecrow, Ra's al Ghul).</entry>
    <entry date="2026-12-15">Follow-up v1.4 (FU-012): resolved R-061 by rewording counterstrike readout line 9 (T1529) to "SYSTEM SHUTDOWN IN 00:00:05 ..." and asserting it in tests.</entry>
    <entry date="2026-12-15">Follow-up v1.5 (FU-013): R-068 now requires pathology-check to list all twelve pathology counts even at zero and fail when any pathology is absent.</entry>
    <entry date="2026-12-15">Follow-up v1.6 (FU-014): tightened R-047 verification and added observable tests for run_triage (baseline-only and keyed LLM paths).</entry>
    <entry date="2026-12-15">Follow-up v1.7 (FU-015): specified and tested visible LLM failure reasons in R-047 (run_triage status line) and R-059 (finale ready fallback reason).</entry>
    <entry date="2026-12-15">Follow-up v1.8 (FU-017): added T2 acceptance tests for R-005, R-043, R-044, and R-063 and removed them from to_build.</entry>
    <entry date="2026-12-15">Follow-up v1.9 (FU-018): committed captured README screenshots (dagster-lineage.png, redpanda-lag.png), added README image-existence test in tests/test_scaffolding.py, and removed R-078 from to_build.</entry>
    <entry date="2026-12-15">Follow-up v1.10 (FU-016): resolved R-076 by finishing evicted unfinished console sessions as stalled (publishing attack_run without a finale and retaining released state), adding optional run_outcome override to StageMachine.finish(), updating README.md and tests/test_console_api.py, and removing R-076 from to_build.</entry>
    <entry date="2026-12-15">Follow-up v1.11 (FU-019): added make e2e smoke runner (services/e2e.py), manual browser checklist in docs/exercises.md, and tests in tests/test_e2e.py for R-077 and R-062; removed R-077 from to_build.</entry>
  </change_log>

  <gate_report stage="reconciler" date="2026-12-14">
    <check n="1" result="pass">All decisions answered: DEC-1 to DEC-9 this session; DEC-10 to DEC-32 record the 2026-12-12 decisions and the debt and discrepancies they resolved.</check>
    <check n="2" result="pass">Tier T2, set by the user.</check>
    <check n="3" result="pass">All 79 requirements have a priority, a MUST or SHOULD statement and a verification criterion; the five whose test does not yet exist are listed in to_build.</check>
    <check n="4" result="pass">FR-001 to FR-075 map to R-001 to R-075; every audit component is in components, to_delete or a decision; all 21 debt items, 27 discrepancies and 18 open questions appear in assumptions_and_debt or decisions.</check>
    <check n="5" result="pass">Every ID in execution_directives resolves to a requirement or data contract in this spec.</check>
    <check n="6" result="na">Audit-only mode: there is no chat spec and so no chat R-IDs.</check>
    <summary>The code as of 5c78d2c is the specification, at tier T2 and public. 75 requirements carry over from the audit, rewritten where the 12-12 plan changed the code: snapshots, the fixed baseline reference, prompt v2, quarantine categories, loopback ports, consent, caps and fallbacks. Four are new: the console cap must finish an unfinished session rather than drop it; a `make e2e` smoke covers the pipeline and the console API; the README's two missing screenshots are captured; and the docs are corrected to match the code. Tests are to be built for forwarded-for trust, reconciliation, the analytic marts and the console overrides. The counterstrike shutdown line gets T1529. SIMULATOR_TOKENS and six .gitkeep files are deleted. Deferred: browser automation, measuring prompt v2, and regenerating the corpus. Out: Track C and structured logging.</summary>
  </gate_report>
</requirements_spec>

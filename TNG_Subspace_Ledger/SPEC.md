<requirements_spec source="user_chat" version="0.4" project="Quadrant Subspace Ledger">
<goal>
<idea>A six-faction Star Trek: TNG interplanetary log system demonstrating polyglot transactional CRUD, on-demand warehouse assimilation, AI payload synthesis, and unified execution trace observability.</idea>
<problem>Comparing backend language idioms across realistic enterprise boundaries (concurrency control, idempotency, auditability, type coercion, and analytical normalization) requires a cohesive multi-runtime system rather than isolated single-endpoint examples.</problem>
<success>All six faction services pass black-box CRUD, optimistic conflict, idempotency, audit, synthesis, and readiness checks; on-demand assimilation synchronizes mutations and deletions into the unified analytical dataset; and the operations console and analytics dashboard display live traces and cross-faction metrics.</success>
<actors>
<actor>Console Operator</actor>
<actor>Faction Service Caller</actor>
<actor>External Payload Synthesis Service</actor>
<actor>Analytical Assimilation Worker</actor>
<actor>MCP Sidecar Client</actor>
</actors>
</goal>
<tier visibility="public">T1; tier rules apply by reference. <deviation>Token usage reporting and an output token ceiling are enforced (R-010); opt-in query execution diagnostics are included as should (R-015).</deviation></tier>
<requirements>
<requirement id="R-001" priority="must" source="user" status="active">
<title>Create Faction Log</title>
<statement>Each faction service MUST persist a new faction-specific log record with an initial version of 1 when given valid faction attributes.</statement>
<verification>
<criterion>Given valid log attributes for a faction, when a caller submits a create request, then the service returns a created response containing the assigned record identifier and version 1.</criterion>
<criterion>Given log attributes that violate a faction's field constraints, when a caller submits a create request, then the service rejects the request with a validation problem response and persists no record.</criterion>
</verification>
</requirement>
<requirement id="R-002" priority="must" source="user" status="active">
<title>Read Faction Logs</title>
<statement>Each faction service MUST return a single log record by its identifier or a collection of existing logs for that faction.</statement>
<verification>
<criterion>Given an existing log record for a faction, when a caller requests that record by its identifier, then the service returns its current field values and version number.</criterion>
<criterion>Given an identifier that does not exist in that faction's logs, when a caller requests that record, then the service returns a not-found problem response.</criterion>
</verification>
</requirement>
<requirement id="R-003" priority="must" source="user" status="active">
<title>Optimistic Update of Faction Log</title>
<statement>Each faction service MUST update a log record's mutable fields and increment its version by 1 only when the caller supplies the record's current version.</statement>
<verification>
<criterion>Given an existing log record at version 1, when a caller submits an update with version 1 and valid mutable field values, then the service persists the changes and returns the record at version 2.</criterion>
<criterion>Given an existing log record at version 2, when a caller submits an update specifying stale version 1, then the service leaves the record unchanged and returns a conflict problem response.</criterion>
</verification>
</requirement>
<requirement id="R-004" priority="must" source="user" status="active">
<title>Optimistic Delete of Faction Log</title>
<statement>Each faction service MUST remove a log record only when the caller supplies that record's current version.</statement>
<verification>
<criterion>Given an existing log record at version 1, when a caller submits a delete request specifying version 1, then the service removes the record so subsequent read requests for that identifier return a not-found problem response.</criterion>
<criterion>Given an existing log record at version 2, when a caller submits a delete request specifying stale version 1, then the service leaves the record intact and returns a conflict problem response.</criterion>
</verification>
</requirement>
<requirement id="R-005" priority="must" source="user" status="active">
<title>Idempotent Write Deduplication</title>
<statement>Each faction service MUST return the original outcome without repeating a mutation when a state-changing request reuses a previously processed idempotency key with an identical payload.</statement>
<verification>
<criterion>Given a completed create request processed with idempotency key K, when a caller repeats that exact request with idempotency key K, then the service returns the original created response without persisting a duplicate record.</criterion>
<criterion>Given a completed create request processed with idempotency key K, when a caller submits a different request payload using idempotency key K, then the service rejects the request with a validation problem response.</criterion>
</verification>
</requirement>
<requirement id="R-006" priority="must" source="user" status="active">
<title>Immutable Audit Event Recording</title>
<statement>Each faction service MUST persist an immutable audit entry atomically with every completed log mutation.</statement>
<verification>
<criterion>Given a valid create, update, escalation, or delete mutation, when the mutation succeeds, then an immutable audit entry recording the faction, record identifier, action type, resulting version, and trace identifier is persisted.</criterion>
<criterion>Given a mutation rejected due to invalid input or version conflict, when the request fails, then no audit entry is persisted for that rejected request.</criterion>
</verification>
</requirement>
<requirement id="R-007" priority="must" source="user" status="active">
<title>Synthesized Log Creation</title>
<statement>Each faction service MUST create a new log record from structured attributes generated by an external synthesis service when triggered by a simulated creation request.</statement>
<verification>
<criterion>Given an available synthesis service, when a caller triggers simulated creation for a faction, then the service persists a valid faction log at version 1 and returns the created record inside an execution trace.</criterion>
<criterion>Given an unavailable synthesis service or malformed synthesized payload, when a caller triggers simulated creation, then the service persists no record and returns an upstream failure problem response.</criterion>
</verification>
</requirement>
<requirement id="R-008" priority="must" source="user" status="active">
<title>Synthesized Log Escalation</title>
<statement>Each faction service MUST update an existing log record's mutable attributes from structured escalation values generated by an external synthesis service when supplied with the record's current version.</statement>
<verification>
<criterion>Given an existing log record at version 1 and an available synthesis service, when a caller triggers simulated escalation with version 1, then the service updates the record to version 2 and returns the updated record inside an execution trace.</criterion>
<criterion>Given an existing log record at version 2, when a caller triggers simulated escalation specifying stale version 1, then the service leaves the record unchanged and returns a conflict problem response.</criterion>
</verification>
</requirement>
<requirement id="R-009" priority="must" source="user" status="active">
<title>Standardized Execution Trace Output</title>
<statement>Every faction service MUST return a uniform multi-stage execution trace for every simulated request.</statement>
<verification>
<criterion>Given a completed simulated creation or escalation request on any of the six faction services, when the caller inspects the response, then it contains a trace identifier, faction identifier, total duration, and ordered timings for synthesis, validation, persistence, and assimilation queuing.</criterion>
<criterion>Given two concurrent update requests carrying the same caller-supplied trace identifier against the same record version, when one succeeds and one conflicts, then both responses echo that trace identifier.</criterion>
</verification>
</requirement>
<requirement id="R-010" priority="must" source="user" status="active">
<title>Synthesis Token Accounting</title>
<statement>Each faction service MUST report prompt token count, completion token count, and configured output token ceiling inside every execution trace.</statement>
<verification>
<criterion>Given a completed simulated creation or escalation request, when a caller inspects the synthesis stage of the returned execution trace, then numeric values for prompt tokens, completion tokens, and maximum output tokens are present.</criterion>
<criterion>Given an external synthesis response truncated at the maximum output token ceiling, when the service parses the incomplete payload, then it rejects the request with an upstream failure problem response without persisting a record.</criterion>
</verification>
</requirement>
<requirement id="R-011" priority="must" source="user" status="active">
<title>On-Demand Analytical Assimilation</title>
<statement>The assimilation process MUST synchronize newly created, updated, and deleted records from all six faction operational stores into a unified analytical dataset upon explicit operator trigger.</statement>
<verification>
<criterion>Given newly created or updated records across multiple faction services, when an operator triggers assimilation, then the analytical dataset contains those records normalized to a canonical severity level and unified timestamp.</criterion>
<criterion>Given a previously assimilated record that is subsequently deleted from its faction service, when an operator triggers assimilation again, then that record is removed from the analytical dataset.</criterion>
</verification>
</requirement>
<requirement id="R-012" priority="must" source="user" status="active">
<title>Cross-Faction Analytics Dashboard</title>
<statement>The system MUST display unified assimilated records alongside aggregated metrics across all factions in an analytics dashboard.</statement>
<verification>
<criterion>Given assimilated records across multiple factions, when an operator views the dashboard, then it displays the unified log table, record counts grouped by faction and canonical severity, and recent assimilation watermark timestamps.</criterion>
<criterion>Given zero assimilated records in the analytical dataset, when an operator views the dashboard, then it renders empty-state summaries without error.</criterion>
</verification>
</requirement>
<requirement id="R-013" priority="must" source="user" status="active">
<title>Interactive Operations Console</title>
<statement>The system MUST provide an interactive operator interface to trigger faction mutations, synthesized actions, version-conflict simulations, or analytical assimilation while displaying returned execution traces.</statement>
<verification>
<criterion>Given available faction services, when an operator triggers a log creation, update, deletion, or simulated action from the console, then the console executes the request and displays the resulting record and execution trace.</criterion>
<criterion>Given a request rejected by a faction service due to a validation error or version conflict, when triggered from the console, then the console renders the returned problem details without failing.</criterion>
</verification>
</requirement>
<requirement id="R-014" priority="must" source="user" status="active">
<title>Service Readiness Verification</title>
<statement>Each faction service MUST expose a health check that verifies connectivity to its operational data store.</statement>
<verification>
<criterion>Given a running faction service with a reachable operational data store, when a caller invokes the health check, then the service reports a healthy status.</criterion>
<criterion>Given a running faction service whose operational data store is unreachable, when a caller invokes the health check, then the service reports an unhealthy failure status.</criterion>
</verification>
</requirement>
<requirement id="R-015" priority="should" source="user" status="active">
<title>On-Demand Query Execution Diagnostics</title>
<statement>Each faction service SHOULD attach query execution diagnostics to the persistence stage of the execution trace without altering persisted state when explicitly requested by the caller.</statement>
<verification>
<criterion>Given a simulated mutation request where query execution diagnostics are explicitly requested, when the request completes, then the execution trace includes query execution plan metrics for the persistence stage.</criterion>
<criterion>Given a simulated mutation request where query execution diagnostics are requested, when the request completes, then no extra log records or audit entries are persisted compared to an identical request without diagnostics.</criterion>
</verification>
</requirement>
<requirement id="R-016" priority="should" source="user" status="active">
<title>Optional Thin MCP Sidecar Server</title>
<statement>The system SHOULD provide an optional, thin Model Context Protocol (MCP) sidecar server that exposes faction CRUD, opt-in synthesis, confirm-gated assimilation, analytics dashboard reads, and specification and dashboard resources over the existing faction and Borg HTTP contracts without modifying the six faction services, operational DDL, or warehouse code.</statement>
<verification>
<criterion>Given configured faction and Borg service base URLs, when an MCP caller invokes read, write, or synthesis tools or reads the specification and dashboard resources, then the sidecar forwards trace and idempotency headers, echoes trace identifiers, and maps upstream RFC 9457 Problem Details failures to structured MCP tool errors.</criterion>
<criterion>Given an MCP caller invoking Borg assimilation without explicit confirmation, when the sidecar evaluates the request, then it refuses locally without issuing an upstream assimilation call and triggers assimilation only when confirmation is explicitly true.</criterion>
</verification>
</requirement>
</requirements>
<data_contracts>
<contract id="DC-01">Faction Log Records: Six distinct faction schemas (Ferengi, Federation, Cardassian, Klingon, Romulan, Vulcan), each containing a primary identifier, immutable sector, three mutable domain attributes, an integer version initialized to 1, created_at, and updated_at; deleted records are hard-deleted from the operational store.</contract>
<contract id="DC-02">Idempotency Record: Composite key of (faction, idempotency_key), SHA-256 request_hash, integer status_code, serialized response_body, and created_at.</contract>
<contract id="DC-03">Audit Event Record: Monotonic identifier, faction, entity_id, action (CREATE, ESCALATE, PATCH, DELETE), record_version, trace_id, diff_jsonb, and occurred_at.</contract>
<contract id="DC-04">Unified Analytical Record: Normalized record containing source_faction, source_id, sector, canonical_severity (LOW, MEDIUM, HIGH, CRITICAL), unified_timestamp, and raw faction attributes; synchronized via batch load and merge, including removal of records deleted from operational stores.</contract>
<contract id="DC-05">Execution Trace Envelope: Uniform response structure containing trace_id, faction, runtime, total_duration_ms, outcome (status, record_id, version), and ordered plan_nodes (1_LLM_SYNTHESIS with prompt_tokens, completion_tokens, and max_output_tokens; 2_TYPE_BOUNDARY; 3_DB_TRANSACTION; 4_BORG_ASSIMILATION).</contract>
<contract id="DC-06">Problem Details Envelope: RFC 9457 error payload containing type, title, status, detail, and trace_id for validation (422), not-found (404), version-conflict (409), and upstream-synthesis (502 or 503) failures.</contract>
</data_contracts>
<non_goals>
<item>Authentication and authorization: Excluded because visibility is public at Tier T1.</item>
<item>Heavy ORM abstractions: Excluded to keep native language type coercions and explicit SQL transaction boundaries visible across all six implementations.</item>
<item>Pre-seeded synthetic datasets: Excluded in favor of on-demand AI synthesis and direct CRUD creation.</item>
<item>Metered warehouse streaming inserts: Excluded to remain within cloud analytical free-tier boundaries using batch loads.</item>
<item>Background assimilation polling: Excluded in favor of explicit operator-triggered batch assimilation.</item>
</non_goals>
<later></later>
<constraints>
<constraint basis="given" area="technical">Implement six independent faction backend services: Ferengi (port 8081: Python, FastAPI, Pydantic v2, psycopg v3 async), Federation (port 8082: C# .NET 11 Minimal APIs, Npgsql, Dapper), Cardassian (port 8083: Java 25, Spring Boot, JdbcClient, Bean Validation), Klingon (port 8084: Go, net/http ServeMux, pgx/v5, sqlc), Romulan (port 8085: Node.js 24 / TypeScript, Fastify, Zod, pg), and Vulcan (port 8086: Rust, axum, sqlx, serde).</constraint>
<constraint basis="given" area="technical">Implement the operations console and analytics dashboard as a zero-build single-file HTML/JS web client.</constraint>
<constraint basis="given" area="technical">Use PostgreSQL 16+ for operational Bronze storage with per-service connection pools capped at 5 to 10 connections.</constraint>
<constraint basis="given" area="technical">Use Google BigQuery with a linked billing account, free Batch Load jobs, GoogleSQL MERGE, and 24-hour query caching for Silver and Gold analytical layers; metered streaming inserts are forbidden.</constraint>
<constraint basis="given" area="technical">Invoke Gemini 3.1 Flash-Lite directly over HTTPS REST with thinking_level set to minimal, enforced responseJsonSchema, and a hard ceiling of 512 maximum output tokens per synthesis request; third-party LLM SDKs are forbidden.</constraint>
<constraint basis="given" area="technical">Exclude heavy ORM frameworks across all six services and prohibit compile-time database connection dependencies in the Rust build (use runtime-checked queries or offline sqlx metadata).</constraint>
<constraint basis="given" area="technical">Target a local Windows host OS with live internet connectivity required for Gemini API and Google BigQuery requests.</constraint>
<constraint basis="given" area="technical">Use only dependencies distributed under permissive open-source licenses, with exceptions for psycopg v3 and its psycopg-binary and psycopg-pool packages (LGPL-3.0), for certifi (MPL-2.0), and for the operating-system and Java runtime components of official container base images (including GPL and LGPL), each used unmodified.</constraint>
<constraint basis="given" area="technical">Operate at low interactive data volume with no hard latency ceiling at Tier T1 and unauthenticated public endpoint access; supply API keys and GCP credentials strictly via environment variables.</constraint>
<constraint basis="given" area="environment">Run PostgreSQL in Docker Compose while executing the six faction services directly on localhost (ports 8081–8086) during development to avoid container rebuild loops.</constraint>
<constraint basis="chosen" area="environment">Deliver Dockerfiles and Compose service definitions for all six faction services and the console after host black-box verification passes across all ports.</constraint>
<constraint basis="chosen" area="environment">Maintain a $0 cloud spend ceiling within Google BigQuery Always Free limits (1 TiB/month query processing, 10 GiB active storage) enforced by a custom 10 GiB/day GCP query quota cap.</constraint>
<constraint basis="given" area="environment">Complete the project within a 2-weekend appetite (~16–24 hours of active steering) using a shared black-box verification harness runnable on Windows.</constraint>
<constraint basis="given" area="working">Follow the gated specification workflow (SPEC.md -&gt; DESIGN.md -&gt; PLAN.md -&gt; BUILD, preceded by spike SP-00 and concluding with a Stage 5 trim pass) across slices S-00 through S-07.</constraint>
<constraint basis="chosen" area="working">Use a single coding agent executing SP-00 and S-00 through S-07 sequentially, committing after each slice passes its verification gate.</constraint>
<constraint basis="chosen" area="working">Require explicit human review checkpoints at the SPEC, DESIGN, and PLAN gates and after completing the S-01 Ferengi reference service.</constraint>
<constraint basis="given" area="technical">Deliver the optional MCP sidecar in mcp_sidecar/ using Python 3.14 and the official mcp Python SDK (stdio default or loopback-only streamable-http, unauthenticated at Tier T1, no third-party LLM SDKs, base URLs supplied via environment variables, and no credentials in code) without modifying the six faction services, assets/postgres_ddl.sql, warehouse code, or harness/verify.py.</constraint>
</constraints>
<assumptions_and_debt>
<assumption status="confirmed">Operational records are hard-deleted from PostgreSQL alongside an atomic DELETE audit event, which drives row removal in BigQuery Silver tables during batch assimilation.</assumption>
<assumption status="confirmed">Synthesis outages, malformed responses, or responses truncated at the 512-token ceiling fail fast with an upstream problem response (502 or 503) without fallback mock payloads.</assumption>
<assumption status="confirmed">Endpoints and the console are publicly accessible without authentication at Tier T1.</assumption>
<assumption status="confirmed">Dockerfiles and Compose service definitions are produced after host-based black-box verification passes across all six ports (8081–8086).</assumption>
<assumption status="confirmed">A single coding agent executes SP-00 and S-00 through S-07 sequentially, committing per verified slice with human review at SPEC, DESIGN, PLAN, and S-01.</assumption>
</assumptions_and_debt>
<open_questions>
<question blocks="design">Should BigQuery delete propagation stage deleted entity keys from bronze.audit_events into a batch-loaded tombstone staging table for a GoogleSQL MERGE DELETE clause, or reconcile active keys via anti-join?</question>
</open_questions>
<change_log>
<entry version="0.1" date="2026-12-04" r_ids="R-001,R-002,R-003,R-004,R-005,R-006,R-007,R-008,R-009,R-010,R-011,R-012,R-013,R-014,R-015">Initial requirements baseline locked after Phase 3 gate approval.</entry>
<entry version="0.2" date="2026-12-05" r_ids="">Added license exceptions for psycopg v3 (psycopg, psycopg-binary, psycopg-pool; LGPL-3.0) and certifi (MPL-2.0) to the permissive-license constraint.</entry>
<entry version="0.3" date="2026-12-05" r_ids="">Added a license exception for the operating-system and Java runtime components of official container base images (including GPL and LGPL) to the permissive-license constraint.</entry>
<entry version="0.4" date="2026-12-20" r_ids="R-016">Added optional thin MCP sidecar requirement (R-016) and technical constraint for mcp_sidecar/ (Python 3.14 + official mcp SDK, loopback-only stdio/streamable-http, RFC 9457 structured tool errors, confirm-gated Borg assimilation, isolated from existing services and warehouse).</entry>
</change_log>
<gate_report stage="requirements_chat" date="2026-12-04">
<check n="1" result="pass">All packet and user-added scope items map to R-001 through R-015.</check>
<check n="2" result="pass">Every requirement has a source, matching MUST or SHOULD keyword, and two verification criteria.</check>
<check n="3" result="pass">All 30 verification criteria describe observable outcomes with no vague words.</check>
<check n="4" result="pass">All 15 requirement statements are solution-neutral; technologies appear only in constraints.</check>
<check n="5" result="pass">non_goals contains five explicit exclusions.</check>
<check n="6" result="pass">Every packet item is placed in requirements, data_contracts, non_goals, or constraints.</check>
<check n="7" result="pass">All 16 constraints carry an explicit basis (given or chosen).</check>
<check n="8" result="pass">No requirement-blocking questions remain; one BigQuery delete-merge detail is deferred to design.</check>
<check n="9" result="pass">All five confirmed defaults are recorded in assumptions_and_debt with status confirmed.</check>
<summary>Locked SPEC.md v0.1 for Quadrant Subspace Ledger at Tier T1 with public visibility. Defined 14 must requirements (R-001–R-014) covering full faction CRUD with optimistic locking on updates and deletes, request-hashed idempotency, atomic audit logging, AI-synthesized creation and escalation with 512-token output ceilings and token accounting, standardized multi-stage execution traces, operator-triggered batch assimilation (including delete propagation), a cross-faction analytics dashboard, an interactive operations console, and database readiness health checks, plus 1 should requirement (R-015) for opt-in query execution diagnostics. Captured six data contracts (DC-01–DC-06), five non-goals, and 16 Windows-targeted technical, environment, and working constraints. Deferred only the BigQuery tombstone merge mechanics to DESIGN.md.</summary>
</gate_report>
</requirements_spec>
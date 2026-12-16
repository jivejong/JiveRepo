<requirements_spec source="user_chat" version="0.4" project="Fred Sanford Memorial Data Center">
<goal>
<idea>Build the Fred Sanford Memorial Data Center—a local mini cloud on recycled hardware to host portfolio apps and serve as a bare-metal platform engineering and FinOps learning lab.</idea>
<problem>The user needs a self-hosted lab to deploy polyglot portfolio applications and teach his 16-year-old son cloud and FinOps fundamentals from bare metal without recurring cloud hosting bills.</problem>
<success>SpringfieldTalentPipeline runs on the cluster against the dedicated relational database (accessible locally); zero plaintext secrets exist in the public repo; mandatory FinOps labels are enforced on workloads; and a minimal FOCUS 1.5 dataset is generated from cluster usage and queryable per app.</success>
<actors>
<actor>Platform operator (user)</actor>
<actor>Learner (16-year-old son)</actor>
<actor>Local-network application user</actor>
<actor>Automated backup and billing processes</actor>
</actors>
</goal>
<tier visibility="public">T2; tier rules apply by reference. <deviation>none</deviation></tier>
<requirements>
<requirement id="R-001" priority="must" source="F-01" status="active">

<title>Local Application Hosting</title>
<statement>The platform MUST serve SpringfieldTalentPipeline over the local network while connected to the dedicated relational database.</statement>
<verification>
<criterion>Given the application and database are running, when a local-network client requests SpringfieldTalentPipeline, then the application responds with HTTP 200 and live database content.</criterion>
<criterion>Given the database is unreachable, when a client requests a database-backed route, then the application returns an observable error response rather than hanging or returning empty success.</criterion>
</verification>
</requirement>
<requirement id="R-002" priority="must" source="F-01" status="withdrawn">
<title>Public Application Exposure</title>
<statement>The platform MUST expose SpringfieldTalentPipeline publicly over HTTPS without inbound router port forwarding.</statement>
<verification>
<criterion>Given public exposure is enabled, when an external internet client requests SpringfieldTalentPipeline over HTTPS, then it receives HTTP 200 with a valid TLS certificate.</criterion>
<criterion>Given an external client sends a plaintext HTTP request to the public endpoint, then the request is rejected or redirected to HTTPS.</criterion>
</verification>
</requirement>
<requirement id="R-003" priority="must" source="F-02" status="active">
<title>Automated Database Backups</title>
<statement>The platform MUST execute daily automated backups of the relational database to object storage with a 7-day retention window.</statement>
<verification>
<criterion>Given a scheduled backup cycle completes, when object storage is inspected, then a new timestamped, non-empty backup artifact is present and artifacts older than 7 days are purged.</criterion>
<criterion>Given object storage is unreachable or rejects a write during a backup, when the backup runs, then a structured error is logged and all existing backup artifacts remain intact.</criterion>
</verification>
</requirement>
<requirement id="R-004" priority="must" source="F-03" status="active">
<title>Object Storage Hosting</title>
<statement>The platform MUST provide S3-compatible object storage for database backups and billing dataset exports.</statement>
<verification>
<criterion>Given valid credentials, when an authorized client writes and reads an object via the S3-compatible API, then the object is returned byte-for-byte identical.</criterion>
<criterion>Given missing or invalid credentials, when a client attempts to read or write an object, then the request is rejected with an authentication error.</criterion>
</verification>
</requirement>
<requirement id="R-005" priority="must" source="F-04" status="active">
<title>Secret-Free Public Repository</title>
<statement>The public repository MUST NOT contain plaintext credentials, private keys, or API tokens.</statement>
<verification>
<criterion>Given the public repository working tree and commit history, when a secret-scanning check runs, then zero plaintext secrets are detected.</criterion>
<criterion>Given a staged change containing a simulated plaintext secret, when the repository check runs, then the change is rejected.</criterion>
</verification>
</requirement>
<requirement id="R-006" priority="must" source="F-04" status="active">
<title>Internal Network Isolation</title>
<statement>The platform MUST enforce a default-deny internal network policy permitting only explicitly required service-to-service traffic.</statement>
<verification>
<criterion>Given the policy is active, when SpringfieldTalentPipeline connects to the dedicated relational database, then the connection succeeds.</criterion>
<criterion>Given the policy is active, when an unauthorized workload attempts to connect to the database, object storage, or management interfaces, then the connection is rejected or dropped.</criterion>
</verification>
</requirement>
<requirement id="R-007" priority="must" source="F-05" status="active">
<title>Mandatory FinOps Tagging</title>
<statement>The platform MUST reject deployment of any workload in non-system namespaces that lacks non-empty app, owner, and env labels.</statement>
<verification>
<criterion>Given a workload in a non-system namespace missing any of app, owner, or env (or with an empty value), when deployment is attempted, then the platform rejects it with an error identifying the missing label.</criterion>
<criterion>Given a workload with non-empty app, owner, and env labels, when deployment is attempted, then the workload is admitted.</criterion>
<criterion>Given a workload in an exempt cluster system namespace without those labels, when deployment is attempted, then the workload is admitted.</criterion>
</verification>
</requirement>
<requirement id="R-008" priority="must" source="F-06" status="active">
<title>Minimal FOCUS 1.5 Dataset Export</title>
<statement>The platform MUST export cluster compute usage to object storage as a FOCUS 1.5 dataset containing the agreed 14-column MVP subset.</statement>
<verification>
<criterion>Given valid compute usage data, when the export runs, then a dataset containing Billing Period Start, Billing Period End, Charge Period Start, Charge Period End, Billing Currency, Service Name, Resource ID, Resource Name, Tags, Consumed Quantity, Consumed Unit, Billed Cost, Effective Cost, and Charge Category is written to object storage.</criterion>
<criterion>Given empty or malformed usage input, when the export runs, then the export aborts with a structured error and leaves all prior datasets intact.</criterion>
</verification>
</requirement>
<requirement id="R-009" priority="must" source="F-06" status="active">
<title>Per-App Cost Query</title>
<statement>The platform MUST support querying the exported FOCUS 1.5 dataset to return total compute cost grouped by the app tag.</statement>
<verification>
<criterion>Given an exported dataset with tagged workload usage, when the cost-per-app query runs, then it returns a numeric total cost for each app tag present.</criterion>
<criterion>Given a query for an app tag with no usage records, when the query runs, then it returns zero or an empty result without crashing.</criterion>
</verification>
</requirement>
<requirement id="R-010" priority="should" source="F-07" status="active">
<title>Out-of-Band Local DNS</title>
<statement>The platform SHOULD resolve local cluster application hostnames from an out-of-band host independent of the compute node.</statement>
<verification>
<criterion>Given the compute node is powered off, when a local-network client queries a configured cluster hostname, then the out-of-band host returns the configured IP address.</criterion>
<criterion>Given a query for an unconfigured or malformed hostname, when the out-of-band host receives the request, then it returns a standard not-found or format-error DNS response.</criterion>
</verification>
</requirement>
<requirement id="R-011" priority="should" source="F-07" status="active">
<title>Out-of-Band Portless Remote Admin Access</title>
<statement>The platform SHOULD provide remote administrative access to the lab network from the out-of-band host without inbound router port forwarding.</statement>
<verification>
<criterion>Given an authorized operator on an external network, when they connect via the portless remote-access path, then they can reach internal lab management interfaces.</criterion>
<criterion>Given an unauthorized client, when it attempts to connect, then access is rejected.</criterion>
</verification>
</requirement>
<requirement id="R-012" priority="should" source="F-07" status="active">
<title>Out-of-Band Uptime Monitoring</title>
<statement>The platform SHOULD monitor cluster service availability from the out-of-band host and report outages.</statement>
<verification>
<criterion>Given a monitored service becomes unreachable, when the next health check runs, then the monitor records a down state and emits an outage alert.</criterion>
<criterion>Given a monitored service recovers, when the next health check passes, then the monitor records an up state.</criterion>
</verification>
</requirement>
<requirement id="R-013" priority="should" source="F-08" status="active">
<title>Multi-Resource and AI Token Attribution</title>
<statement>The platform SHOULD ingest tagged AI API token spend alongside simulated database and object-storage unit costs into the FOCUS 1.5 dataset attributed by the app tag.</statement>
<verification>
<criterion>Given valid tagged AI token spend input and simulated database and storage usage, when the billing pipeline runs, then the FOCUS 1.5 dataset includes attributed cost rows for AI tokens, database, and storage per app tag.</criterion>
<criterion>Given malformed or untagged AI token spend input, when the billing pipeline runs, then the invalid records are rejected with a structured error without corrupting existing datasets.</criterion>
</verification>
</requirement>
<requirement id="R-014" priority="should" source="F-09" status="active">
<title>Idle Workload Scale-to-Zero</title>
<statement>The platform SHOULD scale workloads marked as scalable down to zero running instances after 30 consecutive minutes without incoming requests.</statement>
<verification>
<criterion>Given a scalable workload receives no requests for 30 consecutive minutes, when the idle window elapses, then its running instance count drops to zero.</criterion>
<criterion>Given a scaled-to-zero workload receives a new request, when the request arrives, then an instance starts and serves the request.</criterion>
</verification>
</requirement>
<requirement id="R-015" priority="should" source="F-09" status="active">
<title>Compute Memory Ceiling</title>
<statement>The platform SHOULD prevent total scheduled memory requests on the compute node from exceeding 30GB.</statement>
<verification>
<criterion>Given scheduled workloads currently request 29GB of memory, when a new workload requesting 2GB is submitted, then it is rejected or held unscheduled rather than exceeding 30GB.</criterion>
<criterion>Given total scheduled memory requests are below 30GB, when a workload fitting within the remaining headroom is submitted, then it is scheduled normally.</criterion>
</verification>
</requirement>
<requirement id="R-016" priority="should" source="F-15" status="active">
<title>Interactive Notebook Environment</title>
<statement>The platform SHOULD host an authenticated interactive notebook environment on the compute cluster over the local network for Python and DuckDB workloads.</statement>
<verification>
<criterion>Given the notebook service is running, when an authenticated local-network user opens a notebook and executes a Python cell querying DuckDB, then the cell executes successfully and saved notebooks persist across container restarts.</criterion>
<criterion>Given an unauthenticated local-network client requests the notebook service, when no valid token or credentials are supplied, then access is rejected or redirected to authentication.</criterion>
</verification>
</requirement>
</requirements>
<data_contracts>
<contract id="DC-01">Database Backup Artifact: timestamped, non-empty logical or physical database backup archive persisted in object storage; retained for 7 days then purged.</contract>
<contract id="DC-02">FOCUS 1.5 Dataset: tabular billing and usage dataset persisted in object storage containing Billing Period Start, Billing Period End, Charge Period Start, Charge Period End, Billing Currency, Service Name, Resource ID, Resource Name, Tags (including app, owner, env), Consumed Quantity, Consumed Unit, Billed Cost, Effective Cost, and Charge Category.</contract>
<contract id="DC-03">AI Token Spend Input: CSV or JSON records containing at minimum app tag, timestamp or period, token quantity, and cost, ingested for multi-resource cost attribution.</contract>
</data_contracts>
<non_goals>
<item>F-13: Local hosting of Databricks-native notebooks (Data_Engineering) and SQL_Fun T-SQL scripts: incompatible with local bare-metal lab scope.</item>
<item>F-14: Repurposing the existing Force_Balance_Pipeline RPi3: dedicated to an existing production project.</item>
</non_goals>
<later>
<item priority="could">F-10: Track physical hardware wattage for on-prem versus simulated cloud TCO comparison.</item>
<item priority="later">Public HTTPS exposure of SpringfieldTalentPipeline without inbound router port forwarding (deferred from R-002 / F-01).</item>
<item priority="later">F-11: Host remaining portfolio web/API apps (Websites/vintage_bbs, SuperHeroOps, Chord_Chart_Manager PWA/HTTPS, Agentic_AI WebSockets, Force_Balance_Pipeline dashboard, SQL_Fun Postgres).</item>
<item priority="later">F-12: Run the local streaming/analytical pipeline (Batcave_IDS) on-demand.</item>
</later>
<constraints>
<constraint basis="given" area="technical">Mid-Tower PC: i5, 32GB RAM (2 DIMM slots), 1TB SSD, 3TB HDD; runs Proxmox, K3s, and DuckDB.</constraint>
<constraint basis="given" area="technical">Lenovo Tiny M73 #1: i5, 16GB RAM, 256GB SSD — dedicated Postgres server.</constraint>
<constraint basis="given" area="technical">Lenovo Tiny M73 #2: i5, 8GB RAM, 1TB HDD, 8TB external USB HDD — dedicated S3 storage node.</constraint>
<constraint basis="given" area="technical">Spare RPi3 (1GB RAM) available for offloaded infrastructure.</constraint>
<constraint basis="given" area="technical">Existing RPi3 is dedicated to Force_Balance_Pipeline and must not be repurposed.</constraint>
<constraint basis="given" area="technical">Kyverno is used as the FinOps policy engine.</constraint>
<constraint basis="chosen" area="technical">Open-source or permissive-license components only; no paid software licenses.</constraint>
<constraint basis="chosen" area="technical">Local-first operation; internet access required only for container image pulls, portless remote admin access, and optional AI API token ingestion.</constraint>
<constraint basis="chosen" area="technical">Small lab data volume (&lt;100GB active database and billing exports); no sub-second latency SLA beyond T2 stability.</constraint>
<constraint basis="given" area="environment">Appetite: 65 hours maximum (6-7 sessions; Must MVP 4 sessions).</constraint>
<constraint basis="chosen" area="environment">Runs on home LAN with a $0/month recurring cloud/SaaS cost ceiling.</constraint>
<constraint basis="chosen" area="environment">Public repository hosted on Git/GitHub using standard Linux/CLI tooling.</constraint>
<constraint basis="given" area="working">Design and build stages are handed off to Antigravity.</constraint>
<constraint basis="chosen" area="working">No separate planning-versus-coding model split required.</constraint>
<constraint basis="chosen" area="working">Conventional commits to main or feature branches with a pre-push secret-scanning check.</constraint>
<constraint basis="chosen" area="working">Human review gate at the end of Design and before merging each walking-skeleton milestone.</constraint>
</constraints>
<assumptions_and_debt>
</assumptions_and_debt>
<open_questions>
</open_questions>
<change_log>
<entry version="0.1" date="2026-11-30" r_ids="R-001,R-002,R-003,R-004,R-005,R-006,R-007,R-008,R-009,R-010,R-011,R-012,R-013,R-014,R-015">Initial requirements specification from HANDOFF.md; R-002 withdrawn and deferred to later by user.</entry>
<entry version="0.2" date="2026-12-16" r_ids="R-015">Updated compute memory ceiling from 14GB to 30GB for 32GB Mid-Tower RAM.</entry>.
<entry version="0.3" date="2026-12-16" r_ids="R-016">Promoted F-15 (interactive notebook environment for Python and DuckDB) from later to active R-016.</entry>
<entry version="0.4" date="2026-12-16" r_ids="R-010,R-011,R-012,R-013,R-014,R-015,R-016">Raised appetite from 40 hours (2-4 sessions) to 65 hours (6-7 sessions) to retain all 9 slices (Musts and Shoulds).</entry>
</change_log>
<gate_report stage="requirements_chat" date="2026-11-30">
<check n="1" result="pass">All packet Must items (F-01 through F-06) map to R-001 through R-009 (R-002 withdrawn to later per user).</check>
<check n="2" result="pass">Every requirement has a source, priority-matching keyword, and observable verification criteria.</check>
<check n="3" result="pass">All verification criteria are observable and free of vague words.</check>
<check n="4" result="pass">No requirement names an implementation solution; technologies are isolated in constraints.</check>
<check n="5" result="pass">non_goals contains F-13 and F-14.</check>
<check n="6" result="pass">Every packet item (F-01 through F-15) is placed in requirements, non_goals, or later.</check>
<check n="7" result="pass">All 16 constraints carry an explicit given or chosen basis.</check>
<check n="8" result="pass">Both blocking open questions from HANDOFF.md are resolved; zero blocking open questions remain.</check>
<check n="9" result="pass">All proposed defaults were explicitly confirmed by the user; zero open assumptions remain.</check>
<summary>Specified 14 active requirements (8 Musts, 6 Shoulds) and 3 data contracts for the Fred Sanford Memorial Data Center at T2 (public repo, 40-hour max appetite). Resolved both kickoff open questions by defining default-deny internal network isolation and a 14-column FOCUS 1.5 compute-only MVP dataset. Public HTTPS exposure (R-002) was withdrawn and deferred to Later to reduce initial setup complexity. Captured 16 technical, environment, and working constraints with zero open assumptions or blocking questions.</summary>
</gate_report>
</requirements_spec>

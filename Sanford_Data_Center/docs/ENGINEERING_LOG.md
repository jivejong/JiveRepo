# Engineering log: Fred Sanford Memorial Data Center

Opened: 2026-12-16
SPEC version: 0.4
Lock: tier T2; situation greenfield; style systems_low_level
Standard: engineering-log-standard 2

## L-001 Bare-metal provisioning and repo deliverable model

Date: 2026-12-16
Stage: design
Type: DECISION
What: Provision all four bare-metal hosts using operator runbooks paired with idempotent Bash scripts and declarative K8s manifests.
Why: Matches the bare-metal starting state and educational runbook-plus-commands workflow with minimal toolchain overhead inside the 4-session Must MVP budget.
Basis: ACTUAL
Evidence: SPEC.md v0.4 (R-001, R-003, R-004, R-010, R-011, R-012; Appetite constraint); docs/KICKOFF/DESIGN.md D-001; user selected Option A on 2026-12-16.
Traces: D-001, R-001, R-003, R-004, R-010, R-011, R-012
Status: active

## L-002 Internal network isolation via K3s kube-router and host ufw

Date: 2026-12-16
Stage: design
Type: DECISION
What: Enforce default-deny internal networking with K3s built-in `kube-router` `NetworkPolicy` rules per namespace and host `ufw` allowlists on M73 #1, M73 #2, and Proxmox.
Why: Blocks unauthorized workloads from reaching Postgres, S3, and management interfaces without adding a third-party CNI daemonset.
Basis: ACTUAL
Evidence: SPEC.md v0.4 (R-006, R-001, R-016); docs/KICKOFF/DESIGN.md D-002; user selected Option A on 2026-12-16.
Traces: D-002, R-006, R-001, R-016
Status: active

## L-003 Secret-free public repo and out-of-band runtime secrets

Date: 2026-12-16
Stage: design
Type: DECISION
What: Enforce zero plaintext secrets in Git via `gitleaks` hooks and history scanning, delivering runtime credentials from untracked local `.env` / K8s Secret manifests documented by `*.example` templates.
Why: Satisfies `R-005` and the pre-push secret-scanning constraint across all four hosts without adding in-cluster secret controllers or key-encryption overhead.
Basis: ACTUAL
Evidence: SPEC.md v0.4 (R-005; public repo and pre-push secret-scanning constraints); docs/KICKOFF/DESIGN.md D-003; user selected Option A on 2026-12-16.
Traces: D-003, R-005, R-001, R-003, R-004, R-016
Status: active

## L-004 Single-node Garage S3 storage on M73 #2

Date: 2026-12-16
Stage: design
Type: DECISION
What: Run single-node `Garage` via `systemd` on M73 #2 with metadata on the 1TB internal HDD and object data on the 8TB external USB HDD.
Why: Provides open-source S3-compatible storage compatible with AWS CLI and DuckDB `httpfs` inside M73 #2's 8GB RAM (~50MB footprint).
Basis: ACTUAL
Evidence: SPEC.md v0.4 (R-004, R-003, R-008, DC-01, DC-02; M73 #2 hardware and open-source constraints); docs/KICKOFF/DESIGN.md D-004; user selected Option A on 2026-12-16.
Traces: D-004, R-004, R-003, R-008, DC-01, DC-02
Status: active

## L-005 Local systemd pg_dump backup timer on M73 #1

Date: 2026-12-16
Stage: design
Type: DECISION
What: Run daily `pg_dump -Fc` backups via a `systemd` timer on M73 #1, uploading to M73 #2 `Garage`, purging objects older than 7 days only after verified upload, and emitting structured JSON logs.
Why: Keeps database backups independent of Mid-Tower/K3s uptime and guarantees prior backup artifacts remain intact on S3 failure.
Basis: ACTUAL
Evidence: SPEC.md v0.4 (R-003, DC-01; M73 #1 Postgres and <100GB volume constraints); docs/KICKOFF/DESIGN.md D-005; user selected Option A on 2026-12-16.
Traces: D-005, R-003, DC-01
Status: active

## L-006 Python FOCUS 1.5 Parquet exporter and DuckDB query pipeline

Date: 2026-12-16
Stage: design
Type: DECISION
What: Build a Python collector/validator reading K3s pod requests/labels, Postgres/Garage usage probes, and `DC-03` AI token inputs to atomically write immutable 14-column FOCUS 1.5 Parquet files to `Garage` at fixed USD proxy rates, queried per `app` via DuckDB `httpfs`.
Why: Enforces exact 14-column schema validation and atomic abort-on-error semantics with low RAM footprint and no Prometheus/OpenCost overhead.
Basis: ACTUAL
Evidence: SPEC.md v0.4 (R-008, R-009, R-013, R-007, DC-02, DC-03; DuckDB constraint); docs/KICKOFF/DESIGN.md D-006; user selected Option A on 2026-12-16.
Traces: D-006, R-008, R-009, R-013, R-007, DC-02, DC-03
Status: active

## L-007 Out-of-band RPi3 stack (dnsmasq, Tailscale, Gatus)

Date: 2026-12-16
Stage: design
Type: DECISION
What: Run native `dnsmasq`, `Tailscale` subnet router (free personal tier), and `Gatus` with webhook/`ntfy` alerts via `systemd` on Raspberry Pi OS Lite on the spare RPi3.
Why: Uses under 100MB RAM on the 1GB spare RPi3 while delivering out-of-band DNS, portless remote LAN admin, and uptime outage alerts at $0/month without touching the existing RPi3.
Basis: ACTUAL
Evidence: SPEC.md v0.4 (R-010, R-011, R-012; spare RPi3 1GB, existing RPi3, and $0/month constraints); docs/KICKOFF/DESIGN.md D-007; user selected Option A on 2026-12-16.
Traces: D-007, R-010, R-011, R-012
Status: active

## L-008 Idle scale-to-zero via K3s Traefik and Sablier

Date: 2026-12-16
Stage: design
Type: DECISION
What: Pair K3s built-in `Traefik` Ingress with `Sablier` to scale `sanford.lab/scalable=true` Deployments to `0` after 30 idle minutes and wake them on incoming HTTP requests.
Why: Satisfies `R-014` under 50MB RAM with zero extra CRDs or serverless control planes.
Basis: ACTUAL
Evidence: SPEC.md v0.4 (R-014, R-016; K3s and open-source constraints); docs/KICKOFF/DESIGN.md D-008; user selected Option A on 2026-12-16.
Traces: D-008, R-014, R-016
Status: active

## L-009 Proxmox 30.5GiB K3s VM and 30Gi memory ceiling

Date: 2026-12-16
Stage: design
Type: DECISION
What: Install Proxmox VE on ext4/LVM-thin (no ZFS ARC) with a `30.5GiB` Debian K3s VM (`kube-reserved=512Mi` -> `30Gi` Allocatable) plus a `30Gi` workload `ResourceQuota` on `requests.memory`, running DuckDB CLI inside the K3s VM/containers.
Why: Enforces `R-015` (29GB scheduled + 2GB blocked) using native Kubernetes primitives on the 32GB Mid-Tower without custom aggregation policy code.
Basis: ACTUAL
Evidence: SPEC.md v0.4 (R-015; Mid-Tower 32GB Proxmox/K3s/DuckDB constraint); docs/KICKOFF/DESIGN.md D-009; user selected Option A on 2026-12-16.
Traces: D-009, R-015
Status: active

## L-010 Single-instance JupyterLab Deployment with DuckDB on K3s

Date: 2026-12-16
Stage: design
Type: DECISION
What: Deploy a single-instance `JupyterLab` (`quay.io/jupyter/minimal-notebook` + `duckdb`) Deployment in namespace `notebooks` with a `local-path` PVC, out-of-band Secret auth, FinOps labels, `Sablier` 30m scale-to-zero, and explicit `NetworkPolicy` egress to M73 #2 `Garage`.
Why: Delivers persistent Python + DuckDB notebook access over LAN while reusing all cluster security, tagging, and scaling guardrails with minimal footprint.
Basis: ACTUAL
Evidence: SPEC.md v0.4 (R-016, R-005, R-006, R-007, R-009, R-014); docs/KICKOFF/DESIGN.md D-010; user selected Option A on 2026-12-16.
Traces: D-010, R-016, R-005, R-006, R-007, R-009, R-014
Status: active


## L-011 Decouple SpringfieldTalentPipeline in a gitignored local folder

Date: 2026-12-16
Stage: design
Type: PLAN_CHANGE
What: Scoped `SP-001`, `S-001`, and `S-002` to decouple and build `SpringfieldTalentPipeline` from an operator-created gitignored local folder instead of modifying the public `SpringfieldTalentPipeline` repo.
Why: Keeps `SpringfieldTalentPipeline` self-contained for the public repository while still decoupling Postgres for deployment to the mini cloud.
Basis: ACTUAL
Evidence: User instruction on 2026-12-16; docs/KICKOFF/DESIGN.md SP-001; docs/KICKOFF/PLAN.md S-001 and S-002.
Traces: SP-001, S-001, S-002, R-001, R-005
Status: superseded by L-012


## L-012 Reorder plan to build core mini-cloud before decoupling SpringfieldTalentPipeline_test

Date: 2026-12-16
Stage: design
Type: PLAN_CHANGE
What: Split and reordered `PLAN.md` into `S-001`–`S-010` (7.0 sessions) so core mini-cloud infra (`S-001`–`S-003`: repo guards, Proxmox/K3s, M73 #1 Postgres, Kyverno/NetPol, M73 #2 `Garage`/backups) stands up before decoupling gitignored `SpringfieldTalentPipeline_test/` (`S-004`, `SP-001`) and deploying it (`S-005`).
Why: Lets the operator bring up the bare-metal mini-cloud foundation first while keeping `SpringfieldTalentPipeline` self-contained in the public repo and live on K3s before FOCUS 1.5 billing (`S-006`).
Basis: ACTUAL
Evidence: User instruction (Option A) on 2026-12-16; docs/KICKOFF/PLAN.md S-001 through S-010; .gitignore line 20 (`SpringfieldTalentPipeline_test/`).
Traces: SP-001, S-001, S-002, S-003, S-004, S-005, S-006, R-001, R-005, L-011
Status: active

# PLAN: Fred Sanford Memorial Data Center (SPEC version: 0.4)

| Slice | Goal | Traces | Demonstrable result | Done check | Size | Depends |
| ----- | ---- | ------ | ------------------- | ---------- | ---- | ------- |
| S-001 | Walking skeleton (infra): secret-free repo guards, Proxmox/K3s VM, and M73 #1 Postgres | R-001, R-005 | `gitleaks` blocks secrets in Git; Mid-Tower runs Proxmox + `30.5GiB` K3s VM; M73 #1 Postgres accepts LAN connections from K3s | `gitleaks detect --source .` exits 0; staging a dummy AWS key fails `git commit` / `git push`; `kubectl get nodes` shows `Ready` (~`30Gi` allocatable); temporary `psql` pod in `apps` runs `SELECT 1;` against M73 #1:5432 and returns `1` | M | none |
| S-002 | Enforce Kyverno FinOps labels and default-deny internal network isolation | R-006, R-007 | Unlabeled pods in non-system namespaces are rejected; unauthorized pods cannot reach Postgres, S3, or Proxmox management | `kubectl apply` unlabeled pod in `apps` fails citing missing `app`/`owner`/`env`; labeled pod in `apps` and unlabeled pod in `kube-system` succeed; authorized `apps` probe pod reaches M73 #1:5432 while an unauthorized pod in `default` times out/is refused to M73 #1:5432, M73 #2:3900, and Proxmox:8006 | S | S-001 |
| S-003 | Stand up `Garage` S3 on M73 #2 and daily `pg_dump` backups with 7-day purge | R-003, R-004 | M73 #2 serves authenticated S3 buckets on 1TB/8TB disks; M73 #1 `systemd` backup uploads `pg_dump` and prunes >7-day artifacts | `aws s3 cp` round-trip with valid key matches `sha256sum`; unauthenticated `aws s3 ls` returns HTTP 403; `systemctl start pg-backup.service` writes non-empty `pg_*.dump` to `sanford-backups` and purges a seeded 8-day-old file; stopping Garage logs structured JSON error and leaves prior backups intact | M | S-002 |
| S-004 | Spike `SP-001`: decouple gitignored `SpringfieldTalentPipeline_test/` from bundled Postgres | R-001, R-006 | Decoupled container image built from `SpringfieldTalentPipeline_test/` runs against an external Postgres container while the public app repo stays untouched | `git status` confirms `SpringfieldTalentPipeline_test/` is gitignored; `docker run` decoupled image against external Postgres -> `curl -sf http://localhost:<port>/<db-route>` returns HTTP 200 with DB rows; stopping Postgres -> `curl -i` returns non-200 error; `DESIGN.md` `SP-001 Result` filled | S | S-001 |
| S-005 | Deploy decoupled `SpringfieldTalentPipeline` on K3s connected to M73 #1 Postgres | R-001, R-006 | `SpringfieldTalentPipeline` runs in `apps` with FinOps labels, K8s Secret DB creds, `NetworkPolicy` allowlist, and Traefik Ingress serving live M73 #1 data over LAN | LAN `curl -sf http://<k3s-ip>/<db-route>` returns HTTP 200 with live M73 #1 DB data; stopping Postgres on M73 #1 returns observable non-200 error; unauthorized pod in `default` remains blocked from M73 #1:5432 | S | S-002, S-004 |
| S-006 | Export 14-column FOCUS 1.5 compute Parquet dataset to `Garage` and query per-app costs in DuckDB | R-008, R-009 | Python exporter writes immutable 14-column FOCUS 1.5 Parquet (`DC-02`) to `sanford-finops` billing live cluster apps and DuckDB returns per-app USD totals | Exporter run writes Parquet with all 14 FOCUS 1.5 columns to `s3://sanford-finops/focus/v1.5/`; empty/malformed test input exits non-zero with structured JSON error and prior Parquet untouched; DuckDB query returns numeric USD per `app` tag (including `SpringfieldTalentPipeline`) and `0`/empty for an unused `app` tag | M | S-003, S-005 |
| S-007 | Provision spare RPi3 out-of-band DNS (`dnsmasq`), remote admin (`Tailscale`), and uptime monitor (`Gatus`) | R-010, R-011, R-012 | Spare RPi3 (<200MB RAM used; existing RPi3 untouched) resolves `*.sanford.lab` with Mid-Tower off, routes remote Tailscale admin, and alerts on outages | With Mid-Tower off, `dig @<rpi3-ip> app.sanford.lab` returns K3s IP and unknown name returns `NXDOMAIN`; authorized external Tailscale client reaches Proxmox/SSH while unauthorized client is rejected; stopping a monitored endpoint marks it DOWN in `Gatus` and triggers webhook alert, recovering to UP when restored | M | S-001 |
| S-008 | Extend FOCUS 1.5 pipeline with Postgres/S3 simulated unit costs and tagged AI token attribution | R-013 | Billing pipeline ingests `DC-03` CSV/JSON AI token records plus Postgres/Garage size probes into FOCUS 1.5 Parquet attributed by `app` | Valid `DC-03` input + DB/S3 probes produce FOCUS 1.5 rows for AI tokens, database, and object storage grouped by `app` in DuckDB; malformed or untagged `DC-03` input fails with structured JSON error without modifying existing Parquet files | S | S-006 |
| S-009 | Enable `Sablier` 30-minute idle scale-to-zero and verify 30GB compute memory ceiling | R-014, R-015 | Scalable workloads drop to 0 replicas after 30 idle minutes and wake on HTTP request; cluster blocks scheduling beyond 30GB memory requests | Scalable test Deployment drops to `0` pods after 30m idle (verifiable via short test timeout + final 30m config) and wakes to serve HTTP 200 on request; submitting `29Gi` requests succeeds while adding a `2Gi` pod is rejected/held `Pending` rather than exceeding `30Gi` | S | S-002 |
| S-010 | Deploy authenticated `JupyterLab` with DuckDB on K3s | R-016 | Authenticated LAN user runs Python + DuckDB queries against S3 FOCUS 1.5 Parquet in `JupyterLab` with persistent storage and `Sablier` scaling | Unauthenticated `curl -I http://jupyter.sanford.lab` returns HTTP 302/401/403; authenticated user executes DuckDB query cell and restarts pod (`kubectl rollout restart`) with saved `.ipynb` intact | S | S-006, S-009 |

Notes:
- Total effort = 7.0 sessions (`6 S` × 0.5 + `4 M` × 1.0), within `SPEC.md` v0.4 appetite (`65 hours maximum (6-7 sessions; Must MVP 4 sessions)`). Must slices (`S-001`–`S-006`) equal 4.5 sessions (splitting core infra from app deployment adds one `S` verification boundary).
- Core mini-cloud infrastructure (`S-001`–`S-003`) stands up before decoupling (`S-004`) and deploying (`S-005`) `SpringfieldTalentPipeline_test/`.
- Human review gate applies before merging the walking-skeleton milestones (`S-001` infra skeleton and `S-005` app skeleton) per `SPEC.md` working constraint.
- `S-007` (RPi3) depends only on `S-001` (LAN IP inventory) and can run in parallel with `S-002`–`S-006` if desired.
- `SpringfieldTalentPipeline` decoupling and container builds occur in the gitignored local folder `SpringfieldTalentPipeline_test/` so the original `SpringfieldTalentPipeline` repo remains self-contained for the public repo; only K8s manifests, runbooks, and `.env.example` templates are tracked in `Sanford_Data_Center`.

## S-001 Walking skeleton (infra): secret-free repo guards, Proxmox/K3s VM, and M73 #1 Postgres

Builds: Establishes `gitleaks` pre-commit, pre-push, and history scanning plus `.env.example` templates (`R-005`); delivers bare-metal install runbooks and idempotent setup scripts for Mid-Tower (Proxmox VE on ext4/LVM-thin + `30.5GiB` Debian VM with single-node K3s configured with `kube-reserved=512Mi`) and M73 #1 (Debian + PostgreSQL); creates namespace `apps` and verifies K3s-to-M73 #1 Postgres connectivity via a temporary smoke-test pod (`R-001` infra foundation).
Touches: `Control & Repo`, `Mid-Tower (Proxmox VE / K3s VM)`, `K3s Control Plane & Guardrails`, `M73 #1 (Debian + PostgreSQL)`.
Interfaces: `gitleaks` Git hooks & `.env.example` secret template (`D-003`, `R-005`); Mid-Tower Proxmox/K3s VM provisioning script & `kube-reserved=512Mi` node config (`D-001`, `D-009`, `R-015`); M73 #1 Postgres TCP/5432 endpoint (`D-001`, `R-001`).
Not in this slice: Kyverno and default-deny NetworkPolicies (`S-002`), Garage S3 and DB backups (`S-003`), decoupling or deploying `SpringfieldTalentPipeline_test/` (`S-004`, `S-005`), FOCUS billing (`S-006`).

## S-002 Enforce Kyverno FinOps labels and default-deny internal network isolation

Builds: Installs `Kyverno` on K3s and applies a `ClusterPolicy` rejecting workloads in non-system namespaces missing non-empty `app`, `owner`, or `env` labels while exempting `kube-system`, `kube-public`, `kube-node-lease`, `kyverno`, and `sablier` (`R-007`); applies default-deny ingress/egress `NetworkPolicy` manifests per workload namespace with explicit allowlists (`apps` -> M73 #1 TCP/5432 + cluster DNS) and configures host `ufw` allowlists on M73 #1, M73 #2 (template/applied at `S-003`), and Proxmox management (`R-006`).
Touches: `Control & Repo`, `K3s Control Plane & Guardrails`, `M73 #1 (Debian + PostgreSQL)`, `Mid-Tower (Proxmox VE / K3s VM)`.
Interfaces: Kyverno `ClusterPolicy` `require-finops-labels` (`R-007`); K3s `NetworkPolicy` default-deny + allowlists and host `ufw` policy profiles (`D-002`, `R-006`).
Not in this slice: `Garage` S3 deployment (`S-003`), `SpringfieldTalentPipeline` deployment (`S-005`), `ResourceQuota` memory ceiling testing and `Sablier` (`S-009`).

## S-003 Stand up `Garage` S3 on M73 #2 and daily `pg_dump` backups with 7-day purge

Builds: Delivers bare-metal runbook and setup script for M73 #2 (Debian + `Garage` single-node `systemd` service with metadata on 1TB internal HDD, data on 8TB USB HDD, `ufw` allowlist, access keys, and buckets `sanford-backups` and `sanford-finops`) (`R-004`); installs M73 #1 `systemd` timer `pg-backup.timer` running `pg_dump -Fc` to `pg_<db>_YYYYMMDDTHHMMSSZ.dump`, uploading via AWS CLI to `sanford-backups`, purging objects >7 days only after verified upload, and emitting structured JSON logs on success or failure (`R-003`).
Touches: `Control & Repo`, `M73 #2 (Debian + Garage S3)`, `M73 #1 (Debian + PostgreSQL)`.
Interfaces: `Garage` S3 API TCP/3900 (`sanford-backups`, `sanford-finops` buckets; `D-004`, `R-004`, `DC-01`, `DC-02`); `pg-backup.service`/`pg-backup.timer` artifact naming and JSON log contract (`D-005`, `R-003`, `DC-01`).
Not in this slice: FOCUS 1.5 dataset generation (`S-006`), simulated S3/Postgres cost probes (`S-008`), `pgBackRest` PITR (`DESIGN.md` Rejected).

## S-004 Spike `SP-001`: decouple gitignored `SpringfieldTalentPipeline_test/` from bundled Postgres

Builds: Executes `SP-001` strictly inside the gitignored local copy `SpringfieldTalentPipeline_test/` (leaving the public `SpringfieldTalentPipeline` repo untouched and self-contained) to decouple bundled Postgres so it targets an external PostgreSQL host, build the decoupled container image, and verify HTTP 200 live-DB behavior plus non-200 failure behavior when Postgres is unreachable (`R-001`).
Touches: `Control & Repo` (spike notes, container build/config docs; `SpringfieldTalentPipeline_test/` stays untracked).
Interfaces: `SpringfieldTalentPipeline` runtime contract (`SP-001`, `R-001`, `R-006`): decoupled container image tag, HTTP listen port, Postgres connection env vars, schema migration/seed command, and DB-backed health/content route.
Not in this slice: Modifying the public `SpringfieldTalentPipeline` repo (self-contained), deploying `SpringfieldTalentPipeline` onto K3s (`S-005`), FOCUS billing (`S-006`).

## S-005 Deploy decoupled `SpringfieldTalentPipeline` on K3s connected to M73 #1 Postgres

Builds: Loads/pushes the decoupled `SpringfieldTalentPipeline` container image built from `SpringfieldTalentPipeline_test/`, runs its schema migration/seed against M73 #1 Postgres, and deploys it in namespace `apps` with mandatory `app`/`owner`/`env` labels (`R-007`), out-of-band K8s Secret DB credentials (`R-005`), `NetworkPolicy` allowlist to M73 #1:5432 (`R-006`), and Traefik Ingress serving live database content over LAN (`R-001`).
Touches: `Control & Repo`, `K3s Control Plane & Guardrails` (Traefik Ingress), `K3s Workloads (apps)`, `M73 #1 (Debian + PostgreSQL)`.
Interfaces: Traefik Ingress HTTP endpoint and K8s Secret DB env vars for `SpringfieldTalentPipeline` (`R-001`, `SP-001`, `D-003`); `apps` `NetworkPolicy` allowlist to M73 #1 TCP/5432 (`D-002`, `R-006`).
Not in this slice: Committing `SpringfieldTalentPipeline_test/` to Git (`R-005` / public-repo boundary), FOCUS billing (`S-006`), `Sablier` scale-to-zero (`S-009`), public HTTPS exposure (`later` / withdrawn `R-002`).

## S-006 Export 14-column FOCUS 1.5 compute Parquet dataset to `Garage` and query per-app costs in DuckDB

Builds: Implements Python compute usage collector/validator in namespace `finops` (with explicit `NetworkPolicy` egress to K3s API and M73 #2 `Garage`) that reads labeled pod CPU/memory requests (including `SpringfieldTalentPipeline`), applies fixed USD proxy rates ($0.04/vCPU-hr, $0.005/GiB-hr), validates non-empty/well-formed input (aborting atomically with structured JSON error on failure), and writes immutable 14-column FOCUS 1.5 Parquet files to `s3://sanford-finops/focus/v1.5/dt=YYYY-MM-DD/focus_<ts>.parquet` (`R-008`); installs DuckDB CLI and ships parameterized SQL query returning total USD cost grouped by `app` tag (`R-009`).
Touches: `Control & Repo`, `K3s Workloads (finops / DuckDB CLI)`, `M73 #2 (Debian + Garage S3)`.
Interfaces: FOCUS 1.5 14-column Parquet schema and S3 path (`D-006`, `R-008`, `DC-02`); DuckDB `httpfs` per-app cost query CLI script (`D-006`, `R-009`, `DC-02`); `finops` namespace `NetworkPolicy` egress rule (`D-002`, `R-006`).
Not in this slice: Postgres/S3 simulated unit costs and AI token ingestion (`S-008`), JupyterLab notebook UI (`S-010`), Prometheus/OpenCost (`DESIGN.md` Rejected).

## S-007 Provision spare RPi3 out-of-band DNS (`dnsmasq`), remote admin (`Tailscale`), and uptime monitor (`Gatus`)

Builds: Delivers bare-metal runbook and idempotent setup script for the spare 1GB RPi3 (strictly leaving the existing `Force_Balance_Pipeline` RPi3 untouched): Raspberry Pi OS Lite + `dnsmasq` serving `*.sanford.lab` locally independent of Mid-Tower power (`R-010`), `Tailscale` subnet router advertising the LAN management CIDR with no router port forwarding (`R-011`), and `Gatus` monitoring cluster/Postgres/Garage endpoints with configurable webhook/`ntfy` outage alerts (`R-012`).
Touches: `Control & Repo`, `Spare RPi3 (dnsmasq / Tailscale / Gatus)`.
Interfaces: `dnsmasq` DNS TCP/UDP 53 (`*.sanford.lab`; `D-007`, `R-010`); `Tailscale` subnet router LAN CIDR (`D-007`, `R-011`); `Gatus` endpoint health config & webhook alert payload (`D-007`, `R-012`).
Not in this slice: Public internet HTTPS exposure (`later` / withdrawn `R-002`), modifying existing `Force_Balance_Pipeline` RPi3 (`non_goals`), Uptime Kuma/Pi-hole (`DESIGN.md` Rejected).

## S-008 Extend FOCUS 1.5 pipeline with Postgres/S3 simulated unit costs and tagged AI token attribution

Builds: Extends the `S-006` Python FOCUS 1.5 exporter with read-only Postgres database size probes ($0.05/hr + $0.115/GiB-mo), `Garage` bucket byte usage probes ($0.023/GiB-mo), and a `DC-03` CSV/JSON AI token spend ingestor validating required `app`, `timestamp`/`period`, `token_quantity`, and `cost` fields (rejecting malformed/untagged records with a structured JSON error while preserving prior datasets), writing unified multi-resource FOCUS 1.5 Parquet rows queryable by `app` in DuckDB (`R-013`).
Touches: `Control & Repo`, `K3s Workloads (finops / DuckDB CLI)`, `M73 #1 (Debian + PostgreSQL)`, `M73 #2 (Debian + Garage S3)`.
Interfaces: `DC-03` AI token CSV/JSON input schema (`D-006`, `R-013`, `DC-03`); extended `DC-02` FOCUS 1.5 Parquet rows (`Service Name` values for Compute, Database, Object Storage, AI Tokens; `D-006`, `R-013`, `DC-02`); read-only `finops` -> M73 #1 `NetworkPolicy` rule (`D-002`, `R-006`).
Not in this slice: Hardware wattage TCO tracking (`later` F-10), external AI vendor live billing API polling beyond `DC-03` file drop (`later`).

## S-009 Enable `Sablier` 30-minute idle scale-to-zero and verify 30GB compute memory ceiling

Builds: Deploys `Sablier` in exempt namespace `sablier` wired to K3s `Traefik` Ingress middleware so Deployments labeled `sanford.lab/scalable=true` scale to `0` after 30 idle minutes and wake on HTTP request (`R-014`); applies workload `ResourceQuota` (`requests.memory: 30Gi`) alongside K3s `kube-reserved=512Mi` (`30Gi` node `Allocatable`) and runs a reproducible memory-ceiling verification script proving `29Gi` schedules while an additional `2Gi` pod is rejected/held `Pending` (`R-015`).
Touches: `Control & Repo`, `K3s Control Plane & Guardrails`, `Mid-Tower (Proxmox VE / K3s VM)`.
Interfaces: `Sablier` Traefik middleware & `sanford.lab/scalable=true` label contract (`D-008`, `R-014`); K3s `30Gi` node `Allocatable` and `ResourceQuota` `requests.memory: 30Gi` (`D-009`, `R-015`).
Not in this slice: Non-HTTP scale-to-zero (`DESIGN.md` `D-008`), KEDA/Knative (`DESIGN.md` Rejected), `JupyterLab` (`S-010`).

## S-010 Deploy authenticated `JupyterLab` with DuckDB on K3s

Builds: Deploys single-instance `JupyterLab` (`quay.io/jupyter/minimal-notebook` + `duckdb` Python package) in namespace `notebooks` with FinOps labels (`R-007`), `local-path` PVC on the 1TB SSD for notebook persistence, password/token auth from an out-of-band K8s Secret (`R-005`), `Sablier` 30m scale-to-zero middleware (`R-014`), and explicit `NetworkPolicy` egress to M73 #2 `Garage` S3 so authenticated LAN users query FOCUS 1.5 datasets in DuckDB (`R-016`, `R-009`).
Touches: `Control & Repo`, `K3s Workloads (notebooks)`, `K3s Control Plane & Guardrails`, `M73 #2 (Debian + Garage S3)`.
Interfaces: `JupyterLab` Traefik Ingress & Secret-injected auth token/password (`D-010`, `D-003`, `R-016`); `local-path` PVC mount `/home/jovyan/work` (`D-010`, `R-016`); `notebooks` `NetworkPolicy` egress to M73 #2 TCP/3900 (`D-002`, `R-006`, `R-009`); `Sablier` scaling annotation (`D-008`, `R-014`).
Not in this slice: Multi-user `JupyterHub` (`DESIGN.md` Rejected), Databricks notebooks (`non_goals` F-13), public internet exposure (`later`).

## Gate report (2026-12-16)

1. pass: All 15 active R-IDs (`R-001`, `R-003`–`R-016`) appear in slices `S-001`–`S-010` (`R-002` withdrawn).
2. pass: All 10 slices trace directly to active R-IDs.
3. pass: All 10 design decisions (`D-001`–`D-010`) have `Basis: ACTUAL` and explicit traces.
4. pass: Zero blocking open questions remain; `SpringfieldTalentPipeline_test/` decoupling is captured in `SP-001` (`S-004`).
5. pass: All 16 constraints from `SPEC.md` v0.4 appear verbatim with basis in `AGENTS.md`.
6. pass: No slice is size `L` (`6 S` + `4 M` = `7.0` sessions, within `SPEC.md` v0.4 appetite of 6–7 sessions / 65h max).
7. na: Situation is `greenfield` (no `to_delete` or `invariants_to_preserve` items).
8. pass: `docs/ENGINEERING_LOG.md` opened with `log_standard@2` header, `DECISION` entries `L-001`–`L-010`, and `PLAN_CHANGE` entries `L-011` (superseded by `L-012`) and `L-012`.
9. pass: Every slice has a full detail block and every `Interfaces` line cites explicit `D-ID`, `R-ID`, or `DC-ID` contracts.
Summary: Designed and planned all 15 active requirements (`8` Must, `7` Should) across 10 architecture decisions (`D-001`–`D-010`), 1 spike (`SP-001`), and 10 vertical slices (`S-001`–`S-010`, 7.0 sessions; core mini-cloud `S-001`–`S-003` built before decoupling/deploying gitignored `SpringfieldTalentPipeline_test/` in `S-004`–`S-005` and FOCUS billing in `S-006`). Deferred items remain in `SPEC.md` `<later>` (`F-10`, `F-11`, `F-12`, withdrawn `R-002`).

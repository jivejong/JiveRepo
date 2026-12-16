# DESIGN: Fred Sanford Memorial Data Center (SPEC version: 0.4)

## Shape

- **Control & Repo (GitHub + workstation):** Bare-metal runbooks, idempotent Bash scripts, K8s manifests, Python FOCUS 1.5 ETL, DuckDB SQL queries, and `gitleaks` hooks; zero plaintext secrets (`D-001`, `D-003`).
- **Mid-Tower (Proxmox VE, ext4/LVM-thin, 32GB RAM, 1TB SSD + 3TB HDD):** Runs one `30.5GiB` Debian VM hosting single-node `K3s` (`kube-reserved=512Mi` -> `30Gi` Allocatable + `ResourceQuota` ceiling, `D-009`).
- **K3s Control Plane & Guardrails:** Built-in `Traefik` Ingress + `Sablier` scale-to-zero (`D-008`), built-in `kube-router` default-deny `NetworkPolicy` (`D-002`), and `Kyverno` requiring non-empty `app`/`owner`/`env` labels on all non-system namespaces (`apps`, `finops`, `notebooks`; exempt: `kube-system`, `kube-public`, `kube-node-lease`, `kyverno`, `sablier`).
- **K3s Workloads:** `SpringfieldTalentPipeline` (`apps`, `R-001`), Python FOCUS 1.5 exporter (`finops`, `D-006`), `JupyterLab` + DuckDB with `local-path` PVC (`notebooks`, `D-010`), and DuckDB CLI (`R-009`).
- **M73 #1 (Debian + PostgreSQL, 16GB RAM, 256GB SSD):** Dedicated Postgres with host `ufw` allowing TCP/5432 only from authorized compute CIDR (`D-002`) and a daily `systemd` `pg_dump` timer pushing to M73 #2 (`D-005`).
- **M73 #2 (Debian + Garage S3, 8GB RAM, 1TB HDD metadata + 8TB USB HDD data):** Single-node S3-compatible store for `DC-01` backups and `DC-02` FOCUS Parquet datasets, gated by `ufw` and S3 access keys (`D-002`, `D-004`).
- **Spare RPi3 (Raspberry Pi OS Lite, 1GB RAM; existing RPi3 untouched):** Native `dnsmasq` local DNS, `Tailscale` subnet router, and `Gatus` uptime monitor + alerting (`D-007`).
- **Data Flows:** LAN client -> RPi3 `dnsmasq` -> K3s `Traefik`/`Sablier` -> App -> M73 #1 Postgres; M73 #1 `pg_dump` -> M73 #2 `Garage`; K3s API + Postgres/Garage probes + `DC-03` AI token drops -> Python validator -> M73 #2 Parquet -> DuckDB / `JupyterLab`.

## Decisions

### D-001 Bare-metal provisioning and repo deliverable model

Decision: Provision all four bare-metal hosts via step-by-step operator runbooks paired with idempotent Bash scripts and declarative Kubernetes manifests.
Options: B (Ansible + Terraform), higher setup/debugging overhead against the 4-session Must MVP budget | C (manual CLI runbooks only), fragile and hard to re-verify across sessions.
Why: Satisfies the bare-metal starting state and the operator's educational runbook-plus-commands workflow with minimal toolchain dependencies inside the 65-hour (6-7 session; Must MVP 4-session) appetite.
Basis: ACTUAL
Traces: R-001, R-003, R-004, R-010, R-011, R-012 | constraint: Appetite 65 hours maximum (6-7 sessions; Must MVP 4 sessions)
Revisit when: Host count grows beyond 5 physical nodes or repeated OS rebuilds cause manual drift.
Status: active

### D-002 Internal network isolation via K3s kube-router and host ufw

Decision: Enforce default-deny internal networking using K3s built-in `kube-router` `NetworkPolicy` rules per namespace combined with host-level `ufw` allowlists on M73 #1, M73 #2, and Proxmox.
Options: B (Cilium eBPF CNI), higher RAM usage and setup complexity with no L7 policy requirement | C (Calico CNI), extra control-plane components unnecessary on a single-node K3s cluster.
Why: Blocks unauthorized pods from reaching Postgres, Garage S3, and management interfaces (`R-006`) without adding a third-party CNI daemonset.
Basis: ACTUAL
Traces: R-006, R-001, R-016 | constraint: Mid-Tower runs K3s; dedicated M73 #1 Postgres and M73 #2 S3
Revisit when: Workloads require L7 HTTP path/FQDN egress filtering or multi-node encrypted overlay networking.
Status: active

### D-003 Secret-free public repo and out-of-band runtime secrets

Decision: Enforce zero plaintext secrets in Git via `gitleaks` (pre-commit, pre-push, and history scan) and deliver runtime credentials from untracked local `.env` / K8s Secret manifests documented by tracked `*.example` templates.
Options: B (`gitleaks` + `SOPS`/`age`), adds key backup and encrypt/decrypt workflow overhead | C (`gitleaks` + Sealed Secrets), adds an in-cluster controller and does not cover non-K8s hosts (M73 #1/#2, RPi3).
Why: Meets `R-005` and the pre-push secret-scanning constraint across all four hosts with minimal operational surface.
Basis: ACTUAL
Traces: R-005, R-001, R-003, R-004, R-016 | constraint: Public repository; pre-push secret-scanning check
Revisit when: Multiple operators need Git-versioned encrypted secret sync or GitOps automation is introduced.
Status: active

### D-004 Single-node Garage S3 storage on M73 #2

Decision: Run `Garage` (single-node Rust binary via `systemd` on Debian) on M73 #2 with metadata on the 1TB internal HDD and object data on the 8TB external USB HDD.
Options: B (MinIO CE), upstream stripped the free admin UI and shifted focus away from Community Edition | C (SeaweedFS), requires managing 3-4 cooperating daemons for one node.
Why: Provides open-source S3-compatible storage (`R-004`) compatible with AWS CLI and DuckDB `httpfs` inside M73 #2's 8GB RAM (~50MB footprint).
Basis: ACTUAL
Traces: R-004, R-003, R-008, DC-01, DC-02 | constraint: M73 #2 8GB RAM, 1TB HDD + 8TB USB HDD; open-source only
Revisit when: Native S3 server-side lifecycle policies, multi-node replication, or S3 Object Lock are required.
Status: active

### D-005 Local systemd pg_dump backup timer on M73 #1

Decision: Schedule daily backups via a `systemd` timer on M73 #1 running `pg_dump -Fc`, uploading to M73 #2 `Garage` via AWS CLI, purging backups older than 7 days only after a verified upload, and writing structured JSON logs.
Options: B (K3s `CronJob`), fails if Mid-Tower/K3s is powered off and widens cluster network policy | C (`pgBackRest` WAL archiving), unnecessary complexity for daily logical backups under 100GB.
Why: Keeps backup execution independent of compute node uptime and guarantees prior backup artifacts remain intact on S3 failure (`R-003`, `DC-01`).
Basis: ACTUAL
Traces: R-003, DC-01 | constraint: M73 #1 dedicated Postgres; <100GB data volume
Revisit when: Point-in-time recovery (PITR) or database size exceeding 100GB makes logical `pg_dump` too slow.
Status: active

### D-006 Python FOCUS 1.5 Parquet exporter and DuckDB query pipeline

Decision: Collect compute pod requests/labels via the K3s API, Postgres/Garage storage usage probes, and validated `DC-03` CSV/JSON AI token inputs in a Python exporter that atomically writes immutable 14-column FOCUS 1.5 Parquet files (`DC-02`) to `Garage` using fixed USD proxy rates ($0.04/vCPU-hr, $0.005/GiB-hr, $0.05/hr + $0.115/GiB-mo DB, $0.023/GiB-mo S3, actual AI USD), queried per `app` tag via DuckDB `httpfs`.
Options: B (Prometheus + OpenCost + Python ETL), adds ~1.5-2GB RAM and 3 heavy components while still requiring custom FOCUS 1.5, DB/S3, and AI token ETL | C (raw JSON dumps + DuckDB transform-on-read), weakens atomic pre-write validation needed by `R-008` and `R-013`.
Why: Satisfies `R-008`, `R-009`, and `R-013` with exact 14-column schema validation, clean abort-on-error semantics, minimal RAM, and direct FinOps visibility.
Basis: ACTUAL
Traces: R-008, R-009, R-013, R-007, DC-02, DC-03 | constraint: Mid-Tower runs K3s and DuckDB; <100GB volume; Appetite 65 hours maximum (6-7 sessions; Must MVP 4 sessions)
Revisit when: Sub-minute actual CPU/memory utilization billing (instead of scheduled requests) is required.
Status: active

### D-007 Out-of-band RPi3 stack (dnsmasq, Tailscale, Gatus)

Decision: Run native `dnsmasq` (local DNS), `Tailscale` subnet router (free personal tier, portless remote admin), and `Gatus` (Go uptime monitor with configurable webhook/`ntfy` outage alerts) via `systemd` on Raspberry Pi OS Lite on the spare RPi3.
Options: B (`dnsmasq` + `Tailscale` + `Uptime Kuma` in Docker), adds ~250-350MB RAM overhead on a 1GB Pi | C (`Pi-hole` + `Cloudflare Tunnel` + `Uptime Kuma`), heavier RAM (~400-500MB) and lacks L3 subnet access to all management interfaces.
Why: Fits comfortably under 100MB RAM on the 1GB spare RPi3, resolves LAN hostnames when the Mid-Tower is off (`R-010`), provides zero-port-forward remote admin (`R-011`), and monitors/alerts on outages (`R-012`) at $0/month.
Basis: ACTUAL
Traces: R-010, R-011, R-012 | constraint: Spare RPi3 1GB RAM; $0/month; existing RPi3 untouched
Revisit when: Self-hosted VPN coordination without Tailscale's free control plane is required or RPi3 is upgraded.
Status: active

### D-008 Idle scale-to-zero via K3s Traefik and Sablier

Decision: Use K3s built-in `Traefik` Ingress paired with `Sablier` (Go daemon + Traefik middleware plugin) to scale Deployments labeled `sanford.lab/scalable=true` down to `0` after 30 consecutive idle minutes and start them on the next HTTP request.
Options: B (`KEDA` + `KEDA HTTP Add-on`), adds 3-4 pods, CRDs, and an extra HTTP interceptor | C (`Knative Serving`), excessive RAM and operational complexity for a single-node lab.
Why: Meets `R-014` with <50MB RAM and native integration into K3s's default ingress controller.
Basis: ACTUAL
Traces: R-014, R-016 | constraint: K3s on Mid-Tower; open-source only; Appetite 65 hours maximum (6-7 sessions; Must MVP 4 sessions)
Revisit when: Non-HTTP (TCP/queue/WebSocket-idle) workloads require scale-to-zero.
Status: active

### D-009 Proxmox 30.5GiB K3s VM and 30Gi memory ceiling

Decision: Install Proxmox VE on ext4/LVM-thin (no ZFS ARC) on the 1TB SSD, allocate a single `30.5GiB` Debian VM for K3s with `kube-reserved=512Mi` (`30Gi` node `Allocatable`) plus a `30Gi` workload `ResourceQuota` on `requests.memory`, and run DuckDB CLI inside the K3s VM/containers.
Options: B (same VM + custom Kyverno JMESPath cluster-sum policy), adds custom aggregation policy code where native Kubernetes `Allocatable` and `ResourceQuota` already enforce `R-015`.
Why: Satisfies `R-015` literally (`29GB` scheduled + `2GB` submitted is rejected or held `Pending` rather than exceeding `30GB`) using standard Kubernetes controls on the 32GB Mid-Tower.
Basis: ACTUAL
Traces: R-015 | constraint: Mid-Tower 32GB RAM running Proxmox, K3s, and DuckDB
Revisit when: Additional concurrent Proxmox VMs are added to the Mid-Tower or actual resident workload RAM approaches 28GB.
Status: active

### D-010 Single-instance JupyterLab Deployment with DuckDB on K3s

Decision: Deploy a single-instance `JupyterLab` K3s Deployment (`quay.io/jupyter/minimal-notebook` with `duckdb` installed) backed by a `local-path` PVC on the 1TB SSD, password/token authentication via an out-of-band K8s Secret, mandatory FinOps labels, `Sablier` 30m scale-to-zero, and explicit `NetworkPolicy` egress to M73 #2 `Garage` S3.
Options: B (`JupyterHub` Helm chart), adds hub/proxy/spawner overhead and duplicates `Sablier` idle culling | C (`Marimo`), does not run standard `.ipynb` Jupyter notebooks natively.
Why: Satisfies `R-016` while reusing every platform guardrail (`R-005`, `R-006`, `R-007`, `R-009`, `R-014`) with one Deployment and one PVC.
Basis: ACTUAL
Traces: R-016, R-005, R-006, R-007, R-009, R-014 | constraint: K3s + DuckDB on Mid-Tower; open-source only
Revisit when: More than two concurrent users need isolated workspaces or separate kernel permissions.
Status: active

## Spikes

### SP-001 SpringfieldTalentPipeline external Postgres decoupling contract

Blocks: R-001 / R-006 (exact container image tag, HTTP port, DB connection env vars, schema bootstrap command, and DB-unreachable error route)
Timebox: one session (<= 2 hours)
Exit: Working strictly inside the gitignored local copy `SpringfieldTalentPipeline_test/` (leaving the public `SpringfieldTalentPipeline` repo untouched and self-contained), documented runtime contract containing: (1) decoupled container image/Dockerfile build command without bundled Postgres, (2) HTTP listen port and DB-backed verification route, (3) Postgres connection env vars and schema migration/seed command, (4) confirmed non-200 error response when Postgres is unreachable, and (5) `git status` confirming the local app folder is ignored.
Result: (filled when done)

## Assumptions

- **LAN static IP addressing:** Operator assigns static DHCP reservations on the home router for the 4 hosts (Proxmox/K3s VM, M73 #1, M73 #2, spare RPi3) and records them in untracked local `.env` config; assumed because home LAN topology is operator-controlled.
- **Kyverno system-namespace exemptions:** `kube-system`, `kube-public`, `kube-node-lease`, `kyverno`, and `sablier` are exempt from `R-007` FinOps label enforcement; all workload namespaces (`apps`, `finops`, `notebooks`) are enforced; assumed to prevent control-plane self-lockout while enforcing `R-007`.
- **Gatus outage alert sink:** `Gatus` uses a configurable webhook (testable via local HTTP webhook sink or free `ntfy.sh` topic via untracked secret); assumed to satisfy `R-012` at $0/month without paid SaaS.

## Open questions

None blocking design (all unknowns either resolved with user or isolated in `SP-001`).

## Rejected (do not revisit without new evidence)

- **Ansible + Terraform host provisioning:** Excessive tooling overhead for 4 bare-metal hosts within the 4-session Must MVP budget (`D-001`).
- **Cilium / Calico CNI:** Extra RAM and operational complexity unnecessary when K3s `kube-router` + host `ufw` satisfies `R-006` (`D-002`).
- **SOPS / Sealed Secrets:** Extra key-management or in-cluster controller overhead unnecessary for a single-operator lab (`D-003`).
- **MinIO CE / SeaweedFS:** Upstream CE UI/maintenance regression (MinIO) and multi-daemon overhead (SeaweedFS) on an 8GB single node (`D-004`).
- **Prometheus + OpenCost stack:** ~1.5-2GB RAM and 3 extra services while still needing custom FOCUS 1.5, Postgres/S3, and AI token ETL (`D-006`).
- **Pi-hole / Cloudflare Tunnel / Uptime Kuma on RPi3:** Excessive RAM footprint on a 1GB RPi3 and lack of L3 subnet routing (`D-007`).
- **KEDA HTTP Add-on / Knative Serving:** Unnecessary CRDs and control-plane footprint compared to `Traefik` + `Sablier` (`D-008`).
- **JupyterHub / Marimo:** Unnecessary multi-user hub complexity or non-`.ipynb` format (`D-010`).

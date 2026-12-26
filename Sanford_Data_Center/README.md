# Fred Sanford Memorial Data Center

A mini cloud built from hardware other people were done with. It runs at home, with no recurring cloud bill.

## Description

The goal is a local platform that hosts portfolio apps and teaches platform engineering and FinOps from bare metal. The first app is SpringfieldTalentPipeline, served over the home network against its own database server.

The plan includes a K3s cluster, a dedicated PostgreSQL server, S3-compatible object storage with automated backups, required cost-allocation labels on workloads and a FOCUS 1.5 cost dataset you can query per app.

The build goes in ten slices. Only the first has code so far.

| Slice | Delivers | Status |
| --- | --- | --- |
| S-001 | Secret-scanning guards, Proxmox and the K3s VM, PostgreSQL server | Written, not yet verified on the hardware |
| S-002 | Required labels and default-deny network policy | Planned |
| S-003 | Object storage and daily database backups | Planned |
| S-004 | Separating SpringfieldTalentPipeline from its bundled database | Planned |
| S-005 | SpringfieldTalentPipeline on the cluster | Planned |
| S-006 | Compute cost export and per-app query | Planned |
| S-007 | Local DNS, remote admin and uptime monitoring | Planned |
| S-008 | Database, storage and AI token costs | Planned |
| S-009 | Idle scale-to-zero and a memory ceiling | Planned |
| S-010 | JupyterLab with DuckDB | Planned |

This is a project that embodies my career: PC Tech → Network Admin → Network Engineer → Web Developer → Full Stack Developer → Data Engineer → AI/ML Engineer.

## Design/Architecture

This is the planned design. Apart from the S-001 scripts, none of it is built.

| Host | Hardware | Role |
| --- | --- | --- |
| Mid-Tower PC | i5, 32GB RAM, 1TB SSD, 3TB HDD | Proxmox, a single-node K3s VM and DuckDB |
| Lenovo Tiny M73 #1 | i5, 16GB RAM, 256GB SSD | Dedicated PostgreSQL server |
| Lenovo Tiny M73 #2 | i5, 8GB RAM, 1TB HDD, 8TB USB HDD | S3-compatible storage (Garage) |
| Spare Raspberry Pi 3 | 1GB RAM | DNS, remote admin and monitoring (dnsmasq, Tailscale, Gatus) |

```mermaid
flowchart LR
    Client["Home network client"]
    Pi["Spare Pi 3<br/>DNS + monitoring"]
    subgraph Tower["Mid-Tower: K3s"]
        App["SpringfieldTalentPipeline"]
        Cost["Cost exporter"]
        Notebook["JupyterLab + DuckDB"]
    end
    DB[("M73 #1<br/>PostgreSQL")]
    S3[("M73 #2<br/>Garage S3")]

    Client -.->|name lookup| Pi
    Client --> App
    App --> DB
    DB -->|daily backup| S3
    Cost -->|FOCUS 1.5 Parquet| S3
    Notebook --> S3
```

[DESIGN.md](docs/KICKOFF/DESIGN.md) records each choice and what it rejected.

## Quick start

Run these from the repository root in Git Bash or another Bash shell.

1. Copy the settings template, then edit it with your LAN addresses, SSH public key path and a database password:
   ```bash
   cp Sanford_Data_Center/.env.example Sanford_Data_Center/.env
   ```
2. Install the secret-scanning Git hooks. They apply to the whole repository, and any existing hooks still run first:
   ```bash
   bash Sanford_Data_Center/scripts/install-git-hooks.sh
   ```
3. Follow the [S-001 runbook](docs/runbooks/S-001-infra-walking-skeleton.md) to set up Proxmox, K3s and PostgreSQL.

## Requirements

- The Mid-Tower and M73 #1 for S-001; the other hosts come with later slices
- Git and a Bash shell
- `gitleaks` v8 or later
- `kubectl`, for verification
- Python 3, for the unit tests

## Configuration

Settings live in an untracked `.env` file. `.env.example` is the template.

| Variable | Purpose |
| --- | --- |
| `K3S_VM_IP` | Address of the K3s VM |
| `K3S_VM_GATEWAY` | Gateway for the K3s VM |
| `K3S_VM_DNS` | DNS server for the K3s VM |
| `K3S_VM_CIDR` | Address range allowed to reach PostgreSQL |
| `K3S_VM_SSH_PUBKEY_PATH` | SSH public key installed on the VM |
| `POSTGRES_HOST_IP` | Address of the PostgreSQL server |
| `POSTGRES_APP_DB` | Application database name |
| `POSTGRES_APP_USER` | Application database user |
| `POSTGRES_APP_PASSWORD` | Application database password |

## Tests

The unit tests check the repository files and need no hardware:

```bash
python -m unittest discover -s Sanford_Data_Center/tests
```

After the runbook, this script checks the real thing: a secret scan, a ready K3s node and a database query from inside the cluster. It needs `gitleaks`, `kubectl` and your kubeconfig.

```bash
bash Sanford_Data_Center/scripts/verify-s001.sh
```

## Layout

| Path | Contents |
| --- | --- |
| `scripts/` | Setup, verification and Git hook scripts |
| `k8s/` | Kubernetes manifests |
| `tests/` | Unit tests |
| `docs/runbooks/` | Step-by-step operator instructions |
| `docs/` | Design, plan and engineering log |

## Skills and Technologies Demonstrated

- **Bash provisioning:** scripts for Proxmox, K3s and PostgreSQL setup, written to be safe to rerun.
- **Secret hygiene:** `gitleaks` pre-commit and pre-push hooks, and credentials kept out of Git.
- **Design before build:** a gated spec, recorded decisions with rejected options, and a sliced plan.

## Notes

- Public internet access to the app is deferred. Local hosting of Databricks-native notebooks and T-SQL scripts is out of scope.
- The project has a second Raspberry Pi 3 that already has a job. It stays untouched.
- More detail: [SPEC.md](SPEC.md), [DESIGN.md](docs/KICKOFF/DESIGN.md), [PLAN.md](docs/KICKOFF/PLAN.md) and the [engineering log](docs/ENGINEERING_LOG.md).

## Attribution

Released under the [MIT License](../LICENSE).

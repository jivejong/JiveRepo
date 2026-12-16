# Runbook: S-001 Infrastructure Walking Skeleton

Traces: `R-001`, `R-005`, `D-001`, `D-003`, `D-009`

## 1. LAN Static DHCP Reservations

Reserve fixed LAN IPs on your router and copy `.env.example` to untracked `Sanford_Data_Center/.env`:

```bash
cp Sanford_Data_Center/.env.example Sanford_Data_Center/.env
# Edit Sanford_Data_Center/.env with your LAN IPs, SSH pubkey path, and a strong POSTGRES_APP_PASSWORD
```

| Host | Role | Example IP |
| ---- | ---- | ---------- |
| Mid-Tower Proxmox | Hypervisor (`ext4`/`LVM-thin`, no ZFS) | `192.168.1.10` |
| `sanford-k3s` VM | Single-node K3s (`30.5GiB` RAM, `30Gi` Allocatable) | `192.168.1.11` |
| M73 #1 | Dedicated PostgreSQL server | `192.168.1.12` |

## 2. Workstation Secret-Scanning Guards (`R-005`)

Install `gitleaks` v8+ (for example via `winget install Gitleaks.Gitleaks` on Windows or your OS package manager), then install the repository hooks from Git Bash:

```bash
bash Sanford_Data_Center/scripts/install-git-hooks.sh
gitleaks detect --source . --redact
```

Verify staged/push secret rejection with a temporary untracked file (do not commit the secret):

```bash
printf 'DUMMY_KEY=%s%s\n' 'AKIA' 'IOSFODNN7EXAMPLE' > .tmp_secret_probe
git add -f .tmp_secret_probe
git commit -m "test: probe hook"   # MUST fail via pre-commit gitleaks
git reset HEAD .tmp_secret_probe
rm -f .tmp_secret_probe
```

## 3. Mid-Tower Proxmox VE & K3s VM (`D-001`, `D-009`)

1. Install Proxmox VE on the Mid-Tower 1TB SSD using **ext4 / LVM-thin** (do **not** select ZFS).
2. Copy `Sanford_Data_Center/scripts/` and your untracked `.env` to `/root/sanford-s001/` on Proxmox, ensure your SSH public key exists at `K3S_VM_SSH_PUBKEY_PATH`, and run:

```bash
ENV_FILE=/root/sanford-s001/.env bash /root/sanford-s001/scripts/setup-proxmox-k3s-vm.sh
```

3. SSH into the `sanford-k3s` VM (`ssh sanford@<K3S_VM_IP>`), copy `Sanford_Data_Center/scripts/` and `Sanford_Data_Center/k8s/namespaces/apps.yaml`, and install K3s:

```bash
sudo bash /tmp/sanford-s001/scripts/setup-k3s-node.sh
```

4. Copy `/etc/rancher/k3s/k3s.yaml` to your workstation at `Sanford_Data_Center/kubeconfig` (gitignored), replace `127.0.0.1` with `<K3S_VM_IP>`, and `chmod 0600 Sanford_Data_Center/kubeconfig`.

## 4. M73 #1 Dedicated PostgreSQL (`R-001`)

1. Install Debian 12 on Lenovo Tiny M73 #1 (256GB SSD) with static IP `<POSTGRES_HOST_IP>`.
2. Copy `Sanford_Data_Center/scripts/` and untracked `.env` to `/root/sanford-s001/` on M73 #1 and run:

```bash
ENV_FILE=/root/sanford-s001/.env bash /root/sanford-s001/scripts/setup-postgres-m73.sh
```

## 5. S-001 End-to-End Verification (`BD5`)

From your workstation (with `gitleaks`, `kubectl`, and `Sanford_Data_Center/kubeconfig`), run:

```bash
bash Sanford_Data_Center/scripts/verify-s001.sh
```

Expected checks:
- `gitleaks detect --source .` exits `0`.
- `kubectl get nodes` shows `Ready` with ~`30Gi` allocatable memory.
- Temporary `psql` pod in namespace `apps` executes `SELECT 1;` against `<POSTGRES_HOST_IP>:5432` and returns `1`.

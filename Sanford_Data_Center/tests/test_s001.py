import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SCRIPTS = (
    "scripts/lib/common.sh",
    "scripts/hooks/pre-commit",
    "scripts/hooks/pre-push",
    "scripts/install-git-hooks.sh",
    "scripts/setup-proxmox-k3s-vm.sh",
    "scripts/setup-k3s-node.sh",
    "scripts/setup-postgres-m73.sh",
    "scripts/verify-s001.sh",
)


class S001VerificationTests(unittest.TestCase):
    def test_r005_gitignore_excludes_local_secrets(self) -> None:
        lines = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        for expected in (
            "docs/kickoff/handoff.md",
            ".env",
            ".env.*",
            "!.env.example",
            "*.secret.yaml",
            "secrets/",
            "kubeconfig",
            "*.kubeconfig",
        ):
            self.assertIn(expected, lines)
        for protected in ("SPEC.md", "AGENTS.md", "docs/"):
            self.assertNotIn(protected, lines)

    def test_r005_env_example_and_tree_secret_free(self) -> None:
        env_text = (ROOT / ".env.example").read_text(encoding="utf-8")
        required_keys = (
            "K3S_VM_IP",
            "K3S_VM_GATEWAY",
            "K3S_VM_DNS",
            "K3S_VM_CIDR",
            "K3S_VM_SSH_PUBKEY_PATH",
            "POSTGRES_HOST_IP",
            "POSTGRES_APP_DB",
            "POSTGRES_APP_USER",
            "POSTGRES_APP_PASSWORD=CHANGE_ME_",
        )
        for key in required_keys:
            self.assertIn(key, env_text)

        secret_patterns = (
            re.compile("AKIA" + r"[0-9A-Z]{16}"),
            re.compile("-----BEGIN [A-Z ]*PRIVATE KEY" + "-----"),
            re.compile(r"(?:ghp|github_pat)_[A-Za-z0-9_]{20,}"),
        )
        for path in ROOT.rglob("*"):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            content = path.read_text(encoding="utf-8", errors="ignore")
            for pattern in secret_patterns:
                self.assertIsNone(pattern.search(content), f"secret match in {path}")

    def test_r005_gitleaks_hooks_fail_closed(self) -> None:
        for rel in (
            "scripts/hooks/pre-commit",
            "scripts/hooks/pre-push",
            "scripts/install-git-hooks.sh",
        ):
            raw = (ROOT / rel).read_bytes()
            self.assertNotIn(b"\r\n", raw, f"CRLF detected in {rel}")
            text = raw.decode("utf-8")
            self.assertIn("set -euo pipefail", text)
            self.assertIn("gitleaks", text)
            self.assertNotIn("|| true", text)
        pre_commit = (ROOT / "scripts/hooks/pre-commit").read_text(encoding="utf-8")
        pre_push = (ROOT / "scripts/hooks/pre-push").read_text(encoding="utf-8")
        self.assertIn("gitleaks git --staged", pre_commit)
        self.assertIn("gitleaks git --log-opts=", pre_push)

    def test_r001_infra_scripts_and_manifest_contracts(self) -> None:
        for rel in SCRIPTS:
            raw = (ROOT / rel).read_bytes()
            self.assertNotIn(b"\r\n", raw, f"CRLF detected in {rel}")
            text = raw.decode("utf-8")
            self.assertIn("log_json", text)
            if rel != "scripts/lib/common.sh":
                self.assertIn("set -euo pipefail", text)

        ns_yaml = (ROOT / "k8s/namespaces/apps.yaml").read_text(encoding="utf-8")
        self.assertIn("kind: Namespace", ns_yaml)
        self.assertIn("name: apps", ns_yaml)

        contracts = {
            "scripts/setup-proxmox-k3s-vm.sh": ("31232", "--balloon 0", "--max-time 300"),
            "scripts/setup-k3s-node.sh": ("kube-reserved=memory=512Mi", "--timeout=120s"),
            "scripts/setup-postgres-m73.sh": ("scram-sha-256", "PGCONNECT_TIMEOUT=10", "SELECT 1;"),
            "scripts/verify-s001.sh": ("gitleaks detect", "SELECT 1;", "--timeout=120s"),
        }
        for rel, tokens in contracts.items():
            text = (ROOT / rel).read_text(encoding="utf-8")
            for token in tokens:
                self.assertIn(token, text, f"missing '{token}' in {rel}")


if __name__ == "__main__":
    unittest.main()

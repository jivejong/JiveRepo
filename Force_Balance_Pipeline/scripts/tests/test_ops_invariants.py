"""Offline invariant tests for Databricks job definitions (R-026, R-027) and GitHub workflows (R-069)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _uncommented(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return "\n".join(line for line in lines if not line.lstrip().startswith("#"))


def _workflow_jobs(text):
    jobs_section = text.split("\njobs:\n", 1)[1]
    jobs = {}
    current = None
    buf = []
    for line in jobs_section.splitlines():
        match = re.match(r"^  ([a-z0-9_-]+):\s*$", line)
        if match:
            if current is not None:
                jobs[current] = "\n".join(buf)
            current = match.group(1)
            buf = []
            continue
        if current is not None:
            buf.append(line)
    if current is not None:
        jobs[current] = "\n".join(buf)
    return jobs


class OpsInvariantsTests(unittest.TestCase):
    def test_r026_job1_cadence_and_task_order(self):
        bundle = _uncommented(ROOT / "databricks.yml")
        self.assertIn("include:\n  - resources/*.yml", bundle)
        text = _uncommented(ROOT / "resources" / "force_pipeline.job.yml")
        self.assertIn("name: force_pipeline", text)
        self.assertIn('quartz_cron_expression: "0 3 0/2 * * ?"', text)
        self.assertIn("timezone_id: UTC", text)
        ingest_pos = text.index("- task_key: ingest_bronze")
        transform_pos = text.index("- task_key: transform")
        self.assertLess(ingest_pos, transform_pos)
        ingest_block = text[ingest_pos:transform_pos]
        transform_block = text[transform_pos:]
        self.assertIn("notebook_path: Force_Balance_Pipeline/ingest/autoloader_bronze.py", ingest_block)
        self.assertIn("source: GIT", ingest_block)
        self.assertIn("timeout_seconds: 2400", ingest_block)
        self.assertIn("depends_on:\n            - task_key: ingest_bronze", transform_block)
        self.assertIn("project_directory: Force_Balance_Pipeline/warehouse/dbt", transform_block)
        self.assertRegex(transform_block, r'"dbt build\b[^"]*--exclude\b[^"]*gold_sector_baseline[^"]*"')
        self.assertIn("timeout_seconds: 2400", transform_block)
        self.assertTrue((ROOT / "ingest" / "autoloader_bronze.py").is_file())
        self.assertTrue((ROOT / "warehouse" / "dbt" / "dbt_project.yml").is_file())

    def test_r027_job2_daily_baseline_rebuild(self):
        text = _uncommented(ROOT / "resources" / "rebuild_baseline.job.yml")
        self.assertIn("name: rebuild_baseline", text)
        self.assertIn('quartz_cron_expression: "0 40 3 * * ?"', text)
        self.assertIn("timezone_id: UTC", text)
        self.assertIn("project_directory: Force_Balance_Pipeline/warehouse/dbt", text)
        self.assertIn('- "dbt run --select gold_sector_baseline --full-refresh"', text)
        self.assertIn("timeout_seconds: 2400", text)
        self.assertTrue((ROOT / "warehouse" / "dbt" / "models" / "gold" / "gold_sector_baseline.sql").is_file())

    def test_r069_ci_and_docs_workflows_cover_offline_jobs_and_pages(self):
        ci_text = _uncommented(ROOT / ".github" / "workflows" / "ci.yml")
        docs_text = _uncommented(ROOT / ".github" / "workflows" / "docs.yml")
        makefile_text = (ROOT / "Makefile").read_text(encoding="utf-8")
        for name, text in (("ci.yml", ci_text), ("docs.yml", docs_text)):
            with self.subTest(workflow=name):
                self.assertRegex(text, r"(?m)^on:\n  push:\n    branches: \[main\]")
        ci_jobs = _workflow_jobs(ci_text)
        expected_ci = {
            "python": ("test-agent", "test-edge", "test-ingest", "test-intake", "test-scripts"),
            "serving": ("test-serving",),
            "node": ("test-node", "test-dashboard"),
            "dbt": ("check-dbt",),
            "demo": ("demo", "demo-clean", "/api/meta", "deploy_enabled"),
            "pester": (
                "Invoke-Pester",
                "register-agent-task.Tests.ps1",
                "register-bridge-task.Tests.ps1",
                "register-serve-task.Tests.ps1",
            ),
        }
        self.assertEqual(set(ci_jobs), set(expected_ci))
        for job, tokens in expected_ci.items():
            with self.subTest(job=job):
                for token in tokens:
                    self.assertIn(token, ci_jobs[job])
        docs_jobs = _workflow_jobs(docs_text)
        self.assertEqual(set(docs_jobs), {"build", "deploy"})
        self.assertIn("docs-dbt", docs_jobs["build"])
        self.assertIn("static_index.html", docs_jobs["build"])
        self.assertIn("actions/deploy-pages", docs_jobs["deploy"])
        docs_recipe = makefile_text.split("\ndocs-dbt:", 1)[1]
        for dummy in (
            "dummy.example.invalid",
            "/sql/1.0/warehouses/dummy",
            "fbp-docs-dummy-token",
            "fbp-docs-dummy-password",
        ):
            self.assertIn(dummy, docs_jobs["build"])
            self.assertIn(dummy, docs_recipe)
        targets = set(re.findall(r"^([a-zA-Z0-9_-]+):", makefile_text, re.M))
        for target in (
            "test-agent", "test-edge", "test-ingest", "test-intake", "test-scripts",
            "test-serving", "test-node", "test-dashboard", "check-dbt",
            "demo", "demo-clean", "docs-dbt",
        ):
            self.assertIn(target, targets)

    def test_r079_jobs_are_paused_by_default(self):
        for filename in ("force_pipeline.job.yml", "rebuild_baseline.job.yml"):
            with self.subTest(job=filename):
                text = _uncommented(ROOT / "resources" / filename)
                self.assertIn("pause_status: PAUSED", text)
                self.assertNotIn("pause_status: UNPAUSED", text)

    def test_r077_r078_live_runbook_exists_is_linked_and_ordered(self):
        runbook = (ROOT / "docs" / "09-live-runbook.md").read_text(encoding="utf-8")
        self.assertIn("docs/09-live-runbook.md", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("09-live-runbook.md", (ROOT / "docs" / "05-platform-setup.md").read_text(encoding="utf-8"))
        start_body, stop_body = runbook.split("## Stopping the live system", 1)
        start_section = start_body.split("## Starting the live system", 1)[1]
        precheck_positions = [
            start_section.index(key)
            for key in ("DATABRICKS_TOKEN", "BRIDGE_DATABRICKS_CLIENT_SECRET", "GEMINI_API_KEY")
        ]
        start_positions = [
            start_section.index(cmd)
            for cmd in (
                "docker start force-mosquitto",
                "Start-ScheduledTask",
                '"pause_status":"UNPAUSED"',
                "systemctl enable --now force-probe",
            )
        ]
        self.assertLess(max(precheck_positions), min(start_positions))
        self.assertIn("corrective action", start_section.lower())
        for token in ("0 3 0/2 * * ?", "0 40 3 * * ?", "Step 9", "127.0.0.1:8081"):
            self.assertIn(token, start_section)
        for token in (
            "buffer.db",
            "disable --now force-probe",
            "buffer_depth=0",
            "Disable-ScheduledTask",
            "ForceBridge",
            "ForceAgent",
            "ForceServe",
            "force_pipeline",
            "rebuild_baseline",
            "PAUSED",
            "docker stop force-mosquitto",
        ):
            self.assertIn(token, stop_body)


if __name__ == "__main__":
    unittest.main()

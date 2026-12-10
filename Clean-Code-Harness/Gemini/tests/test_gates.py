import json
from pathlib import Path
import tempfile
import unittest

from tests.fixtures import git, init_repo, run_cli, write_files

BASE = {
    "README.md": "i\n", "SPEC.md": "s\n", "src/app.py": "x=1\n", "prompts/04-build.md": "p\n",
    "docs/ENGINEERING_LOG.md": "# Engineering log: p\n", "docs/KICKOFF/PLAN.md": "p\n",
    "docs/KICKOFF/DESIGN.md": "d\n", "docs/KICKOFF/BRAINSTORM.md": "b\n", "docs/KICKOFF/HANDOFF.md": "h\n",
}


class TestGates(unittest.TestCase):
    def _arm(self, project: Path, stage: str, close_out: bool) -> None:
        sf = project / ".harness" / "state.json"
        sf.parent.mkdir(parents=True, exist_ok=True)
        sf.write_text(json.dumps({"active_stage": stage, "status": "READY", "close_out": close_out}), encoding="utf-8")

    def test_R001_stage_write_boundaries(self) -> None:
        cases = [
            ("5a_bad", "5a", False, {"src/app.py": "2\n"}, 1, ("TR1", "src/app.py")),
            ("5a_untracked", "5a", False, {"extra.txt": "u\n"}, 1, ("TR1", "extra.txt")),
            ("5a_log", "5a", False, {"docs/ENGINEERING_LOG.md": "e\n"}, 1, ("TR1", "docs/ENGINEERING_LOG.md")),
            ("5a_close_ok", "5a", True, {"docs/trim/TRIM-REPORT.md": "t\n", "docs/ENGINEERING_LOG.md": "e\n", "docs/CLOSE-OUT.md": "c\n", "README.md": "r\n"}, 0, ()),
            ("5a_close_false", "5a", False, {"docs/CLOSE-OUT.md": "c\n"}, 1, ("TR1", "docs/CLOSE-OUT.md")),
            ("5a_close_bad", "5a", True, {"docs/trim/TRIM-REPORT.md": "t\n", "src/app.py": "2\n"}, 1, ("TR1", "src/app.py")),
            ("6a_ok", "6a", False, {"docs/followup/FOLLOWUP-PLAN.md": "f\n", ".harness/note.txt": "n\n"}, 0, ()),
            ("6a_log", "6a", False, {"docs/ENGINEERING_LOG.md": "e\n"}, 1, ("FR1", "docs/ENGINEERING_LOG.md")),
            ("6a_close_ok", "6a", True, {"docs/followup/FOLLOWUP-PLAN.md": "f\n", "docs/CLOSE-OUT.md": "c\n", "docs/ENGINEERING_LOG.md": "e\n"}, 0, ()),
            ("6a_close_bad", "6a", True, {"SPEC.md": "s2\n", "src/app.py": "2\n"}, 1, ("FR1", "SPEC.md", "src/app.py")),
            ("4_protected", "4", False, {"SPEC.md": "s2\n", "docs/KICKOFF/BRAINSTORM.md": "b2\n"}, 1, ("SPEC.md", "BRAINSTORM.md")),
            ("6b_spec_ok", "6b", False, {"SPEC.md": "s2\n"}, 0, ()),
            ("6b_protected", "6b", False, {"prompts/04-build.md": "p2\n", "docs/KICKOFF/BRAINSTORM.md": "b2\n", "docs/KICKOFF/HANDOFF.md": "h2\n"}, 1, ("prompts/04-build.md", "BRAINSTORM.md", "HANDOFF.md")),
            ("4_plan_nolog", "4", False, {"docs/KICKOFF/PLAN.md": "p2\n", "docs/KICKOFF/DESIGN.md": "d2\n"}, 1, ("PLAN.md", "DESIGN.md")),
            ("4_design_spike", "4", False, {"docs/KICKOFF/DESIGN.md": "d2\n", "docs/ENGINEERING_LOG.md": "## L-001 S\nType: SPIKE\n"}, 0, ()),
        ]
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td), BASE)
            for name, stage, close_out, edits, code, needles in cases:
                with self.subTest(name=name):
                    git(repo, "reset", "--hard", "HEAD")
                    git(repo, "clean", "-fdx")
                    self._arm(repo, stage, close_out)
                    write_files(repo, edits)
                    res = run_cli("--project", str(repo), "check")
                    self.assertEqual(res.returncode, code, res.stderr)
                    self.assertTrue(all(n in res.stderr for n in needles), res.stderr)
        with self.subTest(name="ext_prompt_monorepo"), tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td), {"shared_prompts/04-build.md": "p\n", **{f"proj_a/{k}": v for k, v in BASE.items()}, "proj_b/b.py": "1\n"})
            proj_a = repo / "proj_a"
            self.assertEqual(run_cli("--project", str(proj_a), "start", "4").returncode, 0)
            write_files(repo, {"proj_b/b.py": "2\n", "proj_b/u.txt": "u\n"})
            self.assertEqual(run_cli("--project", str(proj_a), "check").returncode, 0)
            write_files(repo, {"shared_prompts/04-build.md": "dirty\n", "proj_a/SPEC.md": "s2\n"})
            res = run_cli("--project", str(proj_a), "--prompt-dir", str(repo / "shared_prompts"), "check")
            self.assertEqual(res.returncode, 1)
            self.assertTrue("shared_prompts/04-build.md" in res.stderr and "SPEC.md" in res.stderr)

    def test_R010_clean_tree_preflight(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td), {f"proj_a/{k}": v for k, v in BASE.items()} | {"proj_b/app.py": "1\n"})
            proj_a = repo / "proj_a"
            write_files(repo, {"proj_a/src/app.py": "dirty\n"})
            for stage in ("4", "5b", "6b"):
                res = run_cli("--project", str(proj_a), "start", stage)
                self.assertEqual((res.returncode, "R-010" in res.stderr, (proj_a / ".harness/state.json").exists()), (1, True, False))
            git(repo, "checkout", "--", "proj_a/src/app.py")
            write_files(repo, {"proj_a/docs/trim/TRIM-REPORT.md": "t\n", "proj_a/docs/ENGINEERING_LOG.md": "l\n"})
            self.assertEqual(run_cli("--project", str(proj_a), "start", "5b").returncode, 0)
            git(repo, "clean", "-fd", "proj_a/docs/trim")
            write_files(repo, {"proj_a/docs/followup/FOLLOWUP-PLAN.md": "f\n", "proj_b/app.py": "2\n"})
            self.assertEqual(run_cli("--project", str(proj_a), "start", "6b").returncode, 0)
            git(repo, "reset", "--hard", "HEAD")
            git(repo, "clean", "-fd", "proj_a/docs/followup")
            write_files(repo, {"proj_b/app.py": "2\n"})
            self.assertEqual(run_cli("--project", str(proj_a), "start", "4").returncode, 0)

    def test_R006_install_and_monorepo_idempotency(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = init_repo(Path(td), {"proj_a/a.py": "1\n", "proj_b/b.py": "1\n"})
            hook = repo / ".git/hooks/pre-commit"
            hook.parent.mkdir(parents=True, exist_ok=True)
            hook.write_text("#!/bin/sh\necho custom\n", encoding="utf-8")
            bad = run_cli("--project", str(repo / "proj_a"), "install", "--test-cmd", "pytest -q")
            self.assertEqual((bad.returncode, "pre-commit" in bad.stderr, "echo custom" in hook.read_text()), (1, True, True))
            hook.unlink()
            self.assertEqual(run_cli("--project", str(repo / "proj_a"), "install", "--test-cmd", "pytest -q").returncode, 0)
            self.assertEqual(run_cli("--project", str(repo / "proj_b"), "install", "--test-cmd", "unittest").returncode, 0)
            self.assertEqual(json.loads((repo / "proj_a/.harness/state.json").read_text())["test_cmd"], "pytest -q")
            self.assertEqual(json.loads((repo / "proj_b/.harness/state.json").read_text())["test_cmd"], "unittest")
            self.assertIn(".harness/", (repo / ".git/info/exclude").read_text())
            self.assertFalse((repo / ".gitignore").exists())

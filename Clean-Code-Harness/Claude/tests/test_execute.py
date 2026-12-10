import json
import unittest

from tests.repo import COMMIT, git, make_repo, write_files
from tests.test_loglint import LOG
from tests.test_stage4 import PROMPTS, STATE, read_state, run, traced_log
from tests.test_strikes import committed_files

TRIM_REPORT = "### T-001 a\n\n### T-012 b\n\n### TT-007 c\nTied to: T-012\n\n### T-020 d\n"


def batch_repo(*, prefix="", stage="5b", report=TRIM_REPORT, ids=("T-001", "T-012", "TT-007"), extra=None):
    report_path = "docs/trim/TRIM-REPORT.md" if stage == "5b" else "docs/followup/FOLLOWUP-PLAN.md"
    repo = make_repo({}, [{**committed_files(prefix), prefix + report_path: report, **(extra or {})}])
    (repo / ".git/info/exclude").write_text(".harness/\n", encoding="utf-8")  # as install does, so commit_as never commits state
    project = repo / prefix
    write_files(project, {STATE: json.dumps({"approved_ids": list(ids)})})
    run(f"start {stage}", project)
    return repo, project


def commit_as(repo, subject, files):
    write_files(repo, files)
    git(repo, "add", "-A")
    git(repo, *COMMIT[:-1], subject)


def next_line(project):
    return run("next", project, *PROMPTS).stdout.strip()


class ExecuteTest(unittest.TestCase):
    def test_R004_R008_applied_ids_follow_commit_subjects_and_tied_to_lines_and_the_log_commit_ends_the_batch(self):
        repo, _ = batch_repo()
        self.assertRegex(next_line(repo), r"^T-001 .*/05b-trim-execute\.md$")
        commit_as(repo, "trim: T-001 drop wrapper", {"a.txt": "1"})
        commit_as(repo, "trim: T-012 drop checks", {"b.txt": "1"})
        write_files(repo, {LOG: traced_log("S-001")})
        self.assertEqual((run("check", repo, *PROMPTS).returncode, read_state(repo)["status"], next_line(repo)), (0, "READY", "DONE"))
        commit_as(repo, "trim: log L-001 to L-001", {})
        self.assertEqual((run("check", repo, *PROMPTS).returncode, read_state(repo)["status"]), (2, "HANDOFF_REQUIRED"))
        lines = (repo / ".harness/status.log").read_text(encoding="utf-8").splitlines()
        self.assertEqual([line.split(" | ")[3] for line in lines], ["result=FINDING_DONE", "result=HANDOFF"])
        self.assertIn("batch end", lines[1])

    def test_R004_followup_ids_resolve_in_report_order_and_next_leaves_state_unchanged(self):
        repo, _ = batch_repo(stage="6b", report="### FU-001 a\n\n### FU-002 b\n", ids=("FU-001", "FU-002"))
        commit_as(repo, "followup: FU-001 route to 2a", {"a.txt": "1"})
        before = (repo / STATE).read_bytes()
        first, second = next_line(repo), next_line(repo)
        self.assertEqual(first, second)
        self.assertRegex(first, r"^FU-002 .*/06b-followup-execute\.md$")
        self.assertEqual((repo / STATE).read_bytes(), before)

    def test_R004_block_needs_an_approved_id_and_a_clean_tree_and_moves_next_on(self):
        repo, _ = batch_repo()
        before = (repo / STATE).read_bytes()
        write_files(repo, {"src/x.py": "x = 1\n"})
        refusals = [run("block T-099 -m why", repo), run("block T-001 -m why", repo)]  # unapproved, then a dirty tree
        self.assertEqual(([r.returncode for r in refusals], (repo / STATE).read_bytes()), ([1, 1], before))
        self.assertIn("PREFLIGHT src/x.py", refusals[1].stderr)
        (repo / "src/x.py").unlink()
        self.assertEqual(run("block T-001 -m reverted", repo).returncode, 0)
        self.assertEqual(read_state(repo)["blocked_ids"], {"T-001": "reverted"})
        self.assertIn("result=BLOCKED | T-001: reverted", (repo / ".harness/status.log").read_text(encoding="utf-8"))
        self.assertRegex(next_line(repo), r"^T-012 ")

    def test_R010_start_ignores_the_trim_folder_the_log_and_a_sibling_project(self):
        repo, project = batch_repo(prefix="proj/", extra={"other/x.py": "1"})
        write_files(repo, {"proj/docs/trim/TRIM-REPORT.md": TRIM_REPORT + "edit\n", "proj/" + LOG: "y", "other/x.py": "2"})
        self.assertEqual(run("start 5b", project).returncode, 0)

    def test_R004_a_commit_that_touches_only_a_sibling_project_does_not_apply_a_finding(self):
        repo, project = batch_repo(prefix="proj/", ids=("T-001",), extra={"other/x.py": "1"})
        commit_as(repo, "trim: T-001 drop wrapper", {"other/x.py": "2"})
        self.assertRegex(next_line(project), r"^T-001 ")

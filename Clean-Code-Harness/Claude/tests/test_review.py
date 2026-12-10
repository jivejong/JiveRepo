import json
import unittest

from tests.repo import COMMIT, git, make_repo, run_harness, write_files
from tests.test_stage4 import PROMPTS, STATE, read_state, run
from tests.test_strikes import committed_files

REVIEWS = (  # stage, report path, a finding ID in it, an ID that is not
    ("5a", "docs/trim/TRIM-REPORT.md", "T-001", "T-099"),
    ("6a", "docs/followup/FOLLOWUP-PLAN.md", "FU-001", "FU-099"),
)


def review_repo(stage, report_path, finding, gate_report=True):
    repo = make_repo({}, [committed_files()])
    run("start " + stage, repo)
    write_files(repo, {report_path: f"### {finding} x\n" + ("\n## 9. Gate report\n" if gate_report else "")})
    return repo


class ApprovalTest(unittest.TestCase):
    def test_R011_a_gate_report_pauses_for_approval_and_approve_takes_only_report_ids(self):
        for stage, report_path, finding, unknown in REVIEWS:
            with self.subTest(stage=stage):
                waiting = review_repo(stage, report_path, finding, gate_report=False)
                self.assertEqual((run("check", waiting, *PROMPTS).returncode, read_state(waiting)["status"]), (0, "READY"))
                repo = review_repo(stage, report_path, finding)
                self.assertEqual((run("check", repo, *PROMPTS).returncode, read_state(repo)["status"]), (2, "APPROVAL_REQUIRED"))
                self.assertIn("result=APPROVAL | 1 findings", (repo / ".harness/status.log").read_text(encoding="utf-8"))
                self.assertEqual(run("start 5b", repo).returncode, 2)
                before = (repo / STATE).read_bytes()
                refused = run(f"approve {finding} {unknown}", repo)
                self.assertEqual((refused.returncode, (repo / STATE).read_bytes()), (1, before))
                self.assertIn(f"PREREQ {unknown}: not in {report_path}", refused.stderr)
                self.assertEqual(run(f"approve {finding}", repo).returncode, 0)
                self.assertEqual((read_state(repo)["approved_ids"], read_state(repo)["status"]), ([finding], "READY"))
                self.assertEqual((run("check", repo, *PROMPTS).returncode, read_state(repo)["status"]), (0, "READY"))  # no second pause
                run("start " + stage, repo)
                self.assertEqual(read_state(repo)["approved_ids"], [])

    def test_R011_close_out_is_valid_from_a_review_pause_and_the_execute_stages_only(self):
        repo = make_repo({}, [{"a.txt": "x"}])
        for stage, status, code in (
            ("5a", "APPROVAL_REQUIRED", 0), ("6a", "APPROVAL_REQUIRED", 0), ("5b", "HANDOFF_REQUIRED", 0),
            ("6b", "READY", 0), ("5a", "READY", 1), ("5b", "APPROVAL_REQUIRED", 1),
        ):
            write_files(repo, {STATE: json.dumps({"active_stage": stage, "status": status, "close_out": False})})
            self.assertEqual(run("approve --close-out", repo).returncode, code, (stage, status))
            self.assertEqual((read_state(repo)["close_out"], read_state(repo)["status"]), (code == 0, "READY" if code == 0 else status))

    def test_R011_a_close_out_commit_returns_to_idle(self):
        repo = make_repo({}, [committed_files()])
        write_files(repo, {STATE: json.dumps({"active_stage": "5a", "status": "READY", "close_out": True, "approved_ids": ["T-001"]})})
        run("check", repo, *PROMPTS)
        self.assertEqual(read_state(repo)["status"], "READY")
        write_files(repo, {"docs/CLOSE-OUT.md": "x"})
        git(repo, "add", "-A")
        git(repo, *COMMIT[:-1], "trim: close-out")
        run("check", repo, *PROMPTS)
        self.assertEqual([read_state(repo)[name] for name in ("status", "close_out", "approved_ids")], ["IDLE", False, []])

    def test_R011_start_5b_needs_approved_ids_and_next_names_the_review_unit(self):
        repo = make_repo({}, [committed_files()])
        refused = run("start 5b", repo)
        self.assertEqual((refused.returncode, refused.stderr.strip()), (1, "PREREQ approved_ids: none approved"))
        run("start 5a", repo)
        self.assertRegex(run("next", repo, *PROMPTS).stdout, r"^TRIM-REVIEW .*/05a-trim-review\.md")


class CrossStageTest(unittest.TestCase):
    def test_R004_a_stage_start_in_the_session_that_ran_stage_4_locks_unless_the_session_is_new(self):
        for new_session, code, status in ((None, 2, "HANDOFF_REQUIRED"), ("s2", 0, "READY")):
            repo = make_repo({}, [committed_files()])
            started = {"session_id": "s1", "source": "startup", "cwd": str(repo)}
            run_harness("hook", "session-start", stdin=json.dumps(started))
            run("start 4", repo)
            run("check", repo, *PROMPTS)
            if new_session:
                run_harness("hook", "session-start", stdin=json.dumps({**started, "session_id": new_session}))
            self.assertEqual(run("start 5a", repo).returncode, code)
            self.assertEqual(read_state(repo)["status"], status)
            if code == 2:
                self.assertIn("result=HANDOFF | cross-stage 4 to 5a", (repo / ".harness/status.log").read_text(encoding="utf-8"))

import json
import unittest

from harness.machine import after_check
from harness.state import DEFAULTS
from tests.repo import make_repo, run_harness, write_files
from tests.test_loglint import DOCS, LOG
from tests.test_stage4 import PLAN, PROMPTS, STATE, read_state, run, traced_log

ARMED = {**DEFAULTS, "status": "READY", "active_stage": "4", "target_id": "S-004", "session_id": "s", "tree_fingerprint": "a"}


def committed_files(prefix=""):
    files = {**DOCS, "docs/KICKOFF/PLAN.md": PLAN, LOG: traced_log()}
    return {f"{prefix}{name}": text for name, text in files.items()}


def stop(repo):
    return run_harness("hook", "stop", *PROMPTS, stdin=json.dumps({"cwd": str(repo)}))


class StrikeTest(unittest.TestCase):
    def test_R005_strikes_follow_the_fingerprint_and_reset_on_a_pass_or_target_change(self):
        cases = [  # failures, violations, fingerprint -> failures, status, strike added
            (1, ["x"], "a", 1, "READY", False),
            (1, ["x"], "b", 2, "READY", True),
            (2, ["x"], "b", 3, "ESCALATED", True),
            (2, [], "b", 0, "READY", False),
        ]
        for failures, violations, fingerprint, *expected in cases:
            new, _, _, struck = after_check({**ARMED, "consecutive_failures": failures}, violations, False, None, "h", fingerprint)
            self.assertEqual([new["consecutive_failures"], new["status"], struck], expected)
        moved, *_ = after_check({**ARMED, "consecutive_failures": 2}, [], True, "S-005", "h", "b")
        self.assertEqual((moved["target_id"], moved["consecutive_failures"]), ("S-005", 0))

    def test_R005_third_changed_failure_escalates_and_blocks_until_reset(self):
        repo = make_repo({}, [committed_files()])
        run("start 4", repo)
        codes = []
        for version in ("v1", "v2", "v3"):
            write_files(repo, {"SPEC.md": version})
            codes.append(run("check", repo, *PROMPTS).returncode)
        fourth = run("check", repo, *PROMPTS)
        self.assertEqual((codes, fourth.returncode), ([1, 1, 2], 2))
        self.assertRegex(fourth.stderr, r"ESCALATED 4 S-001: BOUNDARY SPEC\.md.*; run reset")
        self.assertIn("result=ESCALATED", (repo / ".harness/status.log").read_text(encoding="utf-8"))
        run("reset", repo)
        self.assertEqual((read_state(repo)["status"], read_state(repo)["consecutive_failures"]), ("READY", 0))
        run("reset", repo)
        self.assertEqual((read_state(repo)["status"], read_state(repo)["target_id"]), ("IDLE", None))

    def test_R005_unchanged_or_sibling_only_edits_add_no_strike(self):
        repo = make_repo({}, [{**committed_files("proj/"), "other/x.py": "1"}])
        project = repo / "proj"
        run("install", project)
        run("start 4", project)
        write_files(project, {"SPEC.md": "v1"})
        seen = []
        for sibling_text in ("1", "1", "2"):  # the last edit changes only the sibling folder
            write_files(repo, {"other/x.py": sibling_text})
            run("check", project, *PROMPTS)
            seen.append((read_state(project)["consecutive_failures"], read_state(project)["tree_fingerprint"]))
        self.assertEqual((len(set(seen)), seen[0][0]), (1, 1))

    def test_R005_editing_an_untracked_file_changes_the_fingerprint_and_adds_a_strike(self):
        repo = make_repo({}, [committed_files()])
        run("install", repo)
        run("start 4", repo)
        seen = []
        for text in ("v1", "v2"):  # the untracked protected file keeps the check failing
            write_files(repo, {"docs/KICKOFF/BRAINSTORM.md": text})
            run("check", repo, *PROMPTS)
            seen.append((read_state(repo)["consecutive_failures"], read_state(repo)["tree_fingerprint"]))
        self.assertEqual([failures for failures, _ in seen], [1, 2])
        self.assertNotEqual(seen[0][1], seen[1][1])


class StopHookTest(unittest.TestCase):
    def test_R007_stop_gives_feedback_on_a_strike_and_stops_on_a_pause_or_an_unchanged_failure(self):
        repo = make_repo({}, [committed_files()])
        run("install", repo)
        run("start 4", repo)
        replies = [stop(repo)]  # clean tree
        for version in ("v1", "v1", "v2", "v3"):  # strike, unchanged, strike, third strike
            write_files(repo, {"SPEC.md": version})
            replies.append(stop(repo))
        self.assertEqual([reply.returncode for reply in replies], [0, 2, 0, 2, 0])
        self.assertEqual(replies[0].stdout, "")
        self.assertIn("BOUNDARY SPEC.md", replies[1].stderr)
        for reply, prefix in ((replies[2], "READY 4 S-001: BOUNDARY SPEC.md"), (replies[4], "ESCALATED 4 S-001: BOUNDARY SPEC.md")):
            self.assertFalse(json.loads(reply.stdout)["continue"])
            self.assertTrue(json.loads(reply.stdout)["stopReason"].startswith(prefix))
        write_files(repo, {STATE: json.dumps({**read_state(repo), "status": "HANDOFF_REQUIRED"})})
        self.assertIn("HANDOFF_REQUIRED 4 S-001", json.loads(stop(repo).stdout)["stopReason"])

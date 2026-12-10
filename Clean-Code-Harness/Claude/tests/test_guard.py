import json
import unittest

from harness.gates import shell_guard
from tests.repo import HARNESS_DIR, make_repo, run_harness, write_files
from tests.test_stage4 import STATE

BLOCKED = (
    "git commit --no-verify -m x", "git commit -n", "git commit -an -m x", "git -c core.hooksPath=/dev/null commit",
    "python -m harness approve T-001", "python /x/harness reset", "cd r && python -m harness new-session", 'git commit -m "x',
)
ALLOWED = ('git commit -m "-n fix"', 'git commit -am "msg"', "python -m harness commit -m x", "python -m harness next")


class GuardTest(unittest.TestCase):
    def test_R006_R009_the_guard_blocks_hook_bypasses_and_human_only_commands(self):
        for command in BLOCKED:
            self.assertTrue(shell_guard(command), command)
        for command in ALLOWED:
            self.assertEqual(shell_guard(command), [], command)

    def test_R009_a_blocked_agent_command_exits_2_and_leaves_state_unchanged(self):
        repo = make_repo({}, [{"a.txt": "x"}])
        write_files(repo, {STATE: json.dumps({"status": "ESCALATED", "approved_ids": []})})
        before = (repo / STATE).read_bytes()
        for command, expected in (("python -m harness approve T-001", 2), ("python -m harness reset", 2), ("python -m harness next", 0)):
            event = json.dumps({"tool_input": {"command": command}, "cwd": str(repo)})
            self.assertEqual(run_harness("hook", "pre-bash", stdin=event).returncode, expected, command)
        self.assertEqual((repo / STATE).read_bytes(), before)

    def test_R009_each_human_only_command_has_a_slash_command_file(self):
        for name in ("approve", "reset", "new-session"):
            text = (HARNESS_DIR.parent / "bindings/claude/commands" / f"{name}.md").read_text(encoding="utf-8")
            self.assertIn(f'" {name} $ARGUMENTS', text)
            self.assertIn("allowed-tools:", text)

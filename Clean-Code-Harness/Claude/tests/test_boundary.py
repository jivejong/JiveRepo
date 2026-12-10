import json
import unittest

from harness.gates import boundary, gained_entry
from tests.repo import PROMPTS_DIR, make_repo, run_harness, write_files

LOG, CLOSE_OUT, SPEC, SRC = "docs/ENGINEERING_LOG.md", "docs/CLOSE-OUT.md", "SPEC.md", "src/a.py"
DESIGN, PLAN = "docs/KICKOFF/DESIGN.md", "docs/KICKOFF/PLAN.md"
BRAINSTORM, HANDOFF, PROMPT = "docs/KICKOFF/BRAINSTORM.md", "docs/KICKOFF/HANDOFF.md", "prompts/x.md"

CASES = [  # stage, close_out, log_gained_entry, changed paths, expected "RULE path" lines
    ("5a", False, False, ["docs/trim/t.md", SRC, LOG, ".harness/state.json"], [f"TR1 {SRC}", f"TR1 {LOG}"]),
    ("5a", True, False, ["docs/trim/t.md", LOG, CLOSE_OUT, "README.md", "tests/t.py"], ["TR1 tests/t.py"]),
    ("6a", False, False, ["docs/followup/f.md", LOG], [f"FR1 {LOG}"]),
    ("6a", True, False, ["docs/followup/f.md", LOG, CLOSE_OUT, SPEC, SRC], [f"FR1 {SPEC}", f"FR1 {SRC}"]),
    ("4", False, False, [SPEC, BRAINSTORM, DESIGN, PLAN, SRC], [f"BOUNDARY {p}" for p in (SPEC, BRAINSTORM, DESIGN, PLAN)]),
    ("4", False, True, [DESIGN, PLAN, SRC], []),
    ("5b", False, False, [SPEC, DESIGN, PLAN, PROMPT, SRC], [f"BOUNDARY {p}" for p in (SPEC, DESIGN, PLAN, PROMPT)]),
    ("6b", False, False, [SPEC, HANDOFF, PROMPT, SRC], [f"BOUNDARY {HANDOFF}", f"BOUNDARY {PROMPT}"]),
    ("5a", False, False, [PROMPT], [f"BOUNDARY {PROMPT}"]),
]


def log_with_spikes(*numbers):
    return "".join(f"## L-{number:03d} t\nType: SPIKE\n" for number in numbers)


class BoundaryTest(unittest.TestCase):
    def test_R001_each_stage_boundary(self):
        for stage, close_out, gained, paths, expected in CASES:
            with self.subTest(stage=stage, close_out=close_out, paths=paths):
                found = boundary(stage, close_out, paths, gained, "prompts")
                self.assertEqual([line.split(":")[0] for line in found], expected)

    def test_R001_only_an_entry_absent_from_head_unlocks_design_and_plan(self):
        self.assertTrue(gained_entry(log_with_spikes(1, 2), log_with_spikes(1)))
        self.assertFalse(gained_entry(log_with_spikes(1), log_with_spikes(1)))

    def test_R001_R007_project_scope_and_idle_pre_edit(self):
        repo = make_repo({"other/x.py": "2"}, [{"proj/a.txt": "x", "other/x.py": "1"}])
        proj = str(repo / "proj")
        event = json.dumps({"tool_input": {"file_path": str(repo / "proj" / SPEC)}, "cwd": proj})
        self.assertEqual(run_harness("hook", "pre-edit", stdin=event).returncode, 0)
        run_harness("start", "4", "--repo", proj)
        stage_4 = run_harness("check", "--repo", proj, "--prompts", str(PROMPTS_DIR))
        self.assertNotIn("BOUNDARY", stage_4.stderr)
        write_files(repo, {f"proj/{SRC}": "new"})
        run_harness("start", "5a", "--repo", proj)
        stage_5a = run_harness("check", "--repo", proj, "--prompts", str(PROMPTS_DIR))
        self.assertIn(f"TR1 {SRC}", stage_5a.stderr)
        self.assertNotIn("other", stage_5a.stderr)

import json
import unittest

from tests.repo import HARNESS_DIR, PROMPTS_DIR, make_repo, run_harness, write_files


def long_lines(path):
    lines = (line.strip() for line in path.read_text(encoding="utf-8").splitlines())
    return {line for line in lines if len(line) >= 60}


class SkeletonTest(unittest.TestCase):
    def test_R001_R007_spec_is_protected_in_stage_4(self):
        repo = make_repo({}, [{"SPEC.md": "v1"}])
        run_harness("start", "4", "--repo", str(repo))
        write_files(repo, {"SPEC.md": "v2"})
        event = json.dumps({"tool_input": {"file_path": str(repo / "SPEC.md")}, "cwd": str(repo)})
        checked = run_harness("check", "--repo", str(repo), "--prompts", str(PROMPTS_DIR))
        edited = run_harness("hook", "pre-edit", stdin=event)
        stopped = run_harness("hook", "stop", "--prompts", str(PROMPTS_DIR), stdin=event)
        for result, exit_code in ((checked, 1), (edited, 2), (stopped, 2)):
            self.assertEqual(result.returncode, exit_code)
            self.assertIn("SPEC.md", result.stderr)
        self.assertEqual(run_harness("hook", "pre-edit", stdin=event.replace("SPEC", "a")).returncode, 0)

    def test_R010_dirty_tree_blocks_start_and_writes_no_state(self):
        repo = make_repo({"src/a.py": "y"}, [{"src/a.py": "x"}])
        result = run_harness("start", "4", "--repo", str(repo))
        self.assertEqual(result.returncode, 1)
        self.assertIn("src/a.py", result.stderr)
        self.assertFalse((repo / ".harness" / "state.json").exists())

    def test_R001_R010_install_then_start_ignores_sibling_changes(self):
        repo = make_repo({"other/x.py": "2"}, [{"proj/a.txt": "x", "other/x.py": "1"}])
        for command in ("install", "start 4"):
            self.assertEqual(run_harness(*command.split(), "--repo", str(repo / "proj")).returncode, 0)
        state = json.loads((repo / "proj" / ".harness" / "state.json").read_text(encoding="utf-8"))
        self.assertEqual(state["status"], "READY")
        self.assertIn(".harness/", (repo / ".git" / "info" / "exclude").read_text(encoding="utf-8").split())

    def test_R007_no_prompt_line_is_duplicated_in_harness_files(self):
        prompt_lines = set().union(*map(long_lines, PROMPTS_DIR.rglob("*.md")))
        self.assertTrue(prompt_lines)
        for path in [*HARNESS_DIR.rglob("*.py"), *HARNESS_DIR.parent.glob("bindings/**/*.json")]:
            self.assertFalse(prompt_lines & long_lines(path), path)

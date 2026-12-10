import json
import unittest

from harness.resolver import next_slice
from tests.repo import PROMPTS_DIR, make_repo, run_harness, write_files
from tests.test_loglint import DOCS, LOG, build_log

PLAN = (
    "| Slice | Goal | Depends |\n| ----- | ---- | ------- |\n| S-001 | a | none |\n"
    "| S-002 | Withdrawn (L-010): b | none |\n| S-003 | c | S-001, S-002 |\n| S-004 | d | S-003 |\n"
)
STATE, SLICES = ".harness/state.json", ("S-001", "S-002", "S-003")
PROMPTS = ("--prompts", str(PROMPTS_DIR))


def entry(kind, traces, status="active"):
    return f"## L-001 t\nType: {kind}\nStatus: {status}\nTraces: {traces}\n"


def traced_log(*slices):  # one SLICE entry per slice, tracing it
    return build_log(ids=range(1, len(slices) + 1), edits={n: {"Traces": f"{s}, R-001"} for n, s in enumerate(slices, 1)})


def read_state(repo):
    return json.loads((repo / STATE).read_text(encoding="utf-8"))


def run(command, repo, *args):
    return run_harness(*command.split(), "--repo", str(repo), *args)


class ResolverTest(unittest.TestCase):
    def test_R004_next_slice_follows_dependencies_and_skips_completed_and_withdrawn(self):
        cases = [
            ("", "S-001"),
            (entry("SLICE", "S-001, R-001"), "S-003"),
            (entry("SPIKE", "S-001") + entry("PLAN_CHANGE", "S-003"), "S-003"),
            (entry("SLICE", "S-001", "superseded by L-009"), "S-001"),
            (entry("SLICE", "S-001") + entry("SLICE", "S-003") + entry("SLICE", "S-004"), None),
        ]
        for log_text, expected in cases:
            self.assertEqual(next_slice(PLAN, log_text), expected, log_text)


class Stage4HandoffTest(unittest.TestCase):
    def test_R004_R008_third_slice_locks_start_and_next_but_not_check(self):
        repo = make_repo({}, [{**DOCS, "docs/KICKOFF/PLAN.md": PLAN.replace("Withdrawn (L-010): b", "b"), LOG: traced_log()}])
        run("start 4", repo)
        first, before = run("next", repo, *PROMPTS), (repo / STATE).read_bytes()
        self.assertRegex(first.stdout, r"^S-001 .*/04-build\.md")
        self.assertEqual(run("next", repo, *PROMPTS).stdout, first.stdout)
        self.assertEqual((repo / STATE).read_bytes(), before)
        for count in (1, 2, 3):
            write_files(repo, {LOG: traced_log(*SLICES[:count])})
            checked = run("check", repo, *PROMPTS)
        self.assertEqual((checked.returncode, read_state(repo)["status"], read_state(repo)["target_id"]), (2, "HANDOFF_REQUIRED", "S-004"))
        lines = (repo / ".harness/status.log").read_text(encoding="utf-8").splitlines()
        self.assertEqual([line.split(" | ")[3] for line in lines], ["result=SLICE_DONE"] * 3 + ["result=HANDOFF"])
        locked = (repo / STATE).read_bytes()
        for command in ("start 4", "next"):
            self.assertEqual(run(command, repo).returncode, 2)
            self.assertIn("PAUSED HANDOFF_REQUIRED", run(command, repo).stderr)
        self.assertEqual(run("check", repo, *PROMPTS).returncode, 0)
        self.assertEqual((repo / STATE).read_bytes(), locked)

    def test_R004_next_under_idle_prints_idle_and_writes_no_state(self):
        repo = make_repo({}, [{"a.txt": "x"}])
        result = run("next", repo)
        self.assertEqual((result.returncode, result.stdout.strip(), (repo / STATE).exists()), (0, "IDLE", False))

    def test_R004_new_session_and_session_start_sources_release_or_keep_the_lock(self):
        repo = make_repo({}, [{"a.txt": "x"}])
        locked = json.dumps({"status": "HANDOFF_REQUIRED", "active_stage": "4", "slices_in_session": 3, "session_id": "s1"})
        for source, expected in (("resume", "HANDOFF_REQUIRED"), ("compact", "HANDOFF_REQUIRED"), ("startup", "READY"), ("clear", "READY")):
            write_files(repo, {STATE: locked})
            run_harness("hook", "session-start", stdin=json.dumps({"session_id": "s2", "source": source, "cwd": str(repo)}))
            self.assertEqual((read_state(repo)["status"], read_state(repo)["session_id"]), (expected, "s2"), source)
        write_files(repo, {STATE: locked})
        run("new-session", repo)
        self.assertEqual((read_state(repo)["status"], read_state(repo)["slices_in_session"]), ("READY", 0))

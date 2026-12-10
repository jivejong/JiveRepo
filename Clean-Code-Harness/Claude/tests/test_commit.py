import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.repo import COMMIT, PROMPTS_DIR, git, make_repo, run_harness, write_files
from tests.test_stage4 import STATE, read_state, run
from tests.test_strikes import committed_files, stop

STANDARD = (PROMPTS_DIR / "engineering-log-standard.md").read_text(encoding="utf-8")
FOREIGN_HOOK = b"#!/bin/sh\nexit 0\n"


def project_repo(*, prefix="", stage="4", test_cmd="", extra=None):
    files = {**committed_files(prefix), f"{prefix}prompts/engineering-log-standard.md": STANDARD, **(extra or {})}
    repo = make_repo({}, [files])
    for key, value in (("user.name", "t"), ("user.email", "t@example.com")):
        git(repo, "config", key, value)
    folder = repo / prefix
    run_harness("install", "--test-cmd", test_cmd, "--repo", str(folder))
    run_harness("start", stage, "--repo", str(folder))
    return repo, folder


def attempt_commit(repo, *paths):
    subprocess.run(["git", "-C", str(repo), "add", "-A", "--", *(paths or ["."])], check=True)
    return subprocess.run(["git", "-C", str(repo), *COMMIT], capture_output=True, text=True)


def git_out(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True).stdout.strip()


def counting_command(counter):
    return f'"{sys.executable}" -c "open(r\'{counter}\', \'a\').write(\'x\')"'


class CommitTest(unittest.TestCase):
    def test_R006_failing_gates_block_commits_and_commits_and_the_hook_reach_only_the_armed_project(self):
        repo, folder = project_repo(prefix="a/", extra={"b/x.txt": "1"})
        head = git_out(repo, "rev-parse", "HEAD")
        write_files(repo, {"a/SPEC.md": "v1"})  # protected in Stage 4
        blocked = (run("commit -m msg --auto", folder).returncode, attempt_commit(repo, "a").returncode != 0)
        git(repo, "checkout", "HEAD", "--", "a/SPEC.md")
        write_files(repo, {"a/a.txt": "x", "b/x.txt": "2"})
        proposed = run("commit -m msg", folder).stdout.strip()
        self.assertEqual((blocked, proposed, git_out(repo, "rev-parse", "HEAD")), ((1, True), "PROPOSED COMMIT: msg", head))
        self.assertEqual(run("commit -m msg --auto", folder).returncode, 0)
        committed = git_out(repo, "show", "--name-only", "--format=%s", "HEAD")
        logged = "result=COMMIT" in (folder / ".harness/status.log").read_text(encoding="utf-8")
        self.assertEqual((committed, git_out(repo, "status", "--short"), logged), ("msg\n\na/a.txt", "M b/x.txt", True))
        self.assertEqual(attempt_commit(repo, "b").returncode, 0)  # the hook skips a project no staged path reaches

    def test_R006_idle_hand_commits_pass_untouched_and_install_keeps_a_foreign_hook(self):
        repo, _ = project_repo(test_cmd="exit 1")
        run("reset", repo)  # IDLE: the failing test command must not run
        write_files(repo, {"a.txt": "x"})
        before = (repo / STATE).read_bytes()
        self.assertEqual((attempt_commit(repo).returncode, (repo / STATE).read_bytes()), (0, before))
        hook = repo / ".git/hooks/pre-commit"
        self.assertEqual(run_harness("install", "--repo", str(repo)).returncode, 0)  # over the harness's own hook
        hook.write_bytes(FOREIGN_HOOK)
        refused = run_harness("install", "--repo", str(repo))
        self.assertEqual((refused.returncode, hook.read_bytes(), "check --pre-commit" in refused.stdout), (1, FOREIGN_HOOK, True))


class TestCommandTest(unittest.TestCase):
    def test_R012_D014_the_test_command_runs_fresh_except_on_a_routine_stop_of_an_unchanged_tree(self):
        counter = Path(tempfile.mkdtemp()) / "runs"
        repo, _ = project_repo(test_cmd=counting_command(counter))
        runs = lambda: len(counter.read_text(encoding="utf-8")) if counter.exists() else 0
        write_files(repo, {"a.txt": "x"})
        git(repo, "add", "a.txt")
        set_close_out = lambda: write_files(repo, {STATE: json.dumps({**read_state(repo), "close_out": True})})
        counts = []
        for action in (
            lambda: stop(repo), lambda: stop(repo), lambda: run("check", repo), set_close_out,
            lambda: run("check", repo), lambda: run_harness("check", "--pre-commit", cwd=repo), lambda: run("commit -m msg", repo),
        ):
            action()
            counts.append(runs())
        self.assertEqual(counts, [1, 1, 2, 2, 3, 4, 5])

    def test_R012_R003_review_passes_run_no_tests_until_close_out_and_the_hook_only_warns_on_b12(self):
        counter = Path(tempfile.mkdtemp()) / "runs"
        files = {"src/a.py": "x = 1\n" * 100, "tests/test_a.py": "x = 1\n" * 40}
        repo, _ = project_repo(stage="5a", test_cmd=counting_command(counter), extra=files)
        write_files(repo, {"docs/trim/r.md": "x"})
        git(repo, "add", "docs/trim/r.md")
        hooked = run_harness("check", "--pre-commit", cwd=repo)
        run("check", repo)
        ran_in_review = counter.exists()
        write_files(repo, {STATE: json.dumps({**read_state(repo), "close_out": True})})
        run("check", repo)
        self.assertEqual((hooked.returncode, "WARN B12" in hooked.stderr, ran_in_review, counter.exists()), (0, True, False, True))

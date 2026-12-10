import atexit
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HARNESS_DIR = Path(__file__).resolve().parent.parent / "harness"
PROMPTS_DIR = HARNESS_DIR.parents[1] / "prompts"
FIXTURES_DIR = HARNESS_DIR.parents[1] / "fixtures"
COMMIT = ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "--no-gpg-sign", "-m", "c"]


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


def write_files(repo, files):
    for name, text in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text, encoding="utf-8")


def make_repo(files, commits):  # each commit is a path -> text dict; `files` stay uncommitted
    temporary = tempfile.TemporaryDirectory()
    atexit.register(temporary.cleanup)
    repo = Path(temporary.name).resolve()
    git(repo, "init", "-q")
    for commit in commits:
        write_files(repo, commit)
        git(repo, "add", "-A")
        git(repo, *COMMIT)
    write_files(repo, files)
    return repo


def run_harness(*args, stdin=None, cwd=None):
    env = {**os.environ, "CLAUDE_PROJECT_DIR": ""}  # empty falls back to the event's cwd
    return subprocess.run(
        [sys.executable, str(HARNESS_DIR), *args], input=stdin, capture_output=True, text=True, env=env, cwd=cwd
    )

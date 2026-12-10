import os
from pathlib import Path
import subprocess
import sys

GEMINI_ROOT = Path(__file__).resolve().parents[1]


def git(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)


def write_files(root: Path, files: dict[str, str]) -> None:
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


def init_repo(root: Path, files: dict[str, str] | None = None) -> Path:
    git(root, "init")
    git(root, "config", "user.name", "Test")
    git(root, "config", "user.email", "test@example.com")
    write_files(root, files or {"README.md": "init\n"})
    git(root, "add", "-A")
    git(root, "commit", "-m", "init")
    return root


def run_cli(*args: str, cwd: Path | None = None, input_text: str | None = None) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(GEMINI_ROOT) + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    return subprocess.run(
        [sys.executable, "-m", "harness", *args],
        cwd=cwd or GEMINI_ROOT,
        env=env,
        input=input_text,
        capture_output=True,
        text=True,
    )

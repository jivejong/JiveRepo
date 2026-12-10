import hashlib
import subprocess
from pathlib import Path
from typing import NamedTuple


class Project(NamedTuple):
    root: Path
    top: Path
    prefix: str  # "" when the project is the git top level, else "proj/"


def _run(directory, *args):
    return subprocess.run(
        ["git", "-C", str(directory), *args], capture_output=True, text=True, encoding="utf-8"
    )


def _git(directory, *args):
    result = _run(directory, *args)
    if result.returncode != 0:
        raise SystemExit(f"{directory}: git {args[0]} failed: {result.stderr.strip()}")
    return result.stdout


def open_project(repo):
    root = Path(repo).resolve()
    top = Path(_git(root, "rev-parse", "--show-toplevel").strip()).resolve()
    relative = root.relative_to(top).as_posix()
    return Project(root, top, "" if relative == "." else relative + "/")


def git_path(project, name):
    return Path(project.top, _git(project.top, "rev-parse", "--git-path", name).strip())


def show_head(project, relative):
    """The file's text at HEAD, or None when there is no HEAD or the file is not in it."""
    result = _run(project.top, "show", f"HEAD:{project.prefix}{relative}")
    return result.stdout if result.returncode == 0 else None


def commit_log(project):
    """(short hash, subject) of each commit that touches the project, newest first (D-013)."""
    result = _run(project.top, "log", "--format=%h %s", "--", _pathspec(project))
    return [tuple(line.split(" ", 1)) for line in result.stdout.splitlines()] if result.returncode == 0 else []


def short_head(project):
    result = _run(project.top, "rev-parse", "--short", "HEAD")
    return result.stdout.strip() if result.returncode == 0 else "-"


def _pathspec(project):
    return project.prefix or "."


def latest_subject(project):
    """Subject of the latest commit that touches the project, or "" when there is none (D-013)."""
    result = _run(project.top, "log", "-1", "--format=%s", "--", _pathspec(project))
    return result.stdout.strip() if result.returncode == 0 else ""


def project_files(project):
    """Tracked and untracked non-ignored files in the project, project-relative (D-003, D-013)."""
    pathspec = _pathspec(project)
    listed = _git(project.top, "ls-files", "-z", "--", pathspec)
    listed += _git(project.top, "ls-files", "-z", "--others", "--exclude-standard", "--", pathspec)
    return [path[len(project.prefix):] for path in listed.split("\0") if path]


def _status_output(project):
    return _git(project.top, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--", _pathspec(project))


def fingerprint(project):
    """SHA-256 over the project's status, diff, and untracked file bytes (DC-02, D-015); changes outside the project never alter it (D-013)."""
    status = _status_output(project)
    diff = _run(project.top, "diff", "HEAD", "--", _pathspec(project)).stdout  # empty before the first commit
    digest = hashlib.sha256((status + "\0" + diff).encode("utf-8"))
    for entry in status.split("\0"):
        if entry.startswith("?? "):  # status lists an untracked file by path only
            digest.update(b"\0" + (project.root / entry[3:][len(project.prefix):]).read_bytes())
    return digest.hexdigest()


def changed_paths(project):
    """Tracked and untracked non-ignored changes inside the project, project-relative (D-003, D-013)."""
    entries = iter(_status_output(project).split("\0"))
    paths = []
    for entry in entries:
        if not entry:
            continue
        paths.append(entry[3:])
        if entry[0] in "RC":  # a rename or copy carries its source path as the next entry
            paths.append(next(entries))
    return [path[len(project.prefix):] for path in paths]


def staged_paths(project):
    """Paths in the index that differ from HEAD, relative to the git top level (D-006)."""
    output = _git(project.top, "diff", "--cached", "--name-only", "--no-renames", "-z")
    return [path for path in output.split("\0") if path]


def commit_all(project, message):
    """Stage and commit only this project's paths (D-013); returns git's exit code and its output."""
    _git(project.top, "add", "-A", "--", _pathspec(project))
    result = _run(project.top, "commit", "-q", "-m", message, "--", _pathspec(project))
    return result.returncode, result.stdout + result.stderr

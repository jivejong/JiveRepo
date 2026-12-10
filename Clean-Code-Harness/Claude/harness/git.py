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


def exclude_file(project):
    return Path(project.top, _git(project.top, "rev-parse", "--git-path", "info/exclude").strip())


def show_head(project, relative):
    """The file's text at HEAD, or None when there is no HEAD or the file is not in it."""
    result = _run(project.top, "show", f"HEAD:{project.prefix}{relative}")
    return result.stdout if result.returncode == 0 else None


def short_head(project):
    result = _run(project.top, "rev-parse", "--short", "HEAD")
    return result.stdout.strip() if result.returncode == 0 else "-"


def project_files(project):
    """Tracked and untracked non-ignored files in the project, project-relative (D-003, D-013)."""
    pathspec = project.prefix or "."
    listed = _git(project.top, "ls-files", "-z", "--", pathspec)
    listed += _git(project.top, "ls-files", "-z", "--others", "--exclude-standard", "--", pathspec)
    return [path[len(project.prefix):] for path in listed.split("\0") if path]


def changed_paths(project):
    """Tracked and untracked non-ignored changes inside the project, project-relative (D-003, D-013)."""
    output = _git(
        project.top, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--",
        project.prefix or ".",
    )
    entries = iter(output.split("\0"))
    paths = []
    for entry in entries:
        if not entry:
            continue
        paths.append(entry[3:])
        if entry[0] in "RC":  # a rename or copy carries its source path as the next entry
            paths.append(next(entries))
    return [path[len(project.prefix):] for path in paths]

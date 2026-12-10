from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

VALID_STAGES = ("4", "5a", "5b", "6a", "6b")


class HarnessError(Exception):
    pass


@dataclass(frozen=True)
class ProjectContext:
    project_root: Path
    repo_root: Path
    git_dir: Path
    project_rel: str
    prompt_dir: Path

    @property
    def project_rel_prefix(self) -> str:
        return "" if not self.project_rel else f"{self.project_rel}/"


def run_git(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    proc = subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if check and proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        raise HarnessError(f"git {' '.join(args)} failed in {cwd}: {detail}")
    return proc


def resolve_project(project_arg: str | None, prompt_dir_arg: str | None) -> ProjectContext:
    project_root = Path(project_arg or Path.cwd()).resolve()
    if not project_root.is_dir():
        raise HarnessError(f"Project path does not exist: {project_root}")
    repo_root = Path(run_git(project_root, "rev-parse", "--show-toplevel").stdout.strip()).resolve()
    common_raw = run_git(project_root, "rev-parse", "--git-common-dir").stdout.strip()
    git_dir = (project_root / Path(common_raw)).resolve()
    project_rel = "" if project_root == repo_root else project_root.relative_to(repo_root).as_posix()
    prompt_dir = Path(prompt_dir_arg).resolve() if prompt_dir_arg else (project_root / "prompts").resolve()
    return ProjectContext(project_root, repo_root, git_dir, project_rel, prompt_dir)


def ensure_harness_exclude(git_dir: Path) -> None:
    exclude_path = git_dir / "info" / "exclude"
    exclude_path.parent.mkdir(parents=True, exist_ok=True)
    existing = exclude_path.read_text(encoding="utf-8") if exclude_path.exists() else ""
    lines = existing.splitlines()
    if ".harness/" in lines:
        return
    prefix = "" if not existing or existing.endswith("\n") else "\n"
    exclude_path.write_text(f"{existing}{prefix}.harness/\n", encoding="utf-8")


def default_state() -> dict:
    return {
        "active_stage": None,
        "target_id": None,
        "session_id": None,
        "session_stage": None,
        "session_baseline_slices": None,
        "completed_slices_in_session": [],
        "slices_in_session": 0,
        "consecutive_failures": 0,
        "strike_key": "",
        "tree_fingerprint": "",
        "test_cmd": None,
        "prompt_dir": None,
        "approved_ids": [],
        "blocked_ids": {},
        "close_out": False,
        "status": "IDLE",
        "last_error": "",
    }


def state_path(project_root: Path) -> Path:
    return project_root / ".harness" / "state.json"


def load_state(project_root: Path) -> dict:
    path = state_path(project_root)
    state = default_state()
    if not path.exists():
        return state
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise HarnessError(f"Failed to read state {path}: {exc}") from exc
    if not isinstance(loaded, dict):
        raise HarnessError(f"Invalid state object in {path}")
    state.update(loaded)
    state["slices_in_session"] = len(state["completed_slices_in_session"])
    return state


def save_state(project_root: Path, state: dict) -> None:
    path = state_path(project_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    state["slices_in_session"] = len(state.get("completed_slices_in_session", []))
    payload = json.dumps(state, indent=2) + "\n"
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=".state-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(payload)
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def _status_without_harness(status_text: str, prefix: str) -> str:
    kept = []
    for line in status_text.splitlines():
        raw_path = line[3:].strip().strip('"').replace("\\", "/")
        rel = raw_path[len(prefix):] if prefix and raw_path.startswith(prefix) else raw_path
        if rel.rstrip("/") == ".harness" or rel.startswith(".harness/"):
            continue
        kept.append(line)
    return "\n".join(kept)


def compute_tree_fingerprint(ctx: ProjectContext) -> str:
    scope = ["--", ctx.project_rel] if ctx.project_rel else []
    status_out = run_git(ctx.repo_root, "-c", "core.quotepath=false", "status", "--porcelain", "-uall", *scope).stdout
    diff_out = run_git(ctx.repo_root, "diff", *scope).stdout
    filtered_status = _status_without_harness(status_out, ctx.project_rel_prefix)
    raw = f"{filtered_status}\n---\n{diff_out}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def append_status_log(project_root: Path, stage: str, target_id: str, event: str, detail: str) -> None:
    log_path = project_root / ".harness" / "status.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    clean_detail = " ".join(detail.split())
    line = f"{ts} | stage={stage or '-'} | target={target_id or '-'} | {event} | {clean_detail}\n"
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(line)

import copy
import json
import os
from datetime import datetime, timezone

STATE_DIR = ".harness"
EXCLUDE_LINE = STATE_DIR + "/"

DEFAULTS = {
    "active_stage": None,
    "target_id": None,
    "session_id": None,
    "slices_in_session": 0,
    "consecutive_failures": 0,
    "tree_fingerprint": None,
    "approved_ids": [],
    "blocked_ids": {},
    "close_out": False,
    "status": "IDLE",
    "last_error": None,
    "test_cmd": "",
    "stage_session": None,
    "last_test": None,
}


def load(project):
    path = project.root / STATE_DIR / "state.json"
    saved = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    return {**copy.deepcopy(DEFAULTS), **saved}


def save(project, state):
    directory = project.root / STATE_DIR
    directory.mkdir(exist_ok=True)
    temporary = directory / "state.json.tmp"
    temporary.write_text(json.dumps(state, indent=2), encoding="utf-8")
    os.replace(temporary, directory / "state.json")


def log_status(project, current, target, result, detail):
    """Append one line to .harness/status.log (R-008); the state directory exists once state is saved."""
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    line = f"{stamp} | stage={current['active_stage']} | target={target or '-'} | result={result} | {detail}"
    with open(project.root / STATE_DIR / "status.log", "a", encoding="utf-8", newline="") as status_log:
        status_log.write(line + chr(10))


def register_exclude(exclude_path):
    text = exclude_path.read_text(encoding="utf-8") if exclude_path.exists() else ""
    if EXCLUDE_LINE in text.splitlines():
        return
    exclude_path.parent.mkdir(parents=True, exist_ok=True)
    separator = "\n" if text and not text.endswith("\n") else ""
    with open(exclude_path, "a", encoding="utf-8", newline="") as exclude:
        exclude.write(f"{separator}{EXCLUDE_LINE}\n")

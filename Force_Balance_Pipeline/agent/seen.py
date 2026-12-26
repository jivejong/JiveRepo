"""The first-seen store of the human-first window (doc 06 "Human-first window").

A JSON object mapping each disturbance_id to either first_seen (ISO-8601 UTC with Z, 0 permanent errors) or
{"first_seen": "<iso>", "permanent_errors": <non-negative int>} once permanent model errors have occurred (R-083). The agent records
an incident the first time a poll returns it and decides it only in a later cycle, so a person has the time between two cycles to
act first. One file per target (logs/agent_seen_<target>.json), so dev and prod never mix. load() returns {id: first_seen} for
backward compatibility with serving/server.py; load_entries() returns {id: (first_seen, permanent_errors)}. Missing files are empty;
invalid JSON or entries are treated as empty with one warning. save() writes a temp file in the same folder and replaces the old one,
so a crash leaves the previous file whole. On Windows the replace can fail with PermissionError while another process (the dashboard
backend reading the file for /api/deploy/options) has it open; save() waits REPLACE_RETRY_SECONDS and replaces once more, and a
second failure raises.
"""
import json
import os
import tempfile
import time
from pathlib import Path

REPLACE_RETRY_SECONDS = 0.2


def _parse_entry(value):
    if isinstance(value, str):
        return value, 0
    if (isinstance(value, dict) and set(value) == {"first_seen", "permanent_errors"}
            and isinstance(value["first_seen"], str)
            and type(value["permanent_errors"]) is int and value["permanent_errors"] >= 0):
        return value["first_seen"], value["permanent_errors"]
    return None


class SeenStore:
    def __init__(self, path, sleep=time.sleep):
        self.path = Path(path)
        self._sleep = sleep

    def load_entries(self, log=lambda message: None):
        """{id: (first_seen, permanent_errors)}; {} if missing; {} (and one warning through `log`) if unreadable or invalid."""
        try:
            raw = self.path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return {}
        except OSError:
            log(f"agent: {self.path.name} could not be read; treated as empty")
            return {}
        try:
            data = json.loads(raw)
        except ValueError:
            data = None
        if not isinstance(data, dict):
            log(f"agent: {self.path.name} is not a valid seen-store object; treated as empty")
            return {}
        entries = {}
        for k, v in data.items():
            parsed = _parse_entry(v) if isinstance(k, str) else None
            if parsed is None:
                log(f"agent: {self.path.name} is not a valid seen-store object; treated as empty")
                return {}
            entries[k] = parsed
        return entries

    def load(self, log=lambda message: None):
        """{id: first_seen}; keeps string-only values for serving/server.py even when permanent_errors > 0."""
        return {k: first for k, (first, _) in self.load_entries(log).items()}

    def save_entries(self, entries):
        """Persist {id: (first_seen, count)} using plain strings when count == 0."""
        payload = {
            k: (first if count == 0 else {"first_seen": first, "permanent_errors": count})
            for k, (first, count) in entries.items()
        }
        self.save(payload)

    def save(self, data):
        """Write `data` atomically: a temp file in the same folder, flushed to disk, then os.replace."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, temp = tempfile.mkstemp(prefix=self.path.name + ".", suffix=".tmp", dir=self.path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
                json.dump(data, f, sort_keys=True, indent=0)
                f.flush()
                os.fsync(f.fileno())
            try:
                os.replace(temp, self.path)
            except PermissionError:
                self._sleep(REPLACE_RETRY_SECONDS)
                os.replace(temp, self.path)
        except BaseException:
            try:
                os.unlink(temp)
            except OSError:
                pass
            raise

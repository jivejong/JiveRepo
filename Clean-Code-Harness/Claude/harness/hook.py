import json
import os
import sys
from pathlib import Path


def read_event():
    return json.load(sys.stdin)


FRESH_START_SOURCES = ("startup", "clear")


def project_dir(event):
    return os.environ.get("CLAUDE_PROJECT_DIR") or event["cwd"]


def edited_path(event, project_root):
    """Project-relative path the edit tool targets, or None when it lies outside the project."""
    tool_input = event["tool_input"]
    target = tool_input.get("file_path") or tool_input["notebook_path"]
    try:
        return Path(target).resolve().relative_to(project_root).as_posix()
    except ValueError:
        return None

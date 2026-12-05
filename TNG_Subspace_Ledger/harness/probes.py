"""What the harness uses to observe the system: assertions, Compose, Postgres and HTTP."""

import json
import subprocess
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from email.message import Message
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PSQL = ["exec", "-T", "postgres", "psql", "-U", "subspace", "-d", "subspace", "-v", "ON_ERROR_STOP=1", "-At", "-c"]
REQUEST_TIMEOUT_SECONDS = 60


@dataclass
class Reply:
    status: int
    headers: Message
    body: Any


def expect(requirement: str, passed: bool, description: str) -> None:
    print(f"{requirement} {'ok  ' if passed else 'FAIL'} {description}")
    if not passed:
        sys.exit(1)


def run_compose(arguments: list[str]) -> str:
    completed = subprocess.run(["docker", "compose", *arguments], cwd=PROJECT_ROOT, capture_output=True, text=True)
    if completed.returncode != 0:
        sys.exit(f"docker compose {' '.join(arguments)}: {completed.stderr.strip()}")
    return completed.stdout


def query_postgres(sql: str) -> list[str]:
    return run_compose([*PSQL, sql]).splitlines()


def send(port: int, method: str, path: str, body: Any = None, headers: dict | None = None) -> Reply:
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}{path}",
        method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Content-Type": "application/json", **(headers or {})},
    )
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            return Reply(response.status, response.headers, json.load(response))
    except urllib.error.HTTPError as error:
        text = error.read().decode()
        is_json = "json" in error.headers.get("Content-Type", "")
        return Reply(error.code, error.headers, json.loads(text) if is_json else text)
    except OSError as error:
        sys.exit(f"{method} http://127.0.0.1:{port}{path}: {error}")

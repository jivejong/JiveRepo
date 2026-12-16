"""End-to-end smoke runner for `make e2e` (R-077)."""

from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

import httpx

REPO_ROOT = Path(__file__).resolve().parent.parent
CONSOLE_API_URL = "http://127.0.0.1:8090"
CONSOLE_WEB_URL = "http://127.0.0.1:8091"
DEFAULT_VILLAIN = "538-ras-al-ghul"
STEP_TIMEOUT_S = 300
SERVER_START_TIMEOUT_S = 30.0
FINALE_TIMEOUT_S = 180.0
HTTP_TIMEOUT_S = 15.0
ENGAGED_REPLY = "My name is Bruce and I'm calling from Gotham."
PIPELINE_STEPS = ("dev-up", "attack-all", "transform", "triage-eval-sample", "eval")


def _zero_key_env() -> dict[str, str]:
    env = dict(os.environ)
    env.pop("GEMINI_API_KEY", None)
    return env


def _run_step(label: str, cmd: list[str], env: dict[str, str]) -> None:
    print(f"[e2e] {label}", flush=True)
    subprocess.run(cmd, cwd=REPO_ROOT, env=env, check=True, timeout=STEP_TIMEOUT_S)


def _wait_until_ready(
    client: httpx.Client, url: str, timeout_s: float = SERVER_START_TIMEOUT_S
) -> httpx.Response:
    deadline = time.monotonic() + timeout_s
    last_error: str = "no response"
    while time.monotonic() < deadline:
        try:
            resp = client.get(url)
            if resp.status_code == 200:
                return resp
            last_error = f"HTTP {resp.status_code}"
        except httpx.HTTPError as exc:
            last_error = str(exc)
        time.sleep(0.5)
    raise TimeoutError(f"{url} did not become ready within {timeout_s}s: {last_error}")


def _stop_process(proc: subprocess.Popen) -> None:
    if proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=5)


def _play_attempts(client: httpx.Client, console_session_id: str, state: dict) -> dict:
    for _ in range(200):
        if state["finished"] or state["batbot_pending"]:
            return state
        stage = state["stage"]
        for candidate in stage["available"]:
            resp = client.post(
                f"/api/session/{console_session_id}/attempt",
                json={"technique_id": candidate["technique_id"]},
            )
            if resp.status_code == 200:
                state = resp.json()["session"]
                break
        else:
            raise RuntimeError(f"no offered technique accepted for {console_session_id}")
    raise RuntimeError(f"session {console_session_id} did not resolve within 200 attempts")


def _play_batbot(client: httpx.Client, console_session_id: str) -> dict:
    start = client.post(
        f"/api/session/{console_session_id}/batbot/start",
        json={"acknowledged": True},
    )
    start.raise_for_status()
    for _ in range(10):
        reply = client.post(
            f"/api/session/{console_session_id}/batbot/reply",
            json={"user_text": ENGAGED_REPLY},
        )
        reply.raise_for_status()
        state = reply.json()["session"]
        if state["finished"]:
            return state
    raise RuntimeError(f"batbot conversation {console_session_id} did not finish in 10 turns")


def _wait_for_finale(
    client: httpx.Client,
    console_session_id: str,
    timeout_s: float = FINALE_TIMEOUT_S,
    poll_interval_s: float = 1.0,
) -> dict:
    deadline = time.monotonic() + timeout_s
    while True:
        resp = client.get(f"/api/session/{console_session_id}/finale/status")
        resp.raise_for_status()
        body = resp.json()
        if body["terminal"]:
            if body["state"] != "ready":
                reason = body.get("reason")
                raise RuntimeError(f"finale ended with state={body['state']!r}: {reason}")
            return body
        if time.monotonic() >= deadline:
            raise TimeoutError(
                f"finale {console_session_id} did not reach terminal state within {timeout_s}s"
            )
        time.sleep(poll_interval_s)


def drive_console_run(
    client: httpx.Client,
    villain_slug: str = DEFAULT_VILLAIN,
    finale_timeout_s: float = FINALE_TIMEOUT_S,
    poll_interval_s: float = 1.0,
) -> tuple[str, dict]:
    """Drive one console session from start to terminal finale, returning `(path, finale)`."""
    created = client.post("/api/session", json={"villain_slug": villain_slug})
    created.raise_for_status()
    state = created.json()
    console_session_id = state["console_session_id"]

    state = _play_attempts(client, console_session_id, state)
    if state["batbot_pending"]:
        _play_batbot(client, console_session_id)
        path = "bat bot"
    else:
        path = "stall"

    finale = _wait_for_finale(
        client,
        console_session_id,
        timeout_s=finale_timeout_s,
        poll_interval_s=poll_interval_s,
    )
    return path, finale


def _start_console_servers(env: dict[str, str]) -> tuple[subprocess.Popen, subprocess.Popen]:
    console_env = {**env, "SESSION_GAP_SECONDS": "900", "CONSUMER_FLUSH_INTERVAL_S": "3"}
    _run_step(
        "recreate honeypot with console gap",
        ["docker", "compose", "up", "-d", "--no-deps", "--force-recreate", "--wait", "honeypot"],
        console_env,
    )
    _run_step(
        "recreate consumer with console flush",
        ["docker", "compose", "up", "-d", "--no-deps", "--force-recreate", "consumer"],
        console_env,
    )
    api_proc = subprocess.Popen([sys.executable, "-m", "services.console"], cwd=REPO_ROOT, env=env)
    web_proc = subprocess.Popen(
        [sys.executable, "-m", "http.server", "8091", "--bind", "127.0.0.1"],
        cwd=REPO_ROOT / "console",
        env=env,
    )
    return api_proc, web_proc


def run_e2e() -> int:
    env = _zero_key_env()
    for step in PIPELINE_STEPS:
        _run_step(f"make {step}", ["make", step], env)

    api_proc, web_proc = _start_console_servers(env)
    try:
        with httpx.Client(timeout=HTTP_TIMEOUT_S) as probe:
            _wait_until_ready(probe, f"{CONSOLE_API_URL}/healthz")
            html = _wait_until_ready(probe, f"{CONSOLE_WEB_URL}/index.html").text
            if 'id="simulation-frame"' not in html or "SIMULATION" not in html:
                raise RuntimeError("console SPA index.html missing SIMULATION frame")

        with httpx.Client(base_url=CONSOLE_API_URL, timeout=HTTP_TIMEOUT_S) as api_client:
            path, finale = drive_console_run(api_client)
        print(f"[e2e] path={path} finale_state={finale['state']}", flush=True)
        return 0
    finally:
        _stop_process(web_proc)
        _stop_process(api_proc)


if __name__ == "__main__":
    sys.exit(run_e2e())

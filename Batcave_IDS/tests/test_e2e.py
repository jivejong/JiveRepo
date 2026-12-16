"""Observable tests for R-077 (`make e2e` smoke runner) and R-062 browser checklist."""

from __future__ import annotations

import re
import uuid
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from services.console.finale import FinaleResult
from services.e2e import drive_console_run
from services.honeypot.session import COOKIE_NAME

REPO_ROOT = Path(__file__).resolve().parent.parent


class _StubProducer:
    def produce(self, topic, key, value, callback=None) -> None:
        return None

    def poll(self, timeout=0) -> int:
        return 0

    def flush(self, timeout=0) -> int:
        return 0


def _stub_http_client() -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        headers = {}
        if COOKIE_NAME not in request.headers.get("cookie", ""):
            headers["Set-Cookie"] = f"{COOKIE_NAME}={uuid.uuid4()}; Path=/"
        return httpx.Response(200, headers=headers, json={"ok": True})

    return httpx.Client(transport=httpx.MockTransport(handler), base_url="http://testhoneypot")


def _make_console_client(monkeypatch, finale_result: FinaleResult) -> TestClient:
    import services.console.app as console_app

    monkeypatch.setattr(console_app, "kafka_producer_factory", _StubProducer)
    monkeypatch.setattr(console_app, "http_client_factory", _stub_http_client)
    monkeypatch.setattr(console_app, "llm_client_factory", lambda: None)
    monkeypatch.setattr(
        console_app,
        "finale_runner",
        lambda *, on_state_change, **_kwargs: on_state_change(finale_result),
    )
    return TestClient(console_app.app, base_url="http://127.0.0.1:8090")


def test_drive_console_run_stall_path(monkeypatch):
    with _make_console_client(monkeypatch, FinaleResult(state="ready")) as client:
        path, finale = drive_console_run(
            client, villain_slug="386-killer-croc", poll_interval_s=0.0
        )
    assert path == "stall"
    assert finale["state"] == "ready"
    assert finale["terminal"] is True


def test_drive_console_run_batbot_path(monkeypatch):
    with _make_console_client(monkeypatch, FinaleResult(state="ready")) as client:
        for _ in range(20):
            path, finale = drive_console_run(
                client, villain_slug="538-ras-al-ghul", poll_interval_s=0.0
            )
            if path == "bat bot":
                assert finale["state"] == "ready"
                assert finale["terminal"] is True
                return
    pytest.fail("538-ras-al-ghul never reached bat bot path across 20 runs")


def test_drive_console_run_raises_on_failed_finale(monkeypatch):
    failed = FinaleResult(state="failed", reason="warehouse busy")
    with _make_console_client(monkeypatch, failed) as client:
        with pytest.raises(RuntimeError, match="warehouse busy"):
            drive_console_run(client, villain_slug="386-killer-croc", poll_interval_s=0.0)


def test_e2e_scaffolding_and_browser_checklist():
    makefile = (REPO_ROOT / "Makefile").read_text(encoding="utf-8")
    assert "e2e:" in makefile
    assert "python -m services.e2e" in makefile

    html = (REPO_ROOT / "console" / "index.html").read_text(encoding="utf-8")
    assert 'id="simulation-frame"' in html
    assert "SIMULATION" in html

    app_js = (REPO_ROOT / "console" / "app.js").read_text(encoding="utf-8")
    assert re.search(r"\brequestFullscreen\s*\(", app_js) is None
    assert "acknowledged: true" in app_js
    assert 'maxlength: "2000"' in app_js

    exercises = (REPO_ROOT / "docs" / "exercises.md").read_text(encoding="utf-8")
    assert "SIMULATION frame always visible" in exercises
    assert "No fullscreen" in exercises
    assert "Consent panel blocks the chat" in exercises

"""services.console.app, exercised against a fake HTTP transport and a fake
Kafka producer - the same seam services/honeypot/app.py's own
HONEYPOT_DISABLE_KAFKA / _NullProducer gives that service's tests. The real
integration (a live honeypot and Redpanda, a console session's attempt/
request events correlating on attempt_id and session_id, read back with
`rpk topic consume`) is verified manually for the Phase 8 checkpoint - this
file checks the API's own request handling and bookkeeping in isolation.
"""

from __future__ import annotations

import json
import logging
import threading
import uuid
from datetime import UTC, datetime
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient

from services.console import batbot
from services.console import state as console_state
from services.console.finale import FinaleResult
from services.honeypot.session import COOKIE_NAME
from services.simulator.catalog import gated_techniques, load_villains
from services.simulator.pathologies import PathologyConfig


class _FakeProducer:
    def __init__(self) -> None:
        self.messages: list[tuple[str, bytes, bytes]] = []

    def produce(self, topic, key, value, callback=None) -> None:
        self.messages.append((topic, key, value))

    def poll(self, timeout=0) -> int:
        return 0

    def flush(self, timeout=0) -> int:
        return 0


def _fake_http_client() -> httpx.Client:
    """A fresh MockTransport-backed client per console session - each needs
    its own cookie jar, exactly like a real browser session would, so the
    honeypot's per-session cookie mint doesn't leak between two players."""

    def handler(request: httpx.Request) -> httpx.Response:
        headers = {}
        if COOKIE_NAME not in request.headers.get("cookie", ""):
            headers["Set-Cookie"] = f"{COOKIE_NAME}={uuid.uuid4()}; Path=/"
        return httpx.Response(200, headers=headers, json={"ok": True})

    return httpx.Client(transport=httpx.MockTransport(handler), base_url="http://testhoneypot")


@pytest.fixture
def client(monkeypatch):
    import services.console.app as console_app

    monkeypatch.setattr(console_app, "kafka_producer_factory", _FakeProducer)
    monkeypatch.setattr(console_app, "http_client_factory", _fake_http_client)
    # Explicit, not just an accident of the ambient environment lacking the
    # key: tests must never make a real Gemini call, the same way the triage
    # test suite never does. Forcing this here means a developer running
    # tests locally with GEMINI_API_KEY genuinely exported still gets the
    # deterministic zero-credential path, not a flaky real-network test.
    monkeypatch.setattr(console_app, "llm_client_factory", lambda: None)
    # The finale pipeline (services/console/finale.py) opens the real
    # data/warehouse.duckdb and spawns a real `dbt build` subprocess -
    # neither of which the three seams above touch. Without this, every
    # test that finishes a session would start a genuine background
    # pipeline against production data. A no-op stands in, the same way
    # the other three seams keep this suite off real infrastructure.
    monkeypatch.setattr(console_app, "finale_runner", lambda **kwargs: None)
    # TestClient's default Host is "testserver", which the API rejects.
    with TestClient(console_app.app, base_url="http://127.0.0.1:8090") as c:
        yield c


def test_list_villains_returns_all_twelve_with_live_gating(client):
    resp = client.get("/api/villains")
    assert resp.status_code == 200
    villains = resp.json()
    assert len(villains) == 12
    by_slug = {v["slug"]: v for v in villains}

    # Killer Croc: stage 3 has zero gated techniques for him (docs/03, docs/07
    # - his int-19 wall). The live-gating requirement in docs/08 means this
    # must be visible before the player commits, not discovered mid-run.
    croc = by_slug["386-killer-croc"]
    stage_3 = next(r for r in croc["stage_reach"] if r["stage"] == 3)
    assert stage_3["available"] == 0
    assert stage_3["total"] > 0

    # Ra's al Ghul clears every min_intelligence gate (docs/06 Phase 2
    # checkpoint) - stage 1 should show him with the full stage-1 catalog.
    ras = by_slug["538-ras-al-ghul"]
    stage_1 = next(r for r in ras["stage_reach"] if r["stage"] == 1)
    assert stage_1["available"] == stage_1["total"]


def test_create_session_enters_stage_one_with_gated_candidates(client):
    resp = client.post("/api/session", json={"villain_slug": "538-ras-al-ghul"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["stage"]["stage_num"] == 1
    assert body["session_id"]  # the honeypot's own session_id, learned via warm-up
    villain = load_villains()["538-ras-al-ghul"]
    expected = {t.technique_id for t in gated_techniques(villain, 1)}
    assert {t["technique_id"] for t in body["stage"]["available"]} == expected


def test_create_session_rejects_unknown_villain(client):
    resp = client.post("/api/session", json={"villain_slug": "not-a-real-villain"})
    assert resp.status_code == 404


def test_attempt_rejects_a_technique_not_offered_this_stage(client):
    session = client.post("/api/session", json={"villain_slug": "538-ras-al-ghul"}).json()
    resp = client.post(
        f"/api/session/{session['console_session_id']}/attempt",
        json={"technique_id": "deploy_batbot"},  # a stage-4 technique, not stage 1
    )
    assert resp.status_code == 400


def test_first_attempt_of_a_stage_is_labeled_initial(client):
    session = client.post("/api/session", json={"villain_slug": "538-ras-al-ghul"}).json()
    technique_id = session["stage"]["available"][0]["technique_id"]
    resp = client.post(
        f"/api/session/{session['console_session_id']}/attempt",
        json={"technique_id": technique_id, "parameters": {"aggression": "high"}},
    )
    assert resp.status_code == 200
    assert resp.json()["event"]["decision"] == "initial"


def test_attempt_on_unknown_session_is_404(client):
    resp = client.post(f"/api/session/{uuid.uuid4()}/attempt", json={"technique_id": "port_sweep"})
    assert resp.status_code == 404


def test_a_played_session_reaches_a_terminal_state_and_finishes_exactly_once(client):
    """Drives a real session to completion via the API alone - retry the
    current technique, or pivot to the first still-untried candidate - the
    same envelope the headless autopilot operates within (Phase 8's
    "choice inside the envelope" decision). Verifies the run always reaches
    a terminal state (docs/08: clears or stalls, nothing else) and that
    finishing publishes exactly one attack_run event, not zero and not two."""
    import services.console.app as console_app

    session = client.post("/api/session", json={"villain_slug": "386-killer-croc"}).json()
    console_session_id = session["console_session_id"]

    for _ in range(500):
        state = client.get(f"/api/session/{console_session_id}/state").json()
        if state["finished"]:
            break
        # Try the stage's candidates in order until one is accepted: the
        # server rejects only a technique that's already been tried and
        # abandoned this stage (not the current/last one), so this always
        # finds either a legitimate retry or an untried pivot target as long
        # as the run itself isn't over.
        resp = None
        for candidate in state["stage"]["available"]:
            resp = client.post(
                f"/api/session/{console_session_id}/attempt",
                json={"technique_id": candidate["technique_id"]},
            )
            if resp.status_code == 200:
                break
        assert resp is not None and resp.status_code == 200, resp.text if resp else "no candidates"
    else:
        pytest.fail("session never reached a terminal state within 500 attempts")

    final_state = client.get(f"/api/session/{console_session_id}/state").json()
    assert final_state["finished"] is True
    assert final_state["run_outcome"] in ("cleared", "stalled")

    # Exactly one attack_run event published for this run_id - not zero
    # (finish() never called) and not two (a double-finish bug).
    run_events = [
        json.loads(value)
        for _, _, value in console_app.app.state.producer.messages
        if json.loads(value)["event_kind"] == "attack_run"
    ]
    assert len(run_events) == 1
    assert run_events[0]["session_source"] == "console"

    # Idempotent explicit finish: calling it again after the run already
    # ended must not publish a second attack_run.
    client.post(f"/api/session/{console_session_id}/finish")
    run_events_after = [
        json.loads(value)
        for _, _, value in console_app.app.state.producer.messages
        if json.loads(value)["event_kind"] == "attack_run"
    ]
    assert len(run_events_after) == 1


def _play_to_stage_four(client, console_session_id: str) -> dict | None:
    """Drives a session through stages 1-3 with whatever's offered, stopping
    the instant stage 4 is reached. Returns `None` (not a failure - a real,
    if unlikely, outcome for any villain, since a console session's rng is
    genuinely unseeded, docs/06 Phase 8) if the run stalls before ever
    getting there. Killer Croc specifically never reaches stage 4 (docs/07)."""
    for _ in range(200):
        state = client.get(f"/api/session/{console_session_id}/state").json()
        if state["finished"]:
            return None
        if state["stage"]["stage_num"] == 4:
            return state
        resp = None
        for candidate in state["stage"]["available"]:
            resp = client.post(
                f"/api/session/{console_session_id}/attempt",
                json={"technique_id": candidate["technique_id"]},
            )
            if resp.status_code == 200:
                break
        assert resp is not None and resp.status_code == 200, resp.text if resp else "no candidates"
    pytest.fail("never reached stage 4 or finished within 200 attempts")


def _one_attempt_to_clear_stage_four(client, villain_slug: str) -> tuple[str, dict] | None:
    """One real playthrough: fresh session, played to stage 4, then stage 4
    attempted with any technique EXCEPT deploy_batbot - retrying or pivoting
    through the offered candidates, the same envelope the headless autopilot
    works in. Excluding deploy_batbot is the point: it proves the bat bot is
    the payload for clearing stage 4 by any route, not a deploy_batbot side
    effect. Returns `(console_session_id, success_event_body)` once stage 4
    clears, `None` if the run stalls first - never fails the test itself, so
    the caller can retry with a completely independent fresh session."""
    session = client.post("/api/session", json={"villain_slug": villain_slug}).json()
    console_session_id = session["console_session_id"]
    if _play_to_stage_four(client, console_session_id) is None:
        return None
    for _ in range(50):
        state = client.get(f"/api/session/{console_session_id}/state").json()
        if state["finished"]:
            return None
        resp = None
        for candidate in state["stage"]["available"]:
            if candidate["technique_id"] == "deploy_batbot":
                continue
            resp = client.post(
                f"/api/session/{console_session_id}/attempt",
                json={"technique_id": candidate["technique_id"]},
            )
            if resp.status_code == 200:
                break
        if resp is None or resp.status_code != 200:
            return None  # only deploy_batbot left to try - abandon this playthrough
        body = resp.json()
        if body["event"]["outcome"] == "success":
            return console_session_id, body
    return None


def _clear_stage_four(client, villain_slug: str) -> tuple[str, dict]:
    """Real playthroughs (real unseeded rng, docs/06 Phase 8) until one
    clears stage 4. Each failed playthrough is abandoned outright rather than
    retried in place, since a stall anywhere ends that session for good.
    Bounded, not infinite."""
    for _ in range(20):
        result = _one_attempt_to_clear_stage_four(client, villain_slug)
        if result is not None:
            return result
    pytest.fail(f"{villain_slug} never cleared stage 4 across 20 fresh sessions")


def test_clearing_stage_four_delivers_the_bat_bot_instead_of_finishing(client):
    """The bat bot is the payload for a cleared run (docs/08): clearing stage
    4 with any technique - here deliberately not deploy_batbot - must set
    batbot_pending and must NOT finish the run, because completion waits for
    the conversation to reach reveal."""
    console_session_id, body = _clear_stage_four(client, "538-ras-al-ghul")
    assert body["event"]["outcome"] == "success"
    assert body["event"]["technique_id"] != "deploy_batbot"
    assert body["session"]["batbot_pending"] is True
    assert body["session"]["finished"] is False
    assert body["session"]["stage"] is None  # no stage-5 menu to show

    # /finish still works as an escape hatch mid-bat-bot-pending, and reads
    # as "cleared" - stage 4 (the real gate) was already cleared.
    finish_resp = client.post(f"/api/session/{console_session_id}/finish")
    assert finish_resp.status_code == 200
    assert finish_resp.json()["finished"] is True
    assert finish_resp.json()["run_outcome"] == "cleared"
    assert finish_resp.json()["batbot_pending"] is False


def test_full_bat_bot_conversation_via_the_api_reaches_reveal_and_finishes_the_run(client):
    """End-to-end through the real API surface: stage 4 clears,
    /batbot/start opens the conversation, /batbot/reply is called
    repeatedly with an engaged reply until reveal, and only then does the
    console session finish - with exactly one attack_run published."""
    import services.console.app as console_app

    console_session_id, _body = _clear_stage_four(client, "538-ras-al-ghul")

    start_resp = client.post(
        f"/api/session/{console_session_id}/batbot/start", json={"acknowledged": True}
    )
    assert start_resp.status_code == 200, start_resp.text
    start_body = start_resp.json()
    assert start_body["event"]["speaker"] == "bot"
    assert start_body["event"]["turn_number"] == 1
    assert start_body["event"]["objective"] == "rapport"
    assert start_body["session"]["finished"] is False

    engaged_reply = "My name is Bruce and I'm calling from Gotham."
    last_body = None
    for _ in range(10):
        reply_resp = client.post(
            f"/api/session/{console_session_id}/batbot/reply",
            json={"user_text": engaged_reply},
        )
        assert reply_resp.status_code == 200, reply_resp.text
        last_body = reply_resp.json()
        if last_body["session"]["finished"]:
            break
    else:
        pytest.fail("bat bot conversation never reached reveal within 10 replies")

    assert last_body["bot_event"]["objective"] == "reveal"
    assert 3 <= last_body["bot_event"]["turn_number"] <= 5
    assert last_body["session"]["run_outcome"] == "cleared"
    assert last_body["session"]["batbot_pending"] is False

    # Calling /batbot/start again now must not silently restart it.
    restart_resp = client.post(f"/api/session/{console_session_id}/batbot/start")
    assert restart_resp.status_code == 409

    # Filtered to THIS test's own session_id, not the whole shared producer
    # log: _clear_stage_four abandons any playthrough that doesn't clear
    # stage 4, and an abandoned session
    # that stalled naturally along the way legitimately published its own
    # real attack_run - that's correct behavior, not a double-finish bug on
    # THIS session, so counting the whole log would be the wrong assertion.
    session_id = last_body["session"]["session_id"]
    all_events = [json.loads(value) for _, _, value in console_app.app.state.producer.messages]
    run_events = [
        e for e in all_events if e["event_kind"] == "attack_run" and e["session_id"] == session_id
    ]
    assert len(run_events) == 1
    chat_events = [
        e for e in all_events if e["event_kind"] == "chat_turn" and e["session_id"] == session_id
    ]
    assert len(chat_events) >= 5  # at least the 3-turn floor's worth of rows
    assert any(e["speaker"] == "user" for e in chat_events)
    assert all(e["user_text"] is None for e in chat_events if e["speaker"] == "bot")
    # No key: the scripted lines are the bot, not a stand-in for a failed call.
    assert all(e["fallback"] is False for e in chat_events if e["speaker"] == "bot")


def test_batbot_reply_before_start_is_rejected(client):
    console_session_id, _body = _clear_stage_four(client, "538-ras-al-ghul")
    resp = client.post(
        f"/api/session/{console_session_id}/batbot/reply", json={"user_text": "hello"}
    )
    assert resp.status_code == 409


def test_batbot_start_before_stage_four_is_cleared_is_rejected(client):
    session = client.post("/api/session", json={"villain_slug": "538-ras-al-ghul"}).json()
    resp = client.post(f"/api/session/{session['console_session_id']}/batbot/start")
    assert resp.status_code == 409


@pytest.mark.parametrize("body", [None, {}, {"acknowledged": False}])
def test_batbot_start_without_consent_is_refused(client, body):
    """docs/06 Phase 9: the endpoint refuses on its own, not only because the
    SPA shows the notice first."""
    import services.console.app as console_app

    console_session_id, _body = _clear_stage_four(client, "538-ras-al-ghul")
    resp = client.post(f"/api/session/{console_session_id}/batbot/start", json=body)
    assert resp.status_code == 400

    session = console_app.app.state.registry.get(console_session_id)
    assert session.batbot is None
    assert session.consent_acknowledged_at is None
    events = [json.loads(value) for _, _, value in console_app.app.state.producer.messages]
    assert not [
        e
        for e in events
        if e["event_kind"] == "chat_turn" and e["session_id"] == session.machine.session_id
    ]


def test_batbot_start_with_consent_records_when_it_was_given(client):
    console_session_id, body = _clear_stage_four(client, "538-ras-al-ghul")
    assert body["session"]["consent_acknowledged_at"] is None

    before = datetime.now(UTC)
    resp = client.post(
        f"/api/session/{console_session_id}/batbot/start", json={"acknowledged": True}
    )
    assert resp.status_code == 200, resp.text
    recorded = datetime.fromisoformat(resp.json()["session"]["consent_acknowledged_at"])
    assert before <= recorded <= datetime.now(UTC)


def test_console_sessions_run_with_pathologies_on(client):
    """By decision (services/console/state.py, docs/08): they corrupt only the
    observed stream, and console sessions are not scored."""
    import services.console.app as console_app

    session = client.post("/api/session", json={"villain_slug": "538-ras-al-ghul"}).json()
    client.post(f"/api/session/{session['console_session_id']}/finish")

    (run,) = [
        e
        for _, _, value in console_app.app.state.producer.messages
        if (e := json.loads(value))["event_kind"] == "attack_run"
    ]
    assert run["pathologies_enabled"]
    assert run["pathologies_enabled"] == sorted(PathologyConfig.load().enabled)


def _chat_rows(console_app, session_id: str) -> list[dict]:
    events = [json.loads(value) for _, _, value in console_app.app.state.producer.messages]
    return [e for e in events if e["event_kind"] == "chat_turn" and e["session_id"] == session_id]


def _raise_connect_error(**_kwargs):
    raise httpx.ConnectError("gemini is unreachable")


def _raise_unexpected_error(**_kwargs):
    raise ValueError("not a transport error")


def _empty_reply(**_kwargs):
    return SimpleNamespace(text="", usage_metadata=None)


@pytest.mark.parametrize(
    "generate_content", [_raise_connect_error, _raise_unexpected_error, _empty_reply]
)
def test_a_failing_gemini_call_still_gets_a_full_conversation(
    client, monkeypatch, generate_content
):
    import services.console.app as console_app

    monkeypatch.setattr(batbot, "TRANSPORT_BACKOFF_S", 0)
    console_session_id, _body = _clear_stage_four(client, "538-ras-al-ghul")
    llm = SimpleNamespace(models=SimpleNamespace(generate_content=generate_content))
    monkeypatch.setattr(console_app.app.state, "llm_client", llm)

    url = f"/api/session/{console_session_id}/batbot"
    resp = client.post(f"{url}/start", json={"acknowledged": True})
    assert resp.status_code == 200, resp.text
    for _ in range(10):
        resp = client.post(f"{url}/reply", json={"user_text": "My name is Bruce, from Gotham."})
        assert resp.status_code == 200, resp.text
        if resp.json()["session"]["finished"]:
            break
    else:
        pytest.fail("bat bot conversation never reached reveal")

    rows = _chat_rows(console_app, resp.json()["session"]["session_id"])
    bot_rows = [r for r in rows if r["speaker"] == "bot"]
    assert bot_rows[-1]["objective"] == "reveal"
    assert all(r["bot_text"] and r["fallback"] is True for r in bot_rows)
    assert all(r["fallback"] is None for r in rows if r["speaker"] == "user")


def test_batbot_reply_is_capped_in_length(client):
    console_session_id, _body = _clear_stage_four(client, "538-ras-al-ghul")
    url = f"/api/session/{console_session_id}/batbot"
    client.post(f"{url}/start", json={"acknowledged": True})

    assert client.post(f"{url}/reply", json={"user_text": "a" * 2001}).status_code == 422
    assert client.post(f"{url}/reply", json={"user_text": "a" * 2000}).status_code == 200


@pytest.mark.parametrize(
    ("origin", "allowed"),
    [
        ("http://127.0.0.1:8091", True),
        ("http://localhost:8091", True),
        ("http://evil.example", False),
        ("null", False),  # a page opened from disk, or a sandboxed frame
    ],
)
def test_only_the_spa_origin_passes_the_cors_preflight(client, origin, allowed):
    resp = client.options(
        "/api/session",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert resp.headers.get("access-control-allow-origin") == (origin if allowed else None)


@pytest.mark.parametrize(
    ("host", "status"), [("127.0.0.1:8090", 200), ("localhost:8090", 200), ("evil.example", 400)]
)
def test_only_a_loopback_host_header_is_served(client, host, status):
    assert client.get("/healthz", headers={"Host": host}).status_code == status


def test_a_finished_session_is_freed_once_its_finale_ends(client, monkeypatch):
    import services.console.app as console_app

    done = threading.Event()

    def runner(*, on_state_change, **_kwargs):
        on_state_change(FinaleResult(state="ready"))
        done.set()

    registry = console_app.app.state.registry
    monkeypatch.setattr(registry, "_finale_runner", runner)
    session = client.post("/api/session", json={"villain_slug": "538-ras-al-ghul"}).json()
    console_session_id = session["console_session_id"]
    technique_id = session["stage"]["available"][0]["technique_id"]
    http_client = registry.get(console_session_id).machine.http_client
    assert not http_client.is_closed

    url = f"/api/session/{console_session_id}"
    client.post(f"{url}/finish")
    assert done.wait(timeout=5)

    assert http_client.is_closed
    with pytest.raises(KeyError):
        registry.get(console_session_id)
    assert client.get(f"{url}/finale/status").json()["state"] == "ready"
    assert client.get(f"{url}/state").json()["finished"] is True
    assert client.post(f"{url}/finish").json()["finished"] is True
    attempt = client.post(f"{url}/attempt", json={"technique_id": technique_id})
    assert attempt.status_code == 409


def test_live_sessions_are_capped_finished_ones_going_first(client, monkeypatch, caplog):
    import services.console.app as console_app

    monkeypatch.setattr(console_state, "MAX_LIVE_SESSIONS", 3)
    registry = console_app.app.state.registry
    callbacks = []
    started = threading.Event()

    def runner(*, on_state_change, **_kwargs):
        callbacks.append(on_state_change)  # a finale still running
        started.set()

    monkeypatch.setattr(registry, "_finale_runner", runner)

    def create() -> tuple[str, httpx.Client]:
        body = client.post("/api/session", json={"villain_slug": "538-ras-al-ghul"}).json()
        console_session_id = body["console_session_id"]
        return console_session_id, registry.get(console_session_id).machine.http_client

    first, second, third = create(), create(), create()
    client.post(f"/api/session/{second[0]}/finish")
    assert started.wait(timeout=5)

    # Over the cap: the finished session goes, though it is not the oldest.
    fourth = create()
    assert second[1].is_closed
    assert not first[1].is_closed
    assert client.get(f"/api/session/{second[0]}/state").status_code == 200
    # Its finale was still running, and its status keeps updating.
    callbacks[0](FinaleResult(state="ready"))
    assert client.get(f"/api/session/{second[0]}/finale/status").json()["state"] == "ready"

    # None finished: the one idle longest goes as stalled with attack_run and released state.
    assert client.get(f"/api/session/{first[0]}/state").status_code == 200
    with caplog.at_level(logging.WARNING, logger="services.console.state"):
        create()
    assert third[1].is_closed
    assert not first[1].is_closed
    assert not fourth[1].is_closed
    evicted = client.get(f"/api/session/{third[0]}/state")
    assert evicted.status_code == 200
    state_body = evicted.json()
    assert state_body["finished"] is True
    assert state_body["run_outcome"] == "stalled"
    assert state_body["batbot_pending"] is False
    assert state_body["stage"] is None
    assert client.get(f"/api/session/{third[0]}/finale/status").json()["state"] == "pending"
    assert len(callbacks) == 1
    events = [json.loads(v) for _, _, v in console_app.app.state.producer.messages]
    runs = [
        e
        for e in events
        if e["event_kind"] == "attack_run" and e["session_id"] == state_body["session_id"]
    ]
    assert [r["run_outcome"] for r in runs] == ["stalled"]
    assert any(third[0] in r.message for r in caplog.records)


def test_evicting_batbot_pending_session_finishes_as_stalled(client, monkeypatch):
    import services.console.app as console_app

    monkeypatch.setattr(console_state, "MAX_LIVE_SESSIONS", 3)
    registry = console_app.app.state.registry
    finales = []
    monkeypatch.setattr(registry, "_finale_runner", lambda **kwargs: finales.append(kwargs))

    pending_id, pending_body = _clear_stage_four(client, "538-ras-al-ghul")
    assert pending_body["session"]["batbot_pending"] is True
    pending_session_id = pending_body["session"]["session_id"]
    pending_http = registry.get(pending_id).machine.http_client
    finales_before = len(finales)

    for _ in range(3):
        client.post("/api/session", json={"villain_slug": "538-ras-al-ghul"})

    assert pending_http.is_closed
    assert len(finales) == finales_before
    evicted = client.get(f"/api/session/{pending_id}/state")
    assert evicted.status_code == 200
    state_body = evicted.json()
    assert state_body["finished"] is True
    assert state_body["run_outcome"] == "stalled"
    assert state_body["batbot_pending"] is False
    assert state_body["max_stage_reached"] == 4

    events = [json.loads(v) for _, _, v in console_app.app.state.producer.messages]
    runs = [
        e
        for e in events
        if e["event_kind"] == "attack_run" and e["session_id"] == pending_session_id
    ]
    assert len(runs) == 1
    assert runs[0]["run_outcome"] == "stalled"
    assert runs[0]["max_stage_reached"] == 4

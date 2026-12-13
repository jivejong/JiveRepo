"""Joker's absurd methods, sent over a real socket.

test_honeypot_routing.py drives the app through TestClient, which never goes
near uvicorn's HTTP parser. The default parser (httptools) answers a method it
does not know with a 400 before the app runs, so the request is never logged.
This test starts uvicorn with the parser the container's CMD asks for.
"""

import json
import os
import threading
import time
from pathlib import Path

import httpx
import pytest
import uvicorn

os.environ["HONEYPOT_DISABLE_KAFKA"] = "true"

from services.honeypot.app import app  # noqa: E402
from services.simulator.signatures import _ABSURD_METHODS  # noqa: E402

DOCKERFILE = Path(__file__).parents[1] / "services" / "honeypot" / "Dockerfile"


class _CapturingProducer:
    def __init__(self):
        self.values = []

    def produce(self, topic, key=None, value=None, callback=None):
        self.values.append(value)

    def poll(self, *a):
        return 0

    def flush(self, *a):
        return 0


def _container_http_parser() -> str:
    """The --http value in the Dockerfile's CMD; uvicorn's default without one."""
    for line in DOCKERFILE.read_text(encoding="utf-8").splitlines():
        if line.startswith("CMD "):
            args = json.loads(line.removeprefix("CMD "))
            return args[args.index("--http") + 1] if "--http" in args else "auto"
    raise AssertionError(f"no CMD line in {DOCKERFILE}")


@pytest.fixture(scope="module")
def server():
    config = uvicorn.Config(
        app, host="127.0.0.1", port=0, http=_container_http_parser(), log_level="critical"
    )
    running = uvicorn.Server(config)
    thread = threading.Thread(target=running.run, daemon=True)
    thread.start()
    deadline = time.monotonic() + 10
    while not running.started:
        assert thread.is_alive() and time.monotonic() < deadline, "uvicorn did not start"
        time.sleep(0.01)
    port = running.servers[0].sockets[0].getsockname()[1]
    yield f"http://127.0.0.1:{port}"
    running.should_exit = True
    thread.join(timeout=10)


@pytest.mark.parametrize("method", _ABSURD_METHODS)
def test_absurd_method_reaches_the_app_and_is_logged(server, method):
    producer = _CapturingProducer()
    app.state.producer = producer
    with httpx.Client(base_url=server, trust_env=False) as client:
        response = client.request(method, "/admin")
    assert response.status_code == 401  # /admin's canned status, not the parser's 400
    assert [json.loads(v)["http_method"] for v in producer.values] == [method]

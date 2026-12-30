import json

import httpx
import pytest


class FakeOllama:
    """Stands in for the Ollama server at the network boundary."""

    def __init__(self):
        self.requests = []
        self.answer(action="move", target_folder="Documents/Personal", confidence=0.9)

    def answer(self, **fields):
        self.reply = json.dumps({"reason": "because"} | fields)

    def handle(self, transport, request):
        self.requests.append(request)
        return httpx.Response(200, json={"choices": [{"message": {"content": self.reply}}]})


@pytest.fixture(autouse=True)
def ollama(monkeypatch):
    for name in ("CLEANUP_OLLAMA_URL", "CLEANUP_TEXT_MODEL", "CLEANUP_VISION_MODEL"):
        monkeypatch.delenv(name, raising=False)
    fake = FakeOllama()
    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", lambda *args: fake.handle(*args))
    return fake

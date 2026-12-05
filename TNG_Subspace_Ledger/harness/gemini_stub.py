"""A stand-in for Gemini, so synthesis outcomes are repeatable and cost nothing."""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8099
PROMPT_TOKENS = 11
COMPLETION_TOKENS = 22


class GeminiStub(ThreadingHTTPServer):
    def __init__(self):
        super().__init__(("127.0.0.1", PORT), GeminiHandler)
        self.requests: list[dict] = []
        self.status = 200
        # None means the connection is dropped without any reply.
        self.reply: bytes | None = b""
        threading.Thread(target=self.serve_forever, daemon=True).start()

    def answer(self, text: str, finish_reason: str = "STOP") -> None:
        envelope = {
            "candidates": [{"finishReason": finish_reason, "content": {"parts": [{"text": text}]}}],
            "usageMetadata": {"promptTokenCount": PROMPT_TOKENS, "candidatesTokenCount": COMPLETION_TOKENS},
        }
        self.status, self.reply = 200, json.dumps(envelope).encode()

    def fail(self, status: int) -> None:
        self.status, self.reply = status, b"{}"

    def drop(self) -> None:
        self.reply = None


class GeminiHandler(BaseHTTPRequestHandler):
    server: GeminiStub

    def do_POST(self) -> None:
        self.server.requests.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        if self.server.reply is None:
            self.close_connection = True
            return
        self.send_response(self.server.status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(self.server.reply)))
        self.end_headers()
        self.wfile.write(self.server.reply)

    def log_message(self, format: str, *args) -> None:
        pass

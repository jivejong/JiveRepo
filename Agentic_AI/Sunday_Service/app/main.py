from collections.abc import Iterator
import json
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError

from app.gemini_agents import GeminiAgentAdapter
from app.models import ServiceInput
from app.orchestrator import run_service

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

app = FastAPI(title="Sunday Service")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def format_sse(event: str, payload: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(payload)}\n\n"


def get_agent_adapter() -> GeminiAgentAdapter:
    return GeminiAgentAdapter()


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/service/stream")
def stream_service(
    subject: str = "",
    mock_tts: bool = False,
    agent: GeminiAgentAdapter = Depends(get_agent_adapter),
) -> StreamingResponse:
    try:
        service_input = ServiceInput(subject=subject, mock_tts=mock_tts)
    except ValidationError as exc:
        message = exc.errors()[0]["msg"]
        raise HTTPException(
            status_code=422,
            detail=f"Invalid subject ({subject!r}): {message}",
        ) from exc

    def event_stream() -> Iterator[str]:
        for event_name, payload in run_service(service_input, agent):
            yield format_sse(event_name, payload)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )

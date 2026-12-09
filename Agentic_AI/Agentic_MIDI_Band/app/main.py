import json
import os
from collections.abc import AsyncIterator
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from app.orchestrator import stream_cycle_events
from app.sanitizer import BlackboardRequest

ROOT_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = ROOT_DIR / "static"


def parse_auto_jam_cap() -> int:
    raw = os.getenv("AUTO_JAM_CAP", "8").strip()
    try:
        cap = int(raw)
    except ValueError as exc:
        raise ValueError(f"AUTO_JAM_CAP must be an integer >= 1, got {raw!r}") from exc
    if cap < 1:
        raise ValueError(f"AUTO_JAM_CAP must be >= 1, got {cap}")
    return cap


load_dotenv(ROOT_DIR / ".env")
AUTO_JAM_CAP = parse_auto_jam_cap()

app = FastAPI(title="Agentic_MIDI_Band")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/config")
def get_config() -> dict[str, int]:
    return {"auto_jam_cap": AUTO_JAM_CAP}


@app.post("/api/cycle")
async def post_cycle(request: BlackboardRequest) -> StreamingResponse:
    async def event_stream() -> AsyncIterator[str]:
        async for event_name, payload in stream_cycle_events(request):
            yield f"event: {event_name}\ndata: {json.dumps(payload)}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )

"""FastAPI application serving the Rap_Battle UI and SSE battle API."""

from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from app.agents import create_genai_client
from app.models import BattleSession, BattleStartRequest
from app.orchestrator import stream_battle_events

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="Rap_Battle")
sessions: dict[str, BattleSession] = {}
_genai_client = None


def _get_client():
    global _genai_client
    if _genai_client is None:
        _genai_client = create_genai_client()
    return _genai_client


@app.exception_handler(RequestValidationError)
async def validation_error_handler(_request, exc: RequestValidationError) -> JSONResponse:
    """Return a flat error message for boundary validation failures."""
    first = exc.errors()[0] if exc.errors() else {}
    message = str(first.get("msg", "Invalid request.")).removeprefix("Value error, ")
    return JSONResponse(status_code=422, content={"error": message})


@app.post("/api/battle/start")
async def start_battle(payload: BattleStartRequest) -> dict[str, object]:
    """Validate battle input (DC-01) and create an ephemeral battle session."""
    session_id = uuid4().hex[:12]
    session = BattleSession(
        session_id=session_id,
        subject=payload.subject,
        mock_tts=payload.mock_tts,
        bars_per_verse=payload.bars_per_verse,
        max_rounds=payload.max_rounds,
        heat_threshold=payload.heat_threshold,
    )
    sessions[session_id] = session
    return {
        "session_id": session_id,
        "subject": session.subject,
        "mock_tts": session.mock_tts,
        "bars_per_verse": session.bars_per_verse,
        "max_rounds": session.max_rounds,
        "heat_threshold": session.heat_threshold,
    }


@app.get("/api/battle/{session_id}/events")
async def battle_events(session_id: str) -> StreamingResponse:
    """Stream battle events over SSE for an active session."""
    session = sessions.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail=f"Unknown session_id: {session_id}")
    return StreamingResponse(
        stream_battle_events(session, _get_client()),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
async def index() -> FileResponse:
    """Serve the Vanilla HTML/CSS/JS battle stage."""
    return FileResponse(STATIC_DIR / "index.html")

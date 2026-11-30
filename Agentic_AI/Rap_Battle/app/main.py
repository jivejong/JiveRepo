"""FastAPI application serving the Rap_Battle UI and SSE battle API."""

from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from app.agents import (
    create_genai_client,
    evaluate_heat_index,
    generate_judge_verdict,
    generate_mc_verse,
    generate_moderator_intro,
    generate_security_intervention,
)
from app.models import BattleSession, BattleStartRequest
from app.orchestrator import (
    HeatEvaluator,
    JudgeVerdictFn,
    ModeratorIntroFn,
    SecurityResponder,
    VerseGenerator,
    stream_battle_events,
)
from app.tts import synthesize_speech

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


def get_verse_generator() -> VerseGenerator:
    """Return the default Gemini verse generator."""
    client = _get_client()

    async def _generate(mc, round_num, subject, history):
        return await generate_mc_verse(client, mc, round_num, subject, history)

    return _generate


def get_heat_evaluator() -> HeatEvaluator:
    """Return the default Gemini Heat Index evaluator."""
    client = _get_client()

    async def _evaluate(mc, round_num, subject, bars):
        return await evaluate_heat_index(client, mc, round_num, subject, bars)

    return _evaluate


def get_security_responder() -> SecurityResponder:
    """Return the default Gemini Security intervention generator."""
    client = _get_client()

    async def _respond(mc, round_num, heat_index):
        return await generate_security_intervention(client, mc, round_num, heat_index)

    return _respond


def get_moderator_intro() -> ModeratorIntroFn:
    """Return the default Gemini Moderator intro + coin toss generator."""
    client = _get_client()

    async def _intro(subject):
        return await generate_moderator_intro(client, subject)

    return _intro


def get_judge_verdict() -> JudgeVerdictFn:
    """Return the default Gemini Judge verdict evaluator."""
    client = _get_client()

    async def _judge(subject, transcript):
        return await generate_judge_verdict(client, subject, transcript)

    return _judge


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
    )
    sessions[session_id] = session
    return {
        "session_id": session_id,
        "subject": session.subject,
        "mock_tts": session.mock_tts,
    }


@app.get("/api/battle/{session_id}/events")
async def battle_events(session_id: str) -> StreamingResponse:
    """Stream battle events over SSE for an active session."""
    session = sessions.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail=f"Unknown session_id: {session_id}")
    return StreamingResponse(
        stream_battle_events(
            session,
            get_verse_generator(),
            get_heat_evaluator(),
            get_security_responder(),
            get_moderator_intro(),
            get_judge_verdict(),
            synthesize_speech,
        ),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
    audio_dir = STATIC_DIR / "audio"
    if audio_dir.exists():
        app.mount("/assets/audio", StaticFiles(directory=audio_dir), name="assets_audio")


@app.get("/")
async def index() -> FileResponse:
    """Serve the Vanilla HTML/CSS/JS battle stage."""
    return FileResponse(STATIC_DIR / "index.html")

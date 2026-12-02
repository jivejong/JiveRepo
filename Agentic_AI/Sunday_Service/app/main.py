from collections.abc import Iterator
import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError

from app.models import PreacherMovementRecord, ServiceInput, SessionTelemetry

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

app = FastAPI(title="Sunday Service")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def format_sse(event: str, payload: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(payload)}\n\n"


def build_stub_events(service_input: ServiceInput) -> list[tuple[str, dict]]:
    movement = PreacherMovementRecord(
        movement=1,
        vocal_direction="Warm, steady opening cadence",
        spoken_text=(
            f"Church, today we turn our hearts to {service_input.subject}. "
            "Even when the valley feels long, faith keeps our feet moving forward. "
            "Hold steady, because grace meets you right where you stand."
        ),
        organ_cue="none",
        closing_mode="none",
    )
    return [
        (
            "service_started",
            {
                "subject": service_input.subject,
                "mock_tts": service_input.mock_tts,
                "heat_index": 5,
            },
        ),
        ("preacher_movement", movement.model_dump()),
        (
            "congregation_feedback",
            {
                "movement": 1,
                "implicit_cues": ["NODDING_SLOWLY"],
                "explicit_call": "Amen!",
                "callout_voice": "female",
                "heat_index": 5,
            },
        ),
        (
            "telemetry_update",
            SessionTelemetry(llm_tokens=0, tool_calls=0, tts_audio_tokens=0).model_dump(),
        ),
        ("service_ended", {"outcome": "completed", "stub": True}),
    ]


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/service/stream")
def stream_service(subject: str = "", mock_tts: bool = False) -> StreamingResponse:
    try:
        service_input = ServiceInput(subject=subject, mock_tts=mock_tts)
    except ValidationError as exc:
        message = exc.errors()[0]["msg"]
        raise HTTPException(
            status_code=422,
            detail=f"Invalid subject ({subject!r}): {message}",
        ) from exc

    events = build_stub_events(service_input)

    def event_stream() -> Iterator[str]:
        for event_name, payload in events:
            yield format_sse(event_name, payload)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )

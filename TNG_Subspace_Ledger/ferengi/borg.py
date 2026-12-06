"""Borg assimilation, the analytics dashboard and the console page, hosted beside the Ferengi routes."""

import asyncio
import time
import uuid
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import FileResponse, JSONResponse
from google.api_core.exceptions import GoogleAPIError
from google.auth.exceptions import GoogleAuthError
from pydantic import BaseModel

import borg_store
from models import Problem
from synthesis import elapsed_ms

CONSOLE_PAGE = Path(__file__).resolve().parent.parent / "console" / "index.html"

router = APIRouter()
# Concurrent runs would overwrite each other's staging batch.
assimilation_lock = asyncio.Lock()


class Watermark(BaseModel):
    faction: str
    last_extracted_at: datetime
    last_batch_id: str | None
    rows_assimilated: int
    updated_at: datetime


class Assimilation(BaseModel):
    batch_id: str
    rows_upserted: int
    rows_deleted: int
    watermarks: list[Watermark]
    duration_ms: float


async def call_warehouse(operation: Callable, *arguments):
    """Run a blocking BigQuery operation on a worker thread and report its failure as a problem."""
    try:
        return await asyncio.to_thread(operation, *arguments)
    except (GoogleAPIError, GoogleAuthError, OSError) as error:
        raise Problem(502, f"BigQuery request failed: {error}") from error


@router.get("/")
async def serve_console() -> FileResponse:
    return FileResponse(CONSOLE_PAGE, media_type="text/html")


@router.post("/borg/assimilate")
async def assimilate(request: Request) -> Assimilation:
    started_at = time.perf_counter()
    batch_id = str(uuid.uuid4())
    pool = request.app.state.pool
    async with assimilation_lock:
        async with pool.connection() as connection, connection.transaction():
            rows, extracted_at = await borg_store.extract_changes(connection)
        upserted, deleted = await call_warehouse(request.app.state.warehouse.synchronize, rows)
        # Reached only after BigQuery succeeded, so a failed batch is extracted again.
        async with pool.connection() as connection, connection.transaction():
            await borg_store.advance_watermarks(connection, extracted_at, batch_id, rows)
            watermarks = await borg_store.read_watermarks(connection)
    return Assimilation(
        batch_id=batch_id,
        rows_upserted=upserted,
        rows_deleted=deleted,
        watermarks=watermarks,
        duration_ms=elapsed_ms(started_at),
    )


@router.get("/borg/dashboard")
async def read_dashboard(request: Request) -> JSONResponse:
    results = await call_warehouse(request.app.state.warehouse.read_dashboard)
    async with request.app.state.pool.connection() as connection:
        rows = await borg_store.read_watermarks(connection)
    watermarks = [Watermark.model_validate(row).model_dump(mode="json") for row in rows]
    # Encoded by the json module, because Pydantic refuses attributes nested a few hundred deep.
    return JSONResponse({**results, "watermarks": watermarks})

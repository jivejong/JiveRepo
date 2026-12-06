"""Ferengi faction service: the reference implementation of the eight-route contract."""

import asyncio
import hashlib
import json
import os
import sys
import time
import uuid
from collections.abc import Awaitable, Callable
from contextlib import asynccontextmanager
from http import HTTPStatus
from typing import Annotated

import psycopg
import uvicorn
from fastapi import FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from google.auth.exceptions import GoogleAuthError
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

import borg
import store
from bigquery_store import Warehouse
from models import LogPatch, NewLog, Problem, SynthesizedEscalation, SynthesizedLog, VersionedRequest
from synthesis import (
    CREATE_PROMPT,
    CREATE_PROPERTIES,
    ESCALATION_PROPERTIES,
    MAX_OUTPUT_TOKENS,
    Synthesis,
    elapsed_ms,
    escalation_prompt,
    synthesize,
)

# Only containers set LISTEN_HOST; run on the host, the service stays on loopback.
HOST = os.environ.get("LISTEN_HOST") or "127.0.0.1"
PORT = 8081
RUNTIME = "python/fastapi"
HEALTH_TIMEOUT_SECONDS = 3
# A connect to a stopped Postgres container can hang instead of being refused, tying up the pool's workers.
CONNECT_TIMEOUT_SECONDS = 2
# Short, so the pool stops backing off and the next request connects as soon as Postgres is back.
RECONNECT_GIVE_UP_SECONDS = 1
LARGEST_SERIAL = 2**31 - 1
REQUIRED_VARIABLES = (
    "DATABASE_URL",
    "GEMINI_API_KEY",
    "GCP_PROJECT_ID",
    "GOOGLE_APPLICATION_CREDENTIALS",
    "BQ_DATASET_SILVER",
    "BQ_DATASET_GOLD",
)

missing_variables = [name for name in REQUIRED_VARIABLES if not os.environ.get(name)]
if missing_variables:
    sys.exit(f"environment variables not set: {', '.join(missing_variables)}")


async def check_or_drain(connection: psycopg.AsyncConnection) -> None:
    try:
        await AsyncConnectionPool.check_connection(connection)
    except psycopg.OperationalError:
        # A restart kills every pooled connection; replacing them all now spares a growing delay for each.
        await pool.drain()
        raise


pool = AsyncConnectionPool(
    os.environ["DATABASE_URL"],
    min_size=5,
    max_size=10,
    kwargs={"row_factory": dict_row, "connect_timeout": CONNECT_TIMEOUT_SECONDS},
    check=check_or_drain,
    reconnect_timeout=RECONNECT_GIVE_UP_SECONDS,
    open=False,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    await pool.open()
    try:
        yield
    finally:
        await pool.close()


app = FastAPI(lifespan=lifespan)
app.state.pool = pool
try:
    app.state.warehouse = Warehouse(
        os.environ["GCP_PROJECT_ID"], os.environ["BQ_DATASET_SILVER"], os.environ["BQ_DATASET_GOLD"]
    )
except (GoogleAuthError, OSError) as error:
    sys.exit(f"GOOGLE_APPLICATION_CREDENTIALS: {error}")
app.include_router(borg.router)


@app.middleware("http")
async def attach_trace_id(request: Request, call_next):
    request.state.trace_id = request.headers.get("X-Trace-Id") or str(uuid.uuid4())
    response = await call_next(request)
    response.headers["X-Trace-Id"] = request.state.trace_id
    return response


app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"], expose_headers=["X-Trace-Id"]
)


def problem_response(request: Request, status: int, detail: str) -> JSONResponse:
    problem = {
        "type": "about:blank",
        "title": HTTPStatus(status).phrase,
        "status": status,
        "detail": detail,
        "trace_id": request.state.trace_id,
    }
    return JSONResponse(problem, status, media_type="application/problem+json")


@app.exception_handler(Problem)
async def report_problem(request: Request, problem: Problem) -> JSONResponse:
    return problem_response(request, problem.status, problem.detail)


@app.exception_handler(RequestValidationError)
async def report_invalid_request(request: Request, error: RequestValidationError) -> JSONResponse:
    detail = "; ".join(f"{'.'.join(map(str, item['loc']))}: {item['msg']}" for item in error.errors())
    return problem_response(request, 422, detail)


def parse_log_id(raw_id: str) -> int:
    if not raw_id.isdecimal() or int(raw_id) > LARGEST_SERIAL:
        raise Problem(404, f"Ferengi log {raw_id!r} does not exist")
    return int(raw_id)


async def hash_request(request: Request) -> str:
    body = await request.body()
    try:
        canonical_body = json.dumps(json.loads(body), sort_keys=True, separators=(",", ":")) if body else ""
    except ValueError as error:
        raise Problem(422, f"request body is not valid JSON: {error}") from error
    canonical_request = f"{request.method}|{request.url.path}|{request.url.query}|{canonical_body}"
    return hashlib.sha256(canonical_request.encode()).hexdigest()


async def find_replay(connection: psycopg.AsyncConnection, request: Request) -> JSONResponse | None:
    key = request.headers.get("Idempotency-Key")
    if not key:
        return None
    saved = await store.find_saved_outcome(connection, key)
    if saved is None:
        return None
    if saved["request_hash"] != await hash_request(request):
        raise Problem(422, f"Idempotency-Key {key!r} was already used for a different request")
    return JSONResponse(saved["response_body"], saved["status_code"])


async def commit_once(
    request: Request, status_code: int, mutate: Callable[[psycopg.AsyncConnection], Awaitable[dict]]
) -> JSONResponse:
    """Run one mutation and its idempotency record in a single transaction."""
    key = request.headers.get("Idempotency-Key")
    async with pool.connection() as connection, connection.transaction():
        if key:
            await store.lock_idempotency_key(connection, key)
        replay = await find_replay(connection, request)
        if replay is not None:
            return replay
        body = await mutate(connection)
        if key:
            await store.save_outcome(connection, key, await hash_request(request), status_code, body)
    return JSONResponse(body, status_code)


def execution_trace(
    trace_id: str,
    status: str,
    record: dict,
    synthesis: Synthesis,
    started_at: float,
    persisting_since: float,
    query_plan: list | None,
) -> dict:
    persistence = {"node": "3_DB_TRANSACTION", "duration_ms": elapsed_ms(persisting_since)}
    if query_plan is not None:
        persistence["query_plan"] = query_plan
    return {
        "trace_id": trace_id,
        "faction": store.FACTION,
        "runtime": RUNTIME,
        "total_duration_ms": elapsed_ms(started_at),
        "outcome": {"status": status, "record_id": str(record["id"]), "version": record["version"], "record": record},
        "plan_nodes": [
            {
                "node": "1_LLM_SYNTHESIS",
                "duration_ms": synthesis.call_ms,
                "prompt_tokens": synthesis.usage.promptTokenCount,
                "completion_tokens": synthesis.usage.candidatesTokenCount,
                "max_output_tokens": MAX_OUTPUT_TOKENS,
            },
            {"node": "2_TYPE_BOUNDARY", "duration_ms": synthesis.validation_ms},
            persistence,
            # Assimilation is operator-triggered, so queuing does no work here.
            {"node": "4_BORG_ASSIMILATION", "duration_ms": 0.0, "status": "QUEUED_FOR_MANUAL_BATCH"},
        ],
    }


@app.get("/health")
async def check_health() -> dict:
    try:
        # Discards connections a database restart left dead, so they are not mistaken for an outage.
        await pool.check()
        async with pool.connection(timeout=HEALTH_TIMEOUT_SECONDS) as connection:
            await connection.execute("SELECT 1")
    except psycopg.OperationalError as error:
        raise Problem(503, "operational data store is unreachable") from error
    return {"status": "healthy"}


@app.get("/logs")
async def list_logs() -> list[dict]:
    async with pool.connection() as connection:
        return await store.fetch_logs(connection)


@app.get("/logs/{raw_id}")
async def read_log(raw_id: str) -> dict:
    log_id = parse_log_id(raw_id)
    async with pool.connection() as connection:
        return await store.fetch_log(connection, log_id)


@app.post("/logs")
async def create_log(new_log: NewLog, request: Request) -> JSONResponse:
    async def mutate(connection):
        return await store.create_log(connection, new_log, request.state.trace_id)

    return await commit_once(request, 201, mutate)


@app.patch("/logs/{raw_id}")
async def update_log(raw_id: str, patch: LogPatch, request: Request) -> JSONResponse:
    log_id = parse_log_id(raw_id)

    async def mutate(connection):
        return await store.change_log(connection, log_id, patch.version, patch, "PATCH", request.state.trace_id)

    return await commit_once(request, 200, mutate)


@app.delete("/logs/{raw_id}")
async def delete_log(raw_id: str, version: Annotated[int, Query(ge=1)], request: Request) -> JSONResponse:
    log_id = parse_log_id(raw_id)

    async def mutate(connection):
        record = await store.delete_log(connection, log_id, version, request.state.trace_id)
        return {
            "status": "DELETED",
            "record_id": str(record["id"]),
            "version": record["version"],
            "trace_id": request.state.trace_id,
        }

    return await commit_once(request, 200, mutate)


@app.post("/simulate/create")
async def simulate_create(request: Request, explain: bool = False) -> JSONResponse:
    started_at = time.perf_counter()
    async with pool.connection() as connection:
        replay = await find_replay(connection, request)
    if replay is not None:
        return replay
    synthesis = await synthesize(CREATE_PROMPT, CREATE_PROPERTIES, SynthesizedLog)

    async def mutate(connection):
        persisting_since = time.perf_counter()
        query_plan = await store.explain(connection, store.insert_statement(synthesis.log)) if explain else None
        record = await store.create_log(connection, synthesis.log, request.state.trace_id)
        return execution_trace(
            request.state.trace_id, "CREATED", record, synthesis, started_at, persisting_since, query_plan
        )

    return await commit_once(request, 201, mutate)


@app.post("/simulate/escalate/{raw_id}")
async def simulate_escalation(
    raw_id: str, expected: VersionedRequest, request: Request, explain: bool = False
) -> JSONResponse:
    started_at = time.perf_counter()
    log_id = parse_log_id(raw_id)
    async with pool.connection() as connection:
        replay = await find_replay(connection, request)
        if replay is not None:
            return replay
        # Checked before synthesis so a doomed request spends no tokens.
        current = await store.fetch_log(connection, log_id)
    if current["version"] != expected.version:
        raise store.stale_version(current, expected.version)
    synthesis = await synthesize(escalation_prompt(current), ESCALATION_PROPERTIES, SynthesizedEscalation)

    async def mutate(connection):
        persisting_since = time.perf_counter()
        query_plan = None
        if explain:
            statement = store.update_statement(log_id, expected.version, synthesis.log)
            query_plan = await store.explain(connection, statement)
        record = await store.change_log(
            connection, log_id, expected.version, synthesis.log, "ESCALATE", request.state.trace_id
        )
        return execution_trace(
            request.state.trace_id, "ESCALATED", record, synthesis, started_at, persisting_since, query_plan
        )

    return await commit_once(request, 200, mutate)


if __name__ == "__main__":
    server = uvicorn.Server(uvicorn.Config(app, host=HOST, port=PORT))
    # psycopg's async mode cannot run on the Proactor loop that Windows uses by default.
    asyncio.run(server.serve(), loop_factory=asyncio.SelectorEventLoop)

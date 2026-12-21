"""Offline verification suite for the Quadrant Subspace Ledger MCP sidecar.

All HTTP traffic is intercepted with httpx.MockTransport (no live Postgres,
Gemini, or BigQuery calls).
"""

from __future__ import annotations

import asyncio
import json
import uuid
from collections.abc import Callable
from typing import Any

import httpx
import pytest

from mcp_sidecar.client import LedgerClient
from mcp_sidecar.config import DEFAULT_FACTION_URLS, FACTIONS, LedgerConfig
from mcp_sidecar.server import create_server


def _run(coro: Any) -> Any:
    return asyncio.run(coro)


def _problem_response(
    status: int,
    title: str,
    detail: str,
    trace_id: str,
    problem_type: str = "about:blank",
) -> httpx.Response:
    return httpx.Response(
        status_code=status,
        headers={
            "Content-Type": "application/problem+json",
            "X-Trace-Id": trace_id,
        },
        json={
            "type": problem_type,
            "title": title,
            "status": status,
            "detail": detail,
            "trace_id": trace_id,
        },
    )


def _make_server(
    handler: Callable[[httpx.Request], httpx.Response],
    config: LedgerConfig | None = None,
) -> tuple[Any, LedgerClient]:
    cfg = config or LedgerConfig.from_env({})
    client = LedgerClient(cfg, transport=httpx.MockTransport(handler))
    server = create_server(config=cfg, client=client)
    return server, client


def _parse_tool_result(result: Any) -> tuple[bool, dict[str, Any]]:
    payload = json.loads(result.content[0].text)
    assert result.structured_content == payload
    return bool(result.is_error), payload


# --- 1. Config parsing ---


def test_config_defaults_and_overrides() -> None:
    default_cfg = LedgerConfig.from_env({})
    assert default_cfg.faction_base_urls == DEFAULT_FACTION_URLS
    assert default_cfg.borg_base_url == "http://127.0.0.1:8081"
    assert default_cfg.transport == "stdio"
    assert default_cfg.host == "127.0.0.1"
    assert default_cfg.port == 8090

    json_cfg = LedgerConfig.from_env(
        {
            "FACTION_BASE_URLS": json.dumps(
                {"Ferengi": "http://ferengi:8081/", "vulcan": "http://vulcan:8086"}
            ),
            "MCP_TRANSPORT": "streamable-http",
            "MCP_PORT": "9000",
        }
    )
    assert json_cfg.faction_base_urls["ferengi"] == "http://ferengi:8081"
    assert json_cfg.faction_base_urls["vulcan"] == "http://vulcan:8086"
    assert json_cfg.borg_base_url == "http://ferengi:8081"
    assert json_cfg.transport == "streamable-http"
    assert json_cfg.port == 9000

    csv_cfg = LedgerConfig.from_env(
        {
            "FACTION_BASE_URLS": "klingon=http://10.0.0.4:8084/, romulan=http://10.0.0.5:8085",
            "BORG_BASE_URL": "http://127.0.0.1:18081/",
        }
    )
    assert csv_cfg.faction_base_urls["klingon"] == "http://10.0.0.4:8084"
    assert csv_cfg.faction_base_urls["romulan"] == "http://10.0.0.5:8085"
    assert csv_cfg.borg_base_url == "http://127.0.0.1:18081"


def test_config_rejects_invalid_values() -> None:
    with pytest.raises(ValueError, match="Unknown faction"):
        LedgerConfig.from_env({"FACTION_BASE_URLS": '{"bajoran":"http://127.0.0.1:9001"}'})
    with pytest.raises(ValueError, match="http://"):
        LedgerConfig.from_env({"FACTION_BASE_URLS": "ferengi=ftp://127.0.0.1:8081"})
    with pytest.raises(ValueError, match="MCP_TRANSPORT"):
        LedgerConfig.from_env({"MCP_TRANSPORT": "grpc"})


# --- 2. Read tools across all six factions + trace propagation ---


def test_read_tools_route_all_factions_and_echo_trace_id() -> None:
    seen: list[tuple[str, str, str | None]] = []
    sample_ids = {
        "ferengi": "42",
        "federation": "550e8400-e29b-41d4-a716-446655440000",
        "cardassian": "9001",
        "klingon": "KLG-550e8400-e29b-41d4-a716-446655440001",
        "romulan": "550e8400-e29b-41d4-a716-446655440002",
        "vulcan": "550e8400-e29b-41d4-a716-446655440003",
    }

    def handler(request: httpx.Request) -> httpx.Response:
        trace_id = request.headers.get("X-Trace-Id")
        seen.append((request.method, str(request.url), trace_id))
        if request.url.path == "/logs":
            return httpx.Response(200, headers={"X-Trace-Id": trace_id or ""}, json=[])
        if request.url.path.startswith("/logs/"):
            return httpx.Response(
                200,
                headers={"X-Trace-Id": trace_id or ""},
                json={"id": request.url.path.split("/")[-1], "version": 1},
            )
        if request.url.path == "/borg/dashboard":
            return httpx.Response(
                200,
                headers={"X-Trace-Id": trace_id or ""},
                json={
                    "unified_logs": [],
                    "counts_by_faction_severity": [],
                    "assimilation_overview": [],
                    "watermarks": [],
                },
            )
        raise AssertionError(f"Unexpected request: {request.method} {request.url}")

    server, client = _make_server(handler)

    async def exercise() -> None:
        async with client:
            for faction in FACTIONS:
                tid = f"trace-{faction}-list"
                res = await server.call_tool(
                    "list_logs", {"faction": faction, "trace_id": tid}
                )
                is_err, data = _parse_tool_result(res)
                assert not is_err
                assert data["trace_id"] == tid
                assert data["faction"] == faction
                assert data["status_code"] == 200

                gid = f"trace-{faction}-get"
                res_get = await server.call_tool(
                    "get_log",
                    {"faction": faction, "id": sample_ids[faction], "trace_id": gid},
                )
                is_err, data_get = _parse_tool_result(res_get)
                assert not is_err
                assert data_get["trace_id"] == gid
                assert data_get["log"]["id"] == sample_ids[faction]

            res_dash = await server.call_tool(
                "get_borg_dashboard", {"trace_id": "trace-borg-dash"}
            )
            is_err, data_dash = _parse_tool_result(res_dash)
            assert not is_err
            assert data_dash["trace_id"] == "trace-borg-dash"
            assert "watermarks" in data_dash["dashboard"]

    _run(exercise())
    assert ("GET", "http://127.0.0.1:8084/logs/KLG-550e8400-e29b-41d4-a716-446655440001", "trace-klingon-get") in seen
    assert ("GET", "http://127.0.0.1:8081/borg/dashboard", "trace-borg-dash") in seen


def test_invalid_faction_rejected_without_http() -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(200, json=[])

    server, client = _make_server(handler)

    async def exercise() -> None:
        async with client:
            res = await server.call_tool("list_logs", {"faction": "bajoran"})
            is_err, data = _parse_tool_result(res)
            assert is_err
            assert data["error_category"] == "INVALID_FACTION"
            assert data["status"] == 422

    _run(exercise())
    assert calls == 0


# --- 3. Write tools, version validation, and Idempotency-Key reuse on retry ---


def test_write_tools_reuse_stable_idempotency_key_on_transient_retry() -> None:
    attempts: list[tuple[str, str, str | None, str | None, bytes]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        attempts.append(
            (
                request.method,
                str(request.url),
                request.headers.get("Idempotency-Key"),
                request.headers.get("X-Trace-Id"),
                request.content,
            )
        )
        # Drop the very first POST attempt to verify stable key reuse on retry.
        if request.method == "POST" and len(attempts) == 1:
            raise httpx.ConnectError("simulated transient drop", request=request)
        if request.method == "POST":
            return httpx.Response(
                201,
                headers={"X-Trace-Id": request.headers.get("X-Trace-Id", "")},
                json={"id": 7, "version": 1},
            )
        if request.method == "PATCH":
            return httpx.Response(
                200,
                headers={"X-Trace-Id": request.headers.get("X-Trace-Id", "")},
                json={"id": 7, "version": 2},
            )
        if request.method == "DELETE":
            return httpx.Response(
                200,
                headers={"X-Trace-Id": request.headers.get("X-Trace-Id", "")},
                json={"status": "DELETED", "record_id": "7", "version": 2},
            )
        raise AssertionError(f"Unexpected: {request.method} {request.url}")

    server, client = _make_server(handler)

    async def exercise() -> None:
        async with client:
            # Auto-generated Idempotency-Key reused across retry
            res_create = await server.call_tool(
                "create_log",
                {
                    "faction": "ferengi",
                    "payload": {
                        "sector": "Ferenginar",
                        "latinum_net": "100.00",
                        "contract_state": "NEGOTIATING",
                        "summary": "Bid",
                    },
                    "trace_id": "tr-create",
                },
            )
            is_err, created = _parse_tool_result(res_create)
            assert not is_err
            assert created["status_code"] == 201
            auto_key = created["idempotency_key"]
            uuid.UUID(auto_key)  # valid UUIDv4 generated
            assert len(attempts) == 2
            assert attempts[0][2] == auto_key
            assert attempts[1][2] == auto_key
            assert attempts[0][3] == "tr-create"
            assert attempts[1][3] == "tr-create"

            # Caller-supplied key + version merged into PATCH body
            res_update = await server.call_tool(
                "update_log",
                {
                    "faction": "ferengi",
                    "id": "7",
                    "version": 1,
                    "patch": {"contract_state": "EXECUTED"},
                    "idempotency_key": "explicit-patch-key",
                    "trace_id": "tr-patch",
                },
            )
            is_err, updated = _parse_tool_result(res_update)
            assert not is_err
            assert updated["idempotency_key"] == "explicit-patch-key"
            assert json.loads(attempts[2][4]) == {
                "contract_state": "EXECUTED",
                "version": 1,
            }

            # DELETE passes ?version=2 and explicit key
            res_del = await server.call_tool(
                "delete_log",
                {
                    "faction": "ferengi",
                    "id": "7",
                    "version": 2,
                    "idempotency_key": "explicit-del-key",
                    "trace_id": "tr-del",
                },
            )
            is_err, deleted = _parse_tool_result(res_del)
            assert not is_err
            assert deleted["idempotency_key"] == "explicit-del-key"
            assert attempts[3][1] == "http://127.0.0.1:8081/logs/7?version=2"

    _run(exercise())


def test_write_local_validation_prevents_http() -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(200, json={})

    server, client = _make_server(handler)

    async def exercise() -> None:
        async with client:
            for bad_args in (
                {"faction": "ferengi", "id": "1", "version": 0, "patch": {"summary": "x"}},
                {"faction": "ferengi", "id": "1", "version": 1, "patch": {}},
                {
                    "faction": "ferengi",
                    "id": "1",
                    "version": 1,
                    "patch": {"version": 2, "summary": "x"},
                },
            ):
                res = await server.call_tool("update_log", bad_args)
                is_err, data = _parse_tool_result(res)
                assert is_err
                assert data["status"] == 422

            res_del = await server.call_tool(
                "delete_log", {"faction": "ferengi", "id": "1", "version": -1}
            )
            is_err, data = _parse_tool_result(res_del)
            assert is_err
            assert data["status"] == 422

    _run(exercise())
    assert calls == 0


# --- 4. Opt-in synthesis tools (explain flag & no auto-retry on 502/503) ---


def test_synthesis_tools_explain_and_no_retry_on_upstream_error() -> None:
    seen: list[tuple[str, str, bytes]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.method, str(request.url), request.content))
        if request.url.path == "/simulate/create":
            return httpx.Response(
                201,
                headers={"X-Trace-Id": request.headers.get("X-Trace-Id", "")},
                json={"trace_id": request.headers.get("X-Trace-Id"), "plan_nodes": []},
            )
        if request.url.path == "/simulate/escalate/99":
            return _problem_response(
                502,
                "Bad Gateway",
                "Gemini output truncated at MAX_TOKENS",
                request.headers.get("X-Trace-Id", ""),
            )
        raise AssertionError(f"Unexpected: {request.method} {request.url}")

    server, client = _make_server(handler)

    async def exercise() -> None:
        async with client:
            res_plain = await server.call_tool(
                "simulate_create_log", {"faction": "vulcan", "trace_id": "tr-sim-1"}
            )
            is_err, _ = _parse_tool_result(res_plain)
            assert not is_err

            res_explain = await server.call_tool(
                "simulate_create_log",
                {"faction": "vulcan", "explain": True, "trace_id": "tr-sim-2"},
            )
            is_err, _ = _parse_tool_result(res_explain)
            assert not is_err

            # 502 from /simulate/escalate must NOT be retried (would spend extra tokens).
            res_esc = await server.call_tool(
                "simulate_escalate_log",
                {
                    "faction": "cardassian",
                    "id": "99",
                    "version": 1,
                    "explain": True,
                    "trace_id": "tr-esc-502",
                },
            )
            is_err, err_data = _parse_tool_result(res_esc)
            assert is_err
            assert err_data["error_category"] == "UPSTREAM_FAILURE"
            assert err_data["status"] == 502
            assert err_data["trace_id"] == "tr-esc-502"
            assert "MAX_TOKENS" in err_data["detail"]

    _run(exercise())
    assert seen[0][1] == "http://127.0.0.1:8086/simulate/create"
    assert seen[1][1] == "http://127.0.0.1:8086/simulate/create?explain=true"
    assert seen[2][1] == "http://127.0.0.1:8083/simulate/escalate/99?explain=true"
    assert json.loads(seen[2][2]) == {"version": 1}
    assert len(seen) == 3  # no retry on 502


# --- 5. Gated assimilate_borg ---


def test_assimilate_borg_requires_confirm_true() -> None:
    calls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(f"{request.method} {request.url}")
        return httpx.Response(
            200,
            headers={"X-Trace-Id": request.headers.get("X-Trace-Id", "")},
            json={
                "batch_id": "batch-1",
                "rows_upserted": 3,
                "rows_deleted": 1,
                "watermarks": [],
                "duration_ms": 12.5,
            },
        )

    server, client = _make_server(handler)

    async def exercise() -> None:
        async with client:
            for args in ({}, {"confirm": False}):
                res = await server.call_tool("assimilate_borg", args)
                is_err, err = _parse_tool_result(res)
                assert is_err
                assert err["error_category"] == "CONFIRMATION_REQUIRED"
                assert "SHARE locks" in err["detail"]
            assert calls == []

            res_ok = await server.call_tool(
                "assimilate_borg", {"confirm": True, "trace_id": "tr-borg"}
            )
            is_err, data = _parse_tool_result(res_ok)
            assert not is_err
            assert data["trace_id"] == "tr-borg"
            assert data["assimilation"]["batch_id"] == "batch-1"
            assert calls == ["POST http://127.0.0.1:8081/borg/assimilate"]

    _run(exercise())


# --- 6. RFC 9457 Problem Details error mapping ---


@pytest.mark.parametrize(
    ("status", "title", "detail", "expected_category"),
    [
        (404, "Not Found", "Ferengi log '999' does not exist", "NOT_FOUND"),
        (409, "Conflict", "stale version 1 (current is 2)", "VERSION_CONFLICT"),
        (
            422,
            "Unprocessable Entity",
            "Idempotency-Key 'k' was already used for a different request",
            "VALIDATION_OR_IDEMPOTENCY_ERROR",
        ),
        (502, "Bad Gateway", "Malformed synthesis payload", "UPSTREAM_FAILURE"),
        (503, "Service Unavailable", "operational data store is unreachable", "UPSTREAM_FAILURE"),
    ],
)
def test_rfc9457_problem_details_preserved(
    status: int, title: str, detail: str, expected_category: str
) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return _problem_response(status, title, detail, "upstream-trace-id")

    server, client = _make_server(handler)

    async def exercise() -> None:
        async with client:
            res = await server.call_tool(
                "get_log",
                {"faction": "ferengi", "id": "999", "trace_id": "caller-trace-id"},
            )
            is_err, payload = _parse_tool_result(res)
            assert is_err
            assert payload["error_category"] == expected_category
            assert payload["status"] == status
            assert payload["type"] == "about:blank"
            assert payload["title"] == title
            assert payload["detail"] == detail
            assert payload["trace_id"] == "upstream-trace-id"
            assert payload["faction"] == "ferengi"

    _run(exercise())


def test_transport_timeout_maps_to_transport_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out waiting for upstream", request=request)

    server, client = _make_server(handler)

    async def exercise() -> None:
        async with client:
            res = await server.call_tool(
                "list_logs", {"faction": "romulan", "trace_id": "tr-timeout"}
            )
            is_err, payload = _parse_tool_result(res)
            assert is_err
            assert payload["error_category"] == "TRANSPORT_ERROR"
            assert payload["status"] == 503
            assert payload["trace_id"] == "tr-timeout"

    _run(exercise())


# --- 7. MCP Resources ---


def test_mcp_resources_spec_and_live_dashboard() -> None:
    dashboard_body = {
        "unified_logs": [{"source_faction": "FERENGI", "source_id": "1"}],
        "counts_by_faction_severity": [{"source_faction": "FERENGI", "canonical_severity": "MEDIUM", "count": 1}],
        "assimilation_overview": [{"total_rows": 1}],
        "watermarks": [{"faction": "FERENGI", "rows_assimilated": 1}],
    }

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/borg/dashboard"
        return httpx.Response(200, headers={"X-Trace-Id": "tr-res"}, json=dashboard_body)

    server, client = _make_server(handler)

    async def exercise() -> None:
        async with client:
            spec_items = list(await server.read_resource("ledger://spec/summary"))
            assert len(spec_items) == 1
            spec_text = spec_items[0].content
            for dc in ("DC-01", "DC-02", "DC-03", "DC-04", "DC-05", "DC-06"):
                assert dc in spec_text
            for faction in FACTIONS:
                assert faction in spec_text

            dash_items = list(await server.read_resource("ledger://borg/dashboard"))
            assert len(dash_items) == 1
            dash_payload = json.loads(dash_items[0].content)
            assert dash_payload["dashboard"] == dashboard_body
            assert dash_payload["trace_id"] == "tr-res"

    _run(exercise())


# --- 8. Tool registry & annotations metadata ---


def test_tool_registry_and_annotations() -> None:
    server, client = _make_server(lambda req: httpx.Response(200, json={}))

    async def exercise() -> None:
        async with client:
            tools = {t.name: t for t in await server.list_tools()}
            expected = {
                "list_logs",
                "get_log",
                "get_borg_dashboard",
                "create_log",
                "update_log",
                "delete_log",
                "simulate_create_log",
                "simulate_escalate_log",
                "assimilate_borg",
            }
            assert set(tools.keys()) == expected
            assert tools["list_logs"].annotations.read_only_hint is True
            assert tools["delete_log"].annotations.destructive_hint is True
            assert tools["assimilate_borg"].annotations.destructive_hint is True
            assert "SHARE locks" in (tools["assimilate_borg"].description or "")
            assert "confirm=true" in (tools["assimilate_borg"].description or "")
            assert "METERED GEMINI" in (tools["simulate_create_log"].description or "")
            assert "METERED GEMINI" in (tools["simulate_escalate_log"].description or "")

    _run(exercise())

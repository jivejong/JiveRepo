"""MCP server entrypoint for the Quadrant Subspace Ledger sidecar.

Uses the official ``mcp`` Python SDK (v2 ``MCPServer``) over ``stdio`` (default)
or loopback-only ``streamable-http``.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

# Allow running both `python -m mcp_sidecar.server` and `python mcp_sidecar/server.py`.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import mcp.types as mt
from mcp.server.mcpserver import MCPServer
from mcp.server.transport_security import TransportSecuritySettings

from mcp_sidecar.client import LedgerClient, LedgerProblemError
from mcp_sidecar.config import LedgerConfig
from mcp_sidecar.spec_summary import build_spec_summary


def _ok_result(payload: dict[str, Any]) -> mt.CallToolResult:
    return mt.CallToolResult(
        content=[mt.TextContent(type="text", text=json.dumps(payload, indent=2))],
        structured_content=payload,
        is_error=False,
    )


def _error_result(error: LedgerProblemError) -> mt.CallToolResult:
    payload = error.to_dict()
    return mt.CallToolResult(
        content=[mt.TextContent(type="text", text=json.dumps(payload, indent=2))],
        structured_content=payload,
        is_error=True,
    )


def _build_transport_security(config: LedgerConfig) -> TransportSecuritySettings:
    allowed_hosts = [
        f"127.0.0.1:{config.port}",
        f"localhost:{config.port}",
        "127.0.0.1",
        "localhost",
    ]
    allowed_origins = [
        f"http://127.0.0.1:{config.port}",
        f"http://localhost:{config.port}",
    ]
    if config.host not in ("0.0.0.0", "127.0.0.1", "localhost"):
        allowed_hosts.append(f"{config.host}:{config.port}")
        allowed_hosts.append(config.host)
        allowed_origins.append(f"http://{config.host}:{config.port}")
    return TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=allowed_hosts,
        allowed_origins=allowed_origins,
    )


def create_server(
    config: LedgerConfig | None = None,
    client: LedgerClient | None = None,
) -> MCPServer:
    """Create and configure the Quadrant Subspace Ledger MCPServer instance."""
    cfg = config or LedgerConfig.from_env()
    ledger = client or LedgerClient(cfg)

    server = MCPServer(
        name="quadrant-subspace-ledger",
        title="Quadrant Subspace Ledger MCP Sidecar",
        description=(
            "Thin MCP sidecar exposing the six polyglot faction services "
            "(ferengi, federation, cardassian, klingon, romulan, vulcan) and "
            "Borg assimilation/dashboard routes over HTTP."
        ),
        instructions=(
            "No authentication is configured (Tier T1 loopback-only policy). "
            "CRUD updates and deletes require the current integer version. "
            "simulate_create_log and simulate_escalate_log trigger metered "
            "Gemini 3.1 Flash-Lite calls (maxOutputTokens: 512). "
            "assimilate_borg takes SHARE locks across all six faction tables "
            "and bronze.audit_events and advances BigQuery watermarks; it "
            "refuses unless confirm=true."
        ),
    )

    # --- Read tools ---

    @server.tool(
        annotations=mt.ToolAnnotations(
            title="List Faction Logs",
            read_only_hint=True,
            destructive_hint=False,
            idempotent_hint=True,
        )
    )
    async def list_logs(faction: str, trace_id: str | None = None) -> mt.CallToolResult:
        """List all logs (unpaged, ordered by id) for a faction via GET /logs.

        Valid factions: ferengi, federation, cardassian, klingon, romulan, vulcan.
        Optional trace_id is forwarded as X-Trace-Id and echoed in the result.
        """
        try:
            return _ok_result(await ledger.list_logs(faction, trace_id=trace_id))
        except LedgerProblemError as exc:
            return _error_result(exc)

    @server.tool(
        annotations=mt.ToolAnnotations(
            title="Get Faction Log",
            read_only_hint=True,
            destructive_hint=False,
            idempotent_hint=True,
        )
    )
    async def get_log(
        faction: str, id: str, trace_id: str | None = None
    ) -> mt.CallToolResult:
        """Fetch a single faction log by identifier via GET /logs/{id}.

        Supports SERIAL (ferengi), BIGINT (cardassian), UUID (federation,
        romulan, vulcan), and TEXT KLG-{uuid} (klingon) IDs.
        Returns structured 404 Problem Details if absent.
        """
        try:
            return _ok_result(await ledger.get_log(faction, id, trace_id=trace_id))
        except LedgerProblemError as exc:
            return _error_result(exc)

    @server.tool(
        annotations=mt.ToolAnnotations(
            title="Get Borg Dashboard",
            read_only_hint=True,
            destructive_hint=False,
            idempotent_hint=True,
        )
    )
    async def get_borg_dashboard(trace_id: str | None = None) -> mt.CallToolResult:
        """Fetch unified logs, Gold view summaries, and live watermarks via GET /borg/dashboard."""
        try:
            return _ok_result(await ledger.get_borg_dashboard(trace_id=trace_id))
        except LedgerProblemError as exc:
            return _error_result(exc)

    # --- Write tools (CRUD with Idempotency-Key forwarding and transport retry) ---

    @server.tool(
        annotations=mt.ToolAnnotations(
            title="Create Faction Log",
            read_only_hint=False,
            destructive_hint=False,
            idempotent_hint=True,
        )
    )
    async def create_log(
        faction: str,
        payload: dict[str, Any],
        idempotency_key: str | None = None,
        trace_id: str | None = None,
    ) -> mt.CallToolResult:
        """Create a faction log at version 1 via POST /logs.

        Forwards a stable Idempotency-Key (generated if omitted) and reuses it
        across retries on transient transport drops. Required fields by faction (DC-01):
        - ferengi: sector, latinum_net, contract_state, summary (optional cargo_manifest)
        - federation: sector, directive_code, alert_condition, logged_at (optional hail_payload)
        - cardassian: sector, clearance_level (1-10), operative_badge, audit_hash (64 hex), interrogation_notes
        - klingon: sector, threat_rating (1-10), house_name, honor_status, battle_epoch (optional id: KLG-{uuid})
        - romulan: sector, cloak_state, subspace_drift (optional telemetry)
        - vulcan: sector, logic_state, sensor_variance, observation_notes, observed_at
        """
        try:
            return _ok_result(
                await ledger.create_log(
                    faction,
                    payload,
                    idempotency_key=idempotency_key,
                    trace_id=trace_id,
                )
            )
        except LedgerProblemError as exc:
            return _error_result(exc)

    @server.tool(
        annotations=mt.ToolAnnotations(
            title="Update Faction Log",
            read_only_hint=False,
            destructive_hint=False,
            idempotent_hint=True,
        )
    )
    async def update_log(
        faction: str,
        id: str,
        version: int,
        patch: dict[str, Any],
        idempotency_key: str | None = None,
        trace_id: str | None = None,
    ) -> mt.CallToolResult:
        """Optimistically update a faction log via PATCH /logs/{id}.

        Requires the current integer version (>= 1) and at least one non-null
        mutable field in patch. Returns 409 VERSION_CONFLICT if version is stale
        and 422 on validation or idempotency mismatch. Reuses a stable
        Idempotency-Key on transient transport retries.
        """
        try:
            return _ok_result(
                await ledger.update_log(
                    faction,
                    id,
                    version,
                    patch,
                    idempotency_key=idempotency_key,
                    trace_id=trace_id,
                )
            )
        except LedgerProblemError as exc:
            return _error_result(exc)

    @server.tool(
        annotations=mt.ToolAnnotations(
            title="Delete Faction Log",
            read_only_hint=False,
            destructive_hint=True,
            idempotent_hint=True,
        )
    )
    async def delete_log(
        faction: str,
        id: str,
        version: int,
        idempotency_key: str | None = None,
        trace_id: str | None = None,
    ) -> mt.CallToolResult:
        """Hard-delete a faction log via DELETE /logs/{id}?version={version}.

        Requires the current integer version (>= 1). Writes an atomic DELETE
        audit event used as a tombstone on the next Borg assimilation.
        Returns 409 VERSION_CONFLICT if stale, 404 NOT_FOUND if absent.
        """
        try:
            return _ok_result(
                await ledger.delete_log(
                    faction,
                    id,
                    version,
                    idempotency_key=idempotency_key,
                    trace_id=trace_id,
                )
            )
        except LedgerProblemError as exc:
            return _error_result(exc)

    # --- Opt-in synthesis tools (metered Gemini 3.1 Flash-Lite calls) ---

    @server.tool(
        annotations=mt.ToolAnnotations(
            title="Simulate Create Log (Metered Gemini)",
            read_only_hint=False,
            destructive_hint=False,
            open_world_hint=True,
        )
    )
    async def simulate_create_log(
        faction: str,
        explain: bool = False,
        idempotency_key: str | None = None,
        trace_id: str | None = None,
    ) -> mt.CallToolResult:
        """[METERED GEMINI 3.1 FLASH-LITE CALL] Synthesize and create a log via POST /simulate/create.

        Opt-in only: invokes Gemini 3.1 Flash-Lite (maxOutputTokens: 512) inside
        the target faction service and returns a four-stage DC-05 execution trace
        with token usage. Set explain=true to attach non-mutating EXPLAIN (FORMAT JSON)
        planner metrics to 3_DB_TRANSACTION.query_plan. Not auto-retried on 502/503.
        """
        try:
            return _ok_result(
                await ledger.simulate_create_log(
                    faction,
                    explain=explain,
                    idempotency_key=idempotency_key,
                    trace_id=trace_id,
                )
            )
        except LedgerProblemError as exc:
            return _error_result(exc)

    @server.tool(
        annotations=mt.ToolAnnotations(
            title="Simulate Escalate Log (Metered Gemini)",
            read_only_hint=False,
            destructive_hint=False,
            open_world_hint=True,
        )
    )
    async def simulate_escalate_log(
        faction: str,
        id: str,
        version: int,
        explain: bool = False,
        idempotency_key: str | None = None,
        trace_id: str | None = None,
    ) -> mt.CallToolResult:
        """[METERED GEMINI 3.1 FLASH-LITE CALL] Synthesize an escalation via POST /simulate/escalate/{id}.

        Opt-in only: the faction service pre-checks 404/409 before invoking
        Gemini 3.1 Flash-Lite (maxOutputTokens: 512) so stale versions spend zero
        tokens. Set explain=true to attach EXPLAIN (FORMAT JSON) planner metrics.
        Not auto-retried on 502/503.
        """
        try:
            return _ok_result(
                await ledger.simulate_escalate_log(
                    faction,
                    id,
                    version,
                    explain=explain,
                    idempotency_key=idempotency_key,
                    trace_id=trace_id,
                )
            )
        except LedgerProblemError as exc:
            return _error_result(exc)

    # --- Gated / high-friction tool ---

    @server.tool(
        annotations=mt.ToolAnnotations(
            title="Assimilate Borg Warehouse (Gated)",
            read_only_hint=False,
            destructive_hint=True,
            idempotent_hint=False,
        )
    )
    async def assimilate_borg(
        confirm: bool = False,
        trace_id: str | None = None,
    ) -> mt.CallToolResult:
        """Run on-demand BigQuery assimilation via POST /borg/assimilate (GATED).

        REFUSES unless confirm=true. Assimilation acquires SHARE locks across all
        six bronze.*_logs tables and bronze.audit_events, uploads an NDJSON
        WRITE_TRUNCATE batch load into subspace_silver.staging_batch, executes a
        GoogleSQL MERGE into subspace_silver.unified_logs, and advances
        bronze.borg_watermarks.
        """
        try:
            return _ok_result(
                await ledger.assimilate_borg(confirm=confirm, trace_id=trace_id)
            )
        except LedgerProblemError as exc:
            return _error_result(exc)

    # --- Resources ---

    @server.resource(
        "ledger://spec/summary",
        name="spec_summary",
        title="Quadrant Subspace Ledger SPEC Summary",
        description="Concise summary of SPEC.md covering the 8-route HTTP contract, six faction schemas, and DC-01 through DC-06.",
        mime_type="text/markdown",
    )
    def spec_summary_resource() -> str:
        return build_spec_summary()

    @server.resource(
        "ledger://borg/dashboard",
        name="borg_dashboard",
        title="Live Borg Dashboard & Watermark Snapshot",
        description="Live snapshot fetched on demand from GET /borg/dashboard.",
        mime_type="application/json",
    )
    async def borg_dashboard_resource() -> str:
        try:
            snapshot = await ledger.get_borg_dashboard()
        except LedgerProblemError as exc:
            raise RuntimeError(json.dumps(exc.to_dict())) from exc
        return json.dumps(snapshot, indent=2)

    return server


def main() -> None:
    config = LedgerConfig.from_env()
    server = create_server(config=config)
    if config.transport == "streamable-http":
        server.run(
            transport="streamable-http",
            host=config.host,
            port=config.port,
            transport_security=_build_transport_security(config),
        )
    else:
        server.run(transport="stdio")


if __name__ == "__main__":
    main()

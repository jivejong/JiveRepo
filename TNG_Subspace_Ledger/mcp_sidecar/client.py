"""Thin async HTTP client for Quadrant Subspace Ledger faction and Borg services."""

from __future__ import annotations

import uuid
from typing import Any
from urllib.parse import quote

import httpx

from mcp_sidecar.config import FACTIONS, LedgerConfig


def classify_status(status: int) -> str:
    """Map an HTTP status code to a structured MCP error category."""
    if status == 404:
        return "NOT_FOUND"
    if status == 409:
        return "VERSION_CONFLICT"
    if status == 422:
        return "VALIDATION_OR_IDEMPOTENCY_ERROR"
    if status in (502, 503):
        return "UPSTREAM_FAILURE"
    return "HTTP_ERROR"


class LedgerProblemError(Exception):
    """Structured error preserving RFC 9457 Problem Details fields (DC-06)."""

    def __init__(
        self,
        *,
        error_category: str,
        status: int,
        type: str,
        title: str,
        detail: str,
        trace_id: str,
        faction: str | None,
        endpoint: str,
    ) -> None:
        super().__init__(f"[{status} {error_category}] {title}: {detail} (trace_id={trace_id})")
        self.error_category = error_category
        self.status = status
        self.type = type
        self.title = title
        self.detail = detail
        self.trace_id = trace_id
        self.faction = faction
        self.endpoint = endpoint

    def to_dict(self) -> dict[str, Any]:
        return {
            "error_category": self.error_category,
            "status": self.status,
            "type": self.type,
            "title": self.title,
            "detail": self.detail,
            "trace_id": self.trace_id,
            "faction": self.faction,
            "endpoint": self.endpoint,
        }


def _encode_id(log_id: str | int) -> str:
    return quote(str(log_id), safe="")


class LedgerClient:
    """Async httpx client wrapping the eight-route faction contract and Borg endpoints."""

    def __init__(
        self,
        config: LedgerConfig,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.config = config
        self._transport = transport
        self._client: httpx.AsyncClient | None = None

    async def _ensure_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(transport=self._transport)
        return self._client

    async def aclose(self) -> None:
        if self._client is not None and not self._client.is_closed:
            await self._client.aclose()

    async def __aenter__(self) -> LedgerClient:
        await self._ensure_client()
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.aclose()

    def validate_faction(self, faction: str, *, trace_id: str, endpoint: str) -> str:
        normalized = faction.strip().lower() if isinstance(faction, str) else ""
        if normalized not in FACTIONS:
            allowed = ", ".join(FACTIONS)
            raise LedgerProblemError(
                error_category="INVALID_FACTION",
                status=422,
                type="about:blank",
                title="Unprocessable Entity",
                detail=f"Unknown faction {faction!r}; expected one of: {allowed}",
                trace_id=trace_id,
                faction=str(faction),
                endpoint=endpoint,
            )
        return normalized

    @staticmethod
    def _validate_version(
        version: Any, *, faction: str, endpoint: str, trace_id: str
    ) -> int:
        if isinstance(version, bool) or not isinstance(version, int) or version < 1:
            raise LedgerProblemError(
                error_category="VALIDATION_OR_IDEMPOTENCY_ERROR",
                status=422,
                type="about:blank",
                title="Unprocessable Entity",
                detail=f"version must be an integer >= 1, got {version!r}",
                trace_id=trace_id,
                faction=faction,
                endpoint=endpoint,
            )
        return version

    def _build_http_error(
        self,
        response: httpx.Response,
        *,
        faction: str | None,
        endpoint: str,
        fallback_trace_id: str,
    ) -> LedgerProblemError:
        status = response.status_code
        header_trace = response.headers.get("X-Trace-Id")
        problem_type = "about:blank"
        title = response.reason_phrase or "HTTP Error"
        detail = ""
        trace_id = header_trace or fallback_trace_id

        parsed: Any = None
        try:
            parsed = response.json()
        except ValueError:
            parsed = None

        if isinstance(parsed, dict):
            problem_type = str(parsed.get("type") or problem_type)
            title = str(parsed.get("title") or title)
            if parsed.get("detail") is not None:
                detail = str(parsed["detail"])
            if parsed.get("trace_id"):
                trace_id = str(parsed["trace_id"])
            if isinstance(parsed.get("status"), int):
                status = parsed["status"]
        if not detail:
            body_text = response.text.strip()
            detail = body_text or f"Upstream returned HTTP {status} for {endpoint}"

        return LedgerProblemError(
            error_category=classify_status(status),
            status=status,
            type=problem_type,
            title=title,
            detail=detail,
            trace_id=trace_id,
            faction=faction,
            endpoint=endpoint,
        )

    async def _request(
        self,
        method: str,
        base_url: str,
        path: str,
        *,
        faction: str | None,
        timeout: float,
        params: dict[str, Any] | None = None,
        json_body: dict[str, Any] | None = None,
        trace_id: str | None = None,
        idempotency_key: str | None = None,
        retry_on_transport_error: bool = False,
    ) -> tuple[int, str, Any]:
        effective_trace_id = trace_id or str(uuid.uuid4())
        endpoint = f"{method} {path}"
        url = f"{base_url}{path}"
        headers = {
            "X-Trace-Id": effective_trace_id,
            "Accept": "application/json, application/problem+json",
        }
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key

        max_attempts = (
            max(1, self.config.write_retry_attempts)
            if (retry_on_transport_error and idempotency_key)
            else 1
        )
        client = await self._ensure_client()

        last_exc: httpx.TransportError | None = None
        response: httpx.Response | None = None
        for _ in range(max_attempts):
            try:
                response = await client.request(
                    method,
                    url,
                    params=params,
                    json=json_body,
                    headers=headers,
                    timeout=timeout,
                )
                break
            except httpx.TransportError as exc:
                last_exc = exc

        if response is None:
            detail = str(last_exc) or "Upstream transport failure"
            raise LedgerProblemError(
                error_category="TRANSPORT_ERROR",
                status=503,
                type="about:blank",
                title="Service Unavailable",
                detail=detail,
                trace_id=effective_trace_id,
                faction=faction,
                endpoint=endpoint,
            )

        if response.status_code >= 400:
            raise self._build_http_error(
                response,
                faction=faction,
                endpoint=endpoint,
                fallback_trace_id=effective_trace_id,
            )

        echoed_trace = response.headers.get("X-Trace-Id") or effective_trace_id
        try:
            body = response.json() if response.content else None
        except ValueError as exc:
            raise LedgerProblemError(
                error_category="UPSTREAM_FAILURE",
                status=502,
                type="about:blank",
                title="Bad Gateway",
                detail=f"Upstream returned invalid JSON: {exc}",
                trace_id=echoed_trace,
                faction=faction,
                endpoint=endpoint,
            ) from exc

        return response.status_code, echoed_trace, body

    # --- Read operations ---

    async def list_logs(
        self, faction: str, *, trace_id: str | None = None
    ) -> dict[str, Any]:
        eff_trace = trace_id or str(uuid.uuid4())
        resolved = self.validate_faction(faction, trace_id=eff_trace, endpoint="GET /logs")
        status, echoed_trace, body = await self._request(
            "GET",
            self.config.faction_base_urls[resolved],
            "/logs",
            faction=resolved,
            timeout=self.config.http_timeout_seconds,
            trace_id=eff_trace,
        )
        return {
            "faction": resolved,
            "status_code": status,
            "trace_id": echoed_trace,
            "logs": body,
        }

    async def get_log(
        self, faction: str, log_id: str | int, *, trace_id: str | None = None
    ) -> dict[str, Any]:
        eff_trace = trace_id or str(uuid.uuid4())
        encoded = _encode_id(log_id)
        endpoint = f"GET /logs/{encoded}"
        resolved = self.validate_faction(faction, trace_id=eff_trace, endpoint=endpoint)
        status, echoed_trace, body = await self._request(
            "GET",
            self.config.faction_base_urls[resolved],
            f"/logs/{encoded}",
            faction=resolved,
            timeout=self.config.http_timeout_seconds,
            trace_id=eff_trace,
        )
        return {
            "faction": resolved,
            "status_code": status,
            "trace_id": echoed_trace,
            "log": body,
        }

    async def get_borg_dashboard(
        self, *, trace_id: str | None = None
    ) -> dict[str, Any]:
        eff_trace = trace_id or str(uuid.uuid4())
        status, echoed_trace, body = await self._request(
            "GET",
            self.config.borg_base_url,
            "/borg/dashboard",
            faction="borg",
            timeout=self.config.borg_timeout_seconds,
            trace_id=eff_trace,
        )
        return {
            "status_code": status,
            "trace_id": echoed_trace,
            "dashboard": body,
        }

    # --- Write operations (CRUD with stable Idempotency-Key retry on transport drops) ---

    async def create_log(
        self,
        faction: str,
        payload: dict[str, Any],
        *,
        idempotency_key: str | None = None,
        trace_id: str | None = None,
    ) -> dict[str, Any]:
        eff_trace = trace_id or str(uuid.uuid4())
        resolved = self.validate_faction(faction, trace_id=eff_trace, endpoint="POST /logs")
        if not isinstance(payload, dict) or not payload:
            raise LedgerProblemError(
                error_category="VALIDATION_OR_IDEMPOTENCY_ERROR",
                status=422,
                type="about:blank",
                title="Unprocessable Entity",
                detail="payload must be a non-empty JSON object",
                trace_id=eff_trace,
                faction=resolved,
                endpoint="POST /logs",
            )
        stable_key = idempotency_key or str(uuid.uuid4())
        status, echoed_trace, body = await self._request(
            "POST",
            self.config.faction_base_urls[resolved],
            "/logs",
            faction=resolved,
            timeout=self.config.http_timeout_seconds,
            json_body=payload,
            trace_id=eff_trace,
            idempotency_key=stable_key,
            retry_on_transport_error=True,
        )
        return {
            "faction": resolved,
            "status_code": status,
            "trace_id": echoed_trace,
            "idempotency_key": stable_key,
            "log": body,
        }

    async def update_log(
        self,
        faction: str,
        log_id: str | int,
        version: int,
        patch: dict[str, Any],
        *,
        idempotency_key: str | None = None,
        trace_id: str | None = None,
    ) -> dict[str, Any]:
        eff_trace = trace_id or str(uuid.uuid4())
        encoded = _encode_id(log_id)
        endpoint = f"PATCH /logs/{encoded}"
        resolved = self.validate_faction(faction, trace_id=eff_trace, endpoint=endpoint)
        validated_version = self._validate_version(
            version, faction=resolved, endpoint=endpoint, trace_id=eff_trace
        )
        if not isinstance(patch, dict) or not patch:
            raise LedgerProblemError(
                error_category="VALIDATION_OR_IDEMPOTENCY_ERROR",
                status=422,
                type="about:blank",
                title="Unprocessable Entity",
                detail="patch must be a non-empty JSON object containing at least one mutable field",
                trace_id=eff_trace,
                faction=resolved,
                endpoint=endpoint,
            )
        if "version" in patch and patch["version"] != validated_version:
            raise LedgerProblemError(
                error_category="VALIDATION_OR_IDEMPOTENCY_ERROR",
                status=422,
                type="about:blank",
                title="Unprocessable Entity",
                detail=(
                    f"patch.version ({patch['version']!r}) conflicts with version "
                    f"argument ({validated_version!r})"
                ),
                trace_id=eff_trace,
                faction=resolved,
                endpoint=endpoint,
            )
        merged_body = {**patch, "version": validated_version}
        stable_key = idempotency_key or str(uuid.uuid4())
        status, echoed_trace, body = await self._request(
            "PATCH",
            self.config.faction_base_urls[resolved],
            f"/logs/{encoded}",
            faction=resolved,
            timeout=self.config.http_timeout_seconds,
            json_body=merged_body,
            trace_id=eff_trace,
            idempotency_key=stable_key,
            retry_on_transport_error=True,
        )
        return {
            "faction": resolved,
            "status_code": status,
            "trace_id": echoed_trace,
            "idempotency_key": stable_key,
            "log": body,
        }

    async def delete_log(
        self,
        faction: str,
        log_id: str | int,
        version: int,
        *,
        idempotency_key: str | None = None,
        trace_id: str | None = None,
    ) -> dict[str, Any]:
        eff_trace = trace_id or str(uuid.uuid4())
        encoded = _encode_id(log_id)
        endpoint = f"DELETE /logs/{encoded}"
        resolved = self.validate_faction(faction, trace_id=eff_trace, endpoint=endpoint)
        validated_version = self._validate_version(
            version, faction=resolved, endpoint=endpoint, trace_id=eff_trace
        )
        stable_key = idempotency_key or str(uuid.uuid4())
        status, echoed_trace, body = await self._request(
            "DELETE",
            self.config.faction_base_urls[resolved],
            f"/logs/{encoded}",
            faction=resolved,
            timeout=self.config.http_timeout_seconds,
            params={"version": validated_version},
            trace_id=eff_trace,
            idempotency_key=stable_key,
            retry_on_transport_error=True,
        )
        return {
            "faction": resolved,
            "status_code": status,
            "trace_id": echoed_trace,
            "idempotency_key": stable_key,
            "result": body,
        }

    # --- Opt-in synthesis operations (NO automatic retry on 502/503 or transport errors) ---

    async def simulate_create_log(
        self,
        faction: str,
        *,
        explain: bool = False,
        idempotency_key: str | None = None,
        trace_id: str | None = None,
    ) -> dict[str, Any]:
        eff_trace = trace_id or str(uuid.uuid4())
        resolved = self.validate_faction(
            faction, trace_id=eff_trace, endpoint="POST /simulate/create"
        )
        params = {"explain": "true"} if explain else None
        status, echoed_trace, body = await self._request(
            "POST",
            self.config.faction_base_urls[resolved],
            "/simulate/create",
            faction=resolved,
            timeout=self.config.simulate_timeout_seconds,
            params=params,
            trace_id=eff_trace,
            idempotency_key=idempotency_key,
            retry_on_transport_error=False,
        )
        return {
            "faction": resolved,
            "status_code": status,
            "trace_id": echoed_trace,
            "idempotency_key": idempotency_key,
            "trace": body,
        }

    async def simulate_escalate_log(
        self,
        faction: str,
        log_id: str | int,
        version: int,
        *,
        explain: bool = False,
        idempotency_key: str | None = None,
        trace_id: str | None = None,
    ) -> dict[str, Any]:
        eff_trace = trace_id or str(uuid.uuid4())
        encoded = _encode_id(log_id)
        endpoint = f"POST /simulate/escalate/{encoded}"
        resolved = self.validate_faction(faction, trace_id=eff_trace, endpoint=endpoint)
        validated_version = self._validate_version(
            version, faction=resolved, endpoint=endpoint, trace_id=eff_trace
        )
        params = {"explain": "true"} if explain else None
        status, echoed_trace, body = await self._request(
            "POST",
            self.config.faction_base_urls[resolved],
            f"/simulate/escalate/{encoded}",
            faction=resolved,
            timeout=self.config.simulate_timeout_seconds,
            params=params,
            json_body={"version": validated_version},
            trace_id=eff_trace,
            idempotency_key=idempotency_key,
            retry_on_transport_error=False,
        )
        return {
            "faction": resolved,
            "status_code": status,
            "trace_id": echoed_trace,
            "idempotency_key": idempotency_key,
            "trace": body,
        }

    # --- Gated Borg assimilation ---

    async def assimilate_borg(
        self, *, confirm: bool = False, trace_id: str | None = None
    ) -> dict[str, Any]:
        eff_trace = trace_id or str(uuid.uuid4())
        if confirm is not True:
            raise LedgerProblemError(
                error_category="CONFIRMATION_REQUIRED",
                status=400,
                type="about:blank",
                title="Confirmation Required",
                detail=(
                    "Refusing POST /borg/assimilate because confirm is not true. "
                    "Assimilation acquires SHARE locks across all six bronze.*_logs tables "
                    "and bronze.audit_events, performs a BigQuery WRITE_TRUNCATE batch load "
                    "and MERGE, and advances bronze.borg_watermarks. Re-invoke with confirm=true "
                    "to proceed."
                ),
                trace_id=eff_trace,
                faction="borg",
                endpoint="POST /borg/assimilate",
            )
        status, echoed_trace, body = await self._request(
            "POST",
            self.config.borg_base_url,
            "/borg/assimilate",
            faction="borg",
            timeout=self.config.borg_timeout_seconds,
            trace_id=eff_trace,
            retry_on_transport_error=False,
        )
        return {
            "status_code": status,
            "trace_id": echoed_trace,
            "assimilation": body,
        }

"""Configuration and faction registry for the Quadrant Subspace Ledger MCP sidecar."""

from __future__ import annotations

import json
import os
from collections.abc import Mapping
from dataclasses import dataclass

FACTIONS: tuple[str, ...] = (
    "ferengi",
    "federation",
    "cardassian",
    "klingon",
    "romulan",
    "vulcan",
)

DEFAULT_FACTION_URLS: dict[str, str] = {
    "ferengi": "http://127.0.0.1:8081",
    "federation": "http://127.0.0.1:8082",
    "cardassian": "http://127.0.0.1:8083",
    "klingon": "http://127.0.0.1:8084",
    "romulan": "http://127.0.0.1:8085",
    "vulcan": "http://127.0.0.1:8086",
}

VALID_TRANSPORTS: tuple[str, ...] = ("stdio", "streamable-http")


def _validate_url(label: str, url: str) -> str:
    cleaned = url.strip().rstrip("/")
    if not cleaned.startswith(("http://", "https://")):
        raise ValueError(f"{label} must start with http:// or https://, got {url!r}")
    return cleaned


def _parse_faction_base_urls(raw: str) -> dict[str, str]:
    merged = dict(DEFAULT_FACTION_URLS)
    text = raw.strip()
    if not text:
        return merged

    overrides: dict[str, str] = {}
    if text.startswith("{"):
        parsed = json.loads(text)
        if not isinstance(parsed, dict):
            raise ValueError("FACTION_BASE_URLS JSON value must be an object mapping faction to base URL")
        for key, value in parsed.items():
            if not isinstance(key, str) or not isinstance(value, str):
                raise ValueError("FACTION_BASE_URLS JSON keys and values must be strings")
            overrides[key.strip().lower()] = value
    else:
        for entry in text.split(","):
            item = entry.strip()
            if not item:
                continue
            if "=" not in item:
                raise ValueError(
                    f"FACTION_BASE_URLS CSV entry must be 'faction=url', got {item!r}"
                )
            key, value = item.split("=", 1)
            overrides[key.strip().lower()] = value.strip()

    for faction, url in overrides.items():
        if faction not in FACTIONS:
            allowed = ", ".join(FACTIONS)
            raise ValueError(f"Unknown faction {faction!r} in FACTION_BASE_URLS; expected one of: {allowed}")
        merged[faction] = _validate_url(f"FACTION_BASE_URLS[{faction}]", url)
    return merged


def _parse_positive_float(environ: Mapping[str, str], name: str, default: float) -> float:
    raw = environ.get(name)
    if raw is None or not raw.strip():
        return default
    value = float(raw.strip())
    if value <= 0:
        raise ValueError(f"{name} must be > 0, got {value}")
    return value


def _parse_positive_int(environ: Mapping[str, str], name: str, default: int) -> int:
    raw = environ.get(name)
    if raw is None or not raw.strip():
        return default
    value = int(raw.strip())
    if value < 1:
        raise ValueError(f"{name} must be >= 1, got {value}")
    return value


@dataclass(frozen=True, slots=True)
class LedgerConfig:
    """Runtime settings loaded from environment variables (no secrets stored here)."""

    faction_base_urls: dict[str, str]
    borg_base_url: str
    http_timeout_seconds: float = 10.0
    simulate_timeout_seconds: float = 35.0
    borg_timeout_seconds: float = 60.0
    write_retry_attempts: int = 2
    transport: str = "stdio"
    host: str = "127.0.0.1"
    port: int = 8090

    @classmethod
    def from_env(cls, environ: Mapping[str, str] | None = None) -> LedgerConfig:
        env = os.environ if environ is None else environ
        faction_urls = _parse_faction_base_urls(env.get("FACTION_BASE_URLS", ""))
        raw_borg = env.get("BORG_BASE_URL", "").strip()
        borg_url = (
            _validate_url("BORG_BASE_URL", raw_borg) if raw_borg else faction_urls["ferengi"]
        )

        transport = (env.get("MCP_TRANSPORT") or "stdio").strip().lower()
        if transport not in VALID_TRANSPORTS:
            allowed = ", ".join(VALID_TRANSPORTS)
            raise ValueError(f"MCP_TRANSPORT must be one of {allowed}, got {transport!r}")

        host = (env.get("MCP_HOST") or "127.0.0.1").strip()
        port = _parse_positive_int(env, "MCP_PORT", 8090)

        return cls(
            faction_base_urls=faction_urls,
            borg_base_url=borg_url,
            http_timeout_seconds=_parse_positive_float(env, "MCP_HTTP_TIMEOUT_SECONDS", 10.0),
            simulate_timeout_seconds=_parse_positive_float(env, "MCP_SIMULATE_TIMEOUT_SECONDS", 35.0),
            borg_timeout_seconds=_parse_positive_float(env, "MCP_BORG_TIMEOUT_SECONDS", 60.0),
            write_retry_attempts=_parse_positive_int(env, "MCP_WRITE_RETRY_ATTEMPTS", 2),
            transport=transport,
            host=host,
            port=port,
        )

"""Kafka producer settings and delivery reporting shared by every producer."""

from __future__ import annotations


def producer_config(bootstrap_servers: str) -> dict:
    """The settings every producer uses (DC-01: acks=all, idempotence off)."""
    return {"bootstrap.servers": bootstrap_servers, "acks": "all", "enable.idempotence": False}


def report_delivery(source: str, err, msg) -> None:
    """For a produce() callback: print a failed delivery, prefixed with `source`."""
    if err is not None:
        # Nothing silently dropped (CLAUDE.md working principle): a failed
        # produce is logged even though the caller carries on either way.
        print(f"{source}: delivery failed for session {msg.key()!r}: {err}")

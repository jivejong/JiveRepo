"""services.simulator.pathology_check - report() over a synthetic raw topic (no broker)."""

import json
import re

from services.simulator.pathology_check import report


def _request(event_id, at="2026-09-16T13:00:00+00:00", **fields):
    event = {
        "event_kind": "request",
        "event_id": event_id,
        "session_id": f"s-{event_id}",
        "run_id": "run-1",
        "received_at": at,
        "source_ip": "203.0.113.5",
        "path": "/x",
    }
    return json.dumps({**event, **fields}).encode()


def test_report_counts_every_pathology_on_the_topic(capsys):
    burst = [
        (b"k", _request(f"b{i}", at=f"2026-09-16T13:00:00.00{i}+00:00", session_id="s-burst"))
        for i in range(5)
    ]
    one_of_each = [
        (b"k", _request("no-ip", source_ip=None)),
        (b"k", _request("no-path", path=None)),
        (b"k", _request("drift", schema_version="v2")),
        (b"k", _request("negative", response_time_ms=-5.0)),
        (b"k", _request("future", at="2999-01-01T00:00:00+00:00")),
        (b"k", _request("late", client_ts="2026-09-16T11:00:00+00:00")),
        (b"k", _request("shuffled", client_ts="2026-09-16T13:00:20+00:00")),
        (b"k", _request("bad-body", request_body='{"truncated": ')),
        (b"k", _request("twice")),
        (b"k", _request("twice")),
        (None, _request("unkeyed")),
        (None, b"not json"),
    ]

    assert report(burst + one_of_each, {}) is True

    counts = re.findall(r"^  (\w+) \(.*?\)\s+(\d+)$", capsys.readouterr().out, flags=re.M)
    assert dict(counts) == dict.fromkeys(
        [
            "burst",
            "clock_skew_future_received_at",
            "clock_skew_negative_response",
            "duplicate_delivery",
            "late_arrival",
            "malformed_body",
            "missing_path",
            "missing_source_ip",
            "out_of_order_client_ts",
            "schema_drift",
            "undeserializable",
            "unkeyed",
        ],
        "1",
    )
    assert report([], {}) is False

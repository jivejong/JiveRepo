"""services.simulator.pathology_check - report() over a synthetic raw topic (no broker)."""

import json
import re

import pytest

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


def _topic_by_pathology() -> dict[str, list[tuple[bytes | None, bytes]]]:
    return {
        "burst": [
            (b"k", _request(f"b{i}", at=f"2026-09-16T13:00:00.00{i}+00:00", session_id="s-burst"))
            for i in range(5)
        ],
        "missing_source_ip": [(b"k", _request("no-ip", source_ip=None))],
        "missing_path": [(b"k", _request("no-path", path=None))],
        "schema_drift": [(b"k", _request("drift", schema_version="v2"))],
        "clock_skew_negative_response": [(b"k", _request("negative", response_time_ms=-5.0))],
        "clock_skew_future_received_at": [
            (b"k", _request("future", at="2999-01-01T00:00:00+00:00"))
        ],
        "late_arrival": [(b"k", _request("late", client_ts="2026-09-16T11:00:00+00:00"))],
        "out_of_order_client_ts": [
            (b"k", _request("shuffled", client_ts="2026-09-16T13:00:20+00:00"))
        ],
        "malformed_body": [(b"k", _request("bad-body", request_body='{"truncated": '))],
        "duplicate_delivery": [(b"k", _request("twice")), (b"k", _request("twice"))],
        "unkeyed": [(None, _request("unkeyed"))],
        "undeserializable": [(None, b"not json")],
    }


def test_report_counts_every_pathology_on_the_topic(capsys):
    topic = [msg for msgs in _topic_by_pathology().values() for msg in msgs]
    assert report(topic, {}) is True

    counts = re.findall(r"^  (\w+) \(.*?\)\s+(\d+)$", capsys.readouterr().out, flags=re.M)
    assert dict(counts) == dict.fromkeys(sorted(_topic_by_pathology()), "1")
    assert report([], {}) is False


@pytest.mark.parametrize("missing", sorted(_topic_by_pathology()))
def test_report_fails_when_any_pathology_is_absent(capsys, missing):
    topic = [msg for name, msgs in _topic_by_pathology().items() if name != missing for msg in msgs]
    assert report(topic, {}) is False
    out = capsys.readouterr().out
    assert re.search(rf"^  {missing} \(.*?\)\s+0  <-- ABSENT$", out, flags=re.M)

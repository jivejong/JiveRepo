"""Pathology verification harness (Phase 3 Part 2 checkpoint).

Runs a corpus with all pathologies enabled, consumes the topic back RAW (the
undeserializable pathology emits non-JSON, which a JSON-parsing consumer would
choke on), and proves each of the ten pathologies is present in real data with
a count - a configured-but-absent pathology means broken injection and an
untested Phase 5. Also runs the three specific checks the review called out.

Corpus size: undeserializable at 0.2% is the binding constraint. runs=12
(~144 sessions, ~2600 request events) gives it a countable handful; ~4 min at
time_scale 0.02.
"""

from __future__ import annotations

import argparse
import json
import random
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta

from confluent_kafka import Consumer, TopicPartition

from services.simulator.catalog import load_villains
from services.simulator.machine import KAFKA_BOOTSTRAP_SERVERS, KAFKA_TOPIC
from services.simulator.pathologies import PathologyConfig, PathologyInjector
from services.simulator.session import run_scripted_session


def run_corpus(runs: int, time_scale: float, seed: int) -> dict[str, str]:
    """Run every villain `runs` times with all pathologies enabled; return
    {session_id: villain_slug} for the runs we control."""
    mapping: dict[str, str] = {}
    for vi, slug in enumerate(load_villains()):
        for r in range(runs):
            rng = random.Random(seed + vi * 1000 + r)
            injector = PathologyInjector(PathologyConfig.load(), rng)
            result = run_scripted_session(
                slug,
                rng=rng,
                sleep_fn=lambda s: time.sleep(s * time_scale),
                injector=injector,
                timing_compression_factor=time_scale,
            )
            mapping[result.session_id] = slug
    return mapping


def consume_raw() -> list[tuple[bytes | None, bytes]]:
    """Every (key, value) on the topic as raw bytes - tolerant of the non-JSON
    undeserializable payloads, and keeps the key so `unkeyed` (null key) is
    countable."""
    consumer = Consumer(
        {
            "bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS,
            "group.id": f"pathology-check-{time.time()}",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
        }
    )
    meta = consumer.list_topics(KAFKA_TOPIC, timeout=10)
    parts = list(meta.topics[KAFKA_TOPIC].partitions)
    consumer.assign([TopicPartition(KAFKA_TOPIC, p, 0) for p in parts])
    ends = {p: consumer.get_watermark_offsets(TopicPartition(KAFKA_TOPIC, p))[1] for p in parts}
    out: list[tuple[bytes | None, bytes]] = []
    done = {p: ends[p] == 0 for p in parts}
    try:
        while not all(done.values()):
            msg = consumer.poll(2.0)
            if msg is None:
                break
            if msg.error():
                continue
            out.append((msg.key(), msg.value()))
            if msg.offset() >= ends[msg.partition()] - 1:
                done[msg.partition()] = True
    finally:
        consumer.close()
    return out


def _parse(value: bytes) -> dict | None:
    try:
        return json.loads(value)
    except (ValueError, UnicodeDecodeError):
        return None


@dataclass
class _Tally:
    """What one pass over the raw topic collects."""

    # All twelve are listed even at zero, so any absent pathology fails the check.
    counts: Counter[str] = field(
        default_factory=lambda: Counter(
            {
                "unkeyed (null Kafka key)": 0,
                "late_arrival (client_ts 1-6h old)": 0,
                "out_of_order_client_ts (shuffled)": 0,
                "malformed_body (invalid JSON body)": 0,
                "missing_source_ip (null source_ip)": 0,
                "missing_path (null path)": 0,
                "schema_drift (v2 + tls_fingerprint)": 0,
                "clock_skew_negative_response (clamp+count)": 0,
                "clock_skew_future_received_at (quarantine)": 0,
                "undeserializable (raw non-JSON bytes)": 0,
                "burst (>=5 requests < 15ms apart)": 0,
                "duplicate_delivery (identical event_id)": 0,
            }
        )
    )
    event_ids: Counter[str] = field(default_factory=Counter)
    twoface_paths: dict[tuple[str, str], set[str]] = field(
        default_factory=lambda: defaultdict(set)  # (session, path) -> event_ids
    )
    run_ids_by_session: dict[str, set[str]] = field(default_factory=lambda: defaultdict(set))
    received_by_session: dict[str, list[float]] = field(default_factory=lambda: defaultdict(list))
    attack_runs: int = 0
    requests_sent_reported: int = 0  # summed from attack_run events (ground truth)
    request_events: int = 0


def _count_request(
    tally: _Tally, key: bytes | None, e: dict, twoface_sessions: set[str], now: datetime
) -> None:
    counts = tally.counts
    tally.request_events += 1
    if key is None:
        counts["unkeyed (null Kafka key)"] += 1
    eid = e["event_id"]
    tally.event_ids[eid] += 1
    sid = e.get("session_id")
    if e.get("source_ip") is None:
        counts["missing_source_ip (null source_ip)"] += 1
    if e.get("path") is None:
        counts["missing_path (null path)"] += 1
    if e.get("schema_version") == "v2" or "tls_fingerprint" in e:
        counts["schema_drift (v2 + tls_fingerprint)"] += 1
    if (rt := e.get("response_time_ms")) is not None and rt < 0:
        counts["clock_skew_negative_response (clamp+count)"] += 1
    if (ra := e.get("received_at")) and datetime.fromisoformat(ra) > now + timedelta(minutes=30):
        counts["clock_skew_future_received_at (quarantine)"] += 1
    if (cts := e.get("client_ts")) is not None:
        delta = datetime.fromisoformat(cts) - datetime.fromisoformat(e["received_at"])
        if delta < timedelta(minutes=-30):
            counts["late_arrival (client_ts 1-6h old)"] += 1
        elif abs(delta.total_seconds()) > 1:
            counts["out_of_order_client_ts (shuffled)"] += 1
    body = e.get("request_body")
    if body is not None and body.strip().startswith("{") and _parse(body.encode()) is None:
        counts["malformed_body (invalid JSON body)"] += 1
    if e.get("run_id") and sid:
        tally.run_ids_by_session[sid].add(e["run_id"])
    if sid and (ra2 := e.get("received_at")):
        tally.received_by_session[sid].append(datetime.fromisoformat(ra2).timestamp())
    if sid in twoface_sessions and e.get("path"):
        tally.twoface_paths[(sid, e["path"])].add(eid)


def _burst_sessions(received_by_session: dict[str, list[float]]) -> int:
    # Burst: the pathology fires requests back-to-back (~HTTP latency apart)
    # while normal compressed pacing leaves a larger gap. Count sessions with a
    # run of >= 5 consecutive requests spaced under 15ms.
    burst_sessions = 0
    for times in received_by_session.values():
        times.sort()
        run_len = 1
        for a, b in zip(times, times[1:], strict=False):
            run_len = run_len + 1 if (b - a) < 0.015 else 1
            if run_len >= 5:
                burst_sessions += 1
                break
    return burst_sessions


def _tally(raw: list[tuple[bytes | None, bytes]], mapping: dict[str, str]) -> _Tally:
    tally = _Tally()
    now = datetime.now(UTC)
    twoface_sessions = {s for s, v in mapping.items() if v == "678-two-face"}
    for key, value in raw:
        e = _parse(value)
        if e is None:
            # A null key on the garbage message is the unkeyed pathology too,
            # but we count unkeyed on request events, where it's clean.
            tally.counts["undeserializable (raw non-JSON bytes)"] += 1
        elif e.get("event_kind") == "attack_run":
            tally.attack_runs += 1
            tally.requests_sent_reported += e.get("requests_sent", 0)
        elif e.get("event_kind") == "request":
            _count_request(tally, key, e, twoface_sessions, now)

    tally.counts["burst (>=5 requests < 15ms apart)"] = _burst_sessions(tally.received_by_session)
    tally.counts["duplicate_delivery (identical event_id)"] = sum(
        c - 1 for c in tally.event_ids.values() if c > 1
    )
    return tally


def _print_counts(tally: _Tally) -> list[str]:
    """Print every count and return the labels that are zero."""
    print("\n=== pathology counts (real consumed data) ===")
    absent = []
    for label, n in sorted(tally.counts.items()):
        flag = "  <-- ABSENT" if n == 0 else ""
        if n == 0:
            absent.append(label)
        print(f"  {label:44} {n:5}{flag}")
    print(f"  attack_run events published                  {tally.attack_runs:5}")
    return absent


def _print_specific_checks(tally: _Tally) -> int:
    """Print the three specific checks; return how many sessions span runs."""
    print("\n=== specific checks ===")
    # 1. Two-Face distinct-event_id duplicate requests coexist with
    #    identical-event_id delivery duplicates. A (session, path) with >= 2
    #    distinct event_ids is Two-Face re-issuing the same request.
    tf_distinct = sum(1 for ids in tally.twoface_paths.values() if len(ids) >= 2)
    delivery_dupes = sum(1 for c in tally.event_ids.values() if c > 1)
    print(
        f"  Two-Face duplicate requests (distinct event_id): {tf_distinct} sessions; "
        f"delivery duplicates (identical event_id): {delivery_dupes}. "
        f"Distinguishable by event_id equality - dedupe removes the latter, keeps the former."
    )
    # 2. undeserializable emitted; handling is Phase 4.
    print(
        f"  Undeserializable emitted now: "
        f"{tally.counts['undeserializable (raw non-JSON bytes)']} raw "
        f"non-JSON messages on the topic. The CONSUMER quarantines them - that's Phase 4; here we "
        f"only prove they're emitted."
    )
    # 3. session-merge bug stays fixed: distinct runs -> distinct session_ids.
    shared = {s: rids for s, rids in tally.run_ids_by_session.items() if len(rids) > 1}
    print(
        f"  Session-merge fixed: {len(tally.run_ids_by_session)} sessions, "
        f"{len(shared)} shared by >1 run (want 0)."
    )
    return len(shared)


def _print_reconciliation(tally: _Tally) -> None:
    # The mart_reconciliation shape (docs/03). Computed here in Python; Phase
    # 5's dbt mart_reconciliation must reproduce these same numbers on the same
    # corpus (the harness/dbt cross-check).
    counts = tally.counts
    dup_extra = counts["duplicate_delivery (identical event_id)"]
    print("\n=== reconciliation (pre-consumer; Phase 5 dbt must reproduce) ===")
    print(f"  requests sent by simulator (attack_runs):    {tally.requests_sent_reported}")
    print(f"  request events on topic:                     {tally.request_events}")
    print(f"  of which duplicate-delivery copies:          {dup_extra}")
    malformed = counts["malformed_body (invalid JSON body)"]
    print(f"  events with invalid JSON body:               {malformed}")
    late = counts["late_arrival (client_ts 1-6h old)"]
    print(f"  late arrivals detected:                      {late}")
    undeser = counts["undeserializable (raw non-JSON bytes)"]
    print(f"  undeserializable (non-JSON) messages:        {undeser}")
    print(f"  attack_run rows:                             {tally.attack_runs}")
    print(
        "  Note: request events on topic exceed requests-sent (attack_runs counts only technique-"
        "driven sends) by one session warm-up request each, plus duplicate-delivery copies, minus "
        "undeserializable substitutions. Dedupe/quarantine reconcile it in Phase 4/5."
    )


def report(raw: list[tuple[bytes | None, bytes]], mapping: dict[str, str]) -> bool:
    tally = _tally(raw, mapping)
    absent = _print_counts(tally)
    shared = _print_specific_checks(tally)
    _print_reconciliation(tally)

    ok = not absent and not shared
    summary = "every pathology present, checks pass"
    if not ok:
        summary = f"absent={absent} shared={shared}"
    print(f"\n{'PASS' if ok else 'FAIL'}: {summary}")
    return ok


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=12)
    ap.add_argument("--time-scale", type=float, default=0.02)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    print(f"running 12 villains x {args.runs} runs, all pathologies enabled ...")
    t0 = time.time()
    mapping = run_corpus(args.runs, args.time_scale, args.seed)
    print(f"corpus ran in {time.time() - t0:.1f}s")
    time.sleep(2.0)
    raw = consume_raw()
    print(f"consumed {len(raw)} messages across {len(mapping)} sessions")
    ok = report(raw, mapping)
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()

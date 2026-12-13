"""The poll loop: buffer, flush, then commit — in that order.

**The ordering is the whole point of this module.** Offsets are committed only
after every Parquet file and quarantine file in the batch is safely on disk. A
crash in between replays the batch and produces duplicates, which is
at-least-once delivery working as designed (docs/01) — deduplication is
staging's job in Phase 5.

Inverting it (commit first, write after) produces a consumer that passes every
unit test here and silently loses a batch on every crash, which is why the
checkpoint verifies the ordering by killing the process mid-batch rather than by
reading this file. See docs/exercises.md.

SIGTERM (`docker stop`, `make dev-down`) is trapped and drains: normal shutdown
strands nothing. SIGKILL (`docker kill`) cannot be trapped, and that is exactly
what the restart exercise uses to force the replay.
"""

from __future__ import annotations

import json
import logging
import signal
import time
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol

from services.consumer.schemas import KIND_FIELDS
from services.consumer.writer import (
    CONVERSION_ERRORS,
    INVALID_FIELDS,
    UNDESERIALIZABLE,
    PartitionKey,
    parse_timestamp,
    partition_key,
    split_unconvertible,
    write_parquet,
    write_quarantine,
)

log = logging.getLogger("consumer")

# What parse_event raises. Deeply nested JSON overflows the parser's recursion.
UNPARSEABLE = (ValueError, RecursionError)


def parse_event(raw: bytes | None) -> dict[str, Any]:
    """The message value as an event of a known kind, or a ValueError saying why
    it is undeserializable. `landing_check` classifies topic messages with this
    too, so the two agree on what counts as one."""
    if raw is None:
        raise ValueError("null message value")
    event = json.loads(raw)
    if not isinstance(event, dict):
        raise ValueError(f"expected a JSON object, got {type(event).__name__}")
    kind = event.get("event_kind")
    if not isinstance(kind, str) or kind not in KIND_FIELDS:
        # event_kind names the landing directory, so an arbitrary value could
        # write outside data/raw.
        raise ValueError(f"unknown event_kind {kind!r}")
    return event


class KafkaConsumer(Protocol):
    """The slice of confluent_kafka.Consumer this module uses, so the tests can
    drive the loop with a fake instead of a broker."""

    def poll(self, timeout: float) -> Any: ...
    def commit(self, asynchronous: bool = ...) -> Any: ...
    def close(self) -> None: ...


class LandingConsumer:
    def __init__(
        self,
        consumer: KafkaConsumer,
        data_root: Path,
        flush_max_messages: int = 5_000,
        flush_interval_s: float = 30.0,
        clock: Any = time.monotonic,
        debug_pre_commit_delay_s: float = 0.0,
    ) -> None:
        self.consumer = consumer
        self.data_root = data_root
        self.flush_max_messages = flush_max_messages
        self.flush_interval_s = flush_interval_s
        self.clock = clock
        # Testing aid ONLY, default 0 (no-op in normal operation). The real
        # write-then-commit window this class exists to get right is normally
        # microseconds wide - too narrow to land `docker kill` in on purpose.
        # Set CONSUMER_DEBUG_PRE_COMMIT_DELAY_S to widen it so the restart
        # exercise (docs/exercises.md) can hit it deterministically instead of
        # by timing luck.
        self.debug_pre_commit_delay_s = debug_pre_commit_delay_s

        self.buffer: dict[PartitionKey, list[dict[str, Any]]] = defaultdict(list)
        # (partition, offset, key, raw, error, category)
        self.quarantined: list[tuple[int, int, bytes | None, bytes, str, str]] = []
        # (key, raw) of each buffered row, for quarantining one that turns out
        # at flush time not to fit its columns.
        self.originals: dict[tuple[int, int], tuple[bytes | None, bytes]] = {}
        self.buffered = 0
        self.last_flush = clock()
        self.running = True

        # Counters, reported on shutdown and asserted by the tests.
        self.flushes = 0
        self.rows_landed = 0
        self.rows_quarantined = 0

    # -- shutdown ---------------------------------------------------------

    def install_signal_handlers(self) -> None:
        for sig in (signal.SIGTERM, signal.SIGINT):
            signal.signal(sig, self._request_stop)

    def _request_stop(self, signum, _frame) -> None:
        log.info("signal %s received; draining before exit", signum)
        self.running = False

    # -- the loop ---------------------------------------------------------

    def run(self) -> None:
        try:
            while self.running:
                message = self.consumer.poll(1.0)
                if message is not None:
                    self.handle(message)
                if self.should_flush():
                    self.flush_and_commit()
            # Graceful shutdown: land what's buffered rather than replaying it.
            self.flush_and_commit()
        finally:
            self.consumer.close()
            log.info(
                "stopped after %d flushes: %d rows landed, %d quarantined",
                self.flushes,
                self.rows_landed,
                self.rows_quarantined,
            )

    def handle(self, message: Any) -> None:
        if message.error() is not None:
            log.warning("kafka error, skipping: %s", message.error())
            return

        raw = message.value()
        try:
            event = parse_event(raw)
        except UNPARSEABLE as exc:
            # The undeserializable pathology (docs/03 row 6), a tombstone, or an
            # event of no known kind. Park it and keep going — the offset still
            # commits with this batch, because quarantining IS the successful
            # handling of this message.
            self._quarantine(message, str(exc), UNDESERIALIZABLE)
            return

        event["kafka_partition"] = message.partition()
        event["kafka_offset"] = message.offset()
        event["landed_at"] = datetime.now(UTC)

        try:
            partition = self._partition_for(event)
        except OverflowError as exc:
            # A received_at that leaves the datetime range once shifted to UTC.
            self._quarantine(message, f"received_at: {exc}", INVALID_FIELDS)
            return

        self.buffer[partition].append(event)
        self.originals[message.partition(), message.offset()] = (message.key(), raw)
        self.buffered += 1

    def _quarantine(self, message: Any, error: str, category: str) -> None:
        self.quarantined.append(
            (
                message.partition(),
                message.offset(),
                message.key(),
                message.value() or b"",
                error,
                category,
            )
        )
        self.buffered += 1

    def _partition_for(self, event: dict[str, Any]) -> PartitionKey:
        """Hive partition from `received_at`.

        If `received_at` is missing or unparseable, fall back to the consumer's
        own clock and land the row with its original bad value intact, so Phase
        5 staging can still flag it (docs/02). No current pathology produces
        this, but one null would otherwise crash the batch — the halt-on-bad-data
        failure this phase exists to prevent.
        """
        received_at = parse_timestamp(event.get("received_at"))
        if received_at is None:
            log.warning(
                "event %s has unusable received_at %r; partitioning by landed_at",
                event.get("event_id"),
                event.get("received_at"),
            )
            received_at = event["landed_at"]
        return partition_key(event["event_kind"], received_at)

    def should_flush(self) -> bool:
        if self.buffered == 0:
            return False
        if self.buffered >= self.flush_max_messages:
            return True
        return (self.clock() - self.last_flush) >= self.flush_interval_s

    def flush_and_commit(self) -> None:
        """Write everything, then commit. Never the other way round.

        If a write raises, the commit does not happen and the batch is replayed
        on restart — the failure mode is duplicate data, never lost data.
        """
        if self.buffered == 0:
            return

        rejected = 0
        for key, rows in self.buffer.items():
            rejected += self._land(key, rows)
        for entry in self.quarantined:
            write_quarantine(self.data_root, *entry)
            self.rows_quarantined += 1

        if self.debug_pre_commit_delay_s:
            # Never reached in normal operation (see __init__). Holds the batch
            # open, written-but-uncommitted, so a kill here proves the ordering.
            log.warning(
                "DEBUG: holding %.1fs after flush, before commit - "
                "written but uncommitted; a kill now must replay this batch",
                self.debug_pre_commit_delay_s,
            )
            time.sleep(self.debug_pre_commit_delay_s)

        # Only now. Everything above is durable.
        self.consumer.commit(asynchronous=False)

        log.info(
            "flushed %d messages across %d partitions (%d quarantined); offsets committed",
            self.buffered,
            len(self.buffer),
            len(self.quarantined) + rejected,
        )
        self.buffer.clear()
        self.originals.clear()
        self.quarantined.clear()
        self.buffered = 0
        self.last_flush = self.clock()
        self.flushes += 1

    def _land(self, key: PartitionKey, rows: list[dict[str, Any]]) -> int:
        """Write one partition's rows. Returns how many were quarantined instead,
        because a field value doesn't fit its column: one such row must not stop
        the batch, which would replay and fail the same way for ever."""
        try:
            write_parquet(self.data_root, key, rows)
            self.rows_landed += len(rows)
            return 0
        except CONVERSION_ERRORS:
            good, bad = split_unconvertible(key[0], rows)
            if not bad:
                raise  # not any row's fault, so don't commit past it

        for row, error in bad:
            position = row["kafka_partition"], row["kafka_offset"]
            key_bytes, raw = self.originals[position]
            log.warning("quarantining partition=%d offset=%d: %s", *position, error)
            write_quarantine(self.data_root, *position, key_bytes, raw, error, INVALID_FIELDS)
            self.rows_quarantined += 1
        if good:
            write_parquet(self.data_root, key, good)
            self.rows_landed += len(good)
        return len(bad)

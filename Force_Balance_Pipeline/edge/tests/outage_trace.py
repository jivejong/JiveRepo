"""Simulated outage scenario rigs of Phase 3, on a fake clock, imported by edge/tests/test_probe_outage.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _probe_support import Rig, epoch  # noqa: E402


def outage_45_minutes(detect_after=90.0):
    """12:00 start, the link is cut at 12:31:00 and restored at 13:16:00 (45 minutes), run to 14:00."""
    from _probe_support import FakePublisher
    rig = Rig(start="2026-09-27T12:00:00", publisher=FakePublisher(detect_after=detect_after))
    rig.run_until("2026-09-27T14:00:05", at=[(31 * 60, rig.publisher.cut), (76 * 60, rig.publisher.restore)])
    return rig


def outage_long(restore="2026-09-27T15:14:55", end="2026-09-27T16:00:05"):
    """A long outage that ends 5 seconds before a scan, as the backfill models it: the drain is still running when the live
    scan is taken. Cut 12:31; the default restore is 15:14:55 (10 scans buffered, 600 rows: batches of 500 and 100); restoring at
    15:44:55 buffers 12 scans (720 rows: batches of 500 and 220)."""
    rig = Rig(start="2026-09-27T12:00:00")
    rig.run_until(end, at=[(31 * 60, rig.publisher.cut), (epoch(restore) - epoch("2026-09-27T12:00:00"), rig.publisher.restore)])
    return rig


def crash_in_the_drain():
    """The long outage, but the process dies 3 seconds after the link returns: batch 1 (500 rows) has been acknowledged and deleted,
    batch 2 (220) has not been sent (the 10 s pause). The restart finds 220 rows in buffer.db and drains them."""
    rig = Rig(start="2026-09-27T12:00:00")
    rig.run_until("2026-09-27T15:14:58", at=[(31 * 60, rig.publisher.cut), (3 * 3600 + 14 * 60 + 55, rig.publisher.restore)])
    rig.crash()
    rig.run_until("2026-09-27T16:00:05")
    return rig

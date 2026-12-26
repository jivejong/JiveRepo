"""ULIDs for gold.deployment.deployment_id (doc 03 "gold.deployment": deployment_id is a ULID)."""
import os
import sys
import time
from pathlib import Path

_BRIDGE_DIR = str(Path(__file__).resolve().parents[1] / "ingest" / "bridge")
if _BRIDGE_DIR not in sys.path:
    sys.path.insert(0, _BRIDGE_DIR)

from ulid_codec import encode_ulid  # noqa: E402


def new_ulid(now_ms, rand):
    """A ULID from a millisecond timestamp and exactly 10 random bytes."""
    if len(rand) != 10:
        raise ValueError("rand must be 10 bytes")
    if not 0 <= now_ms < (1 << 48):
        raise ValueError("now_ms must fit in 48 bits")
    return encode_ulid(now_ms, int.from_bytes(rand, "big"))


def ulid_now():
    return new_ulid(int(time.time() * 1000), os.urandom(10))

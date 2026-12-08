from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from catalog import get_tier_info, load_fallback_batch
from progression import should_accept_refill


@pytest.mark.parametrize("tier", [1, 2, 3, 4, 5])
def test_r009_fallback_cycle_offset_rotates_the_batch(tier: int) -> None:
    lang = get_tier_info(tier).languages[-1]
    snippets = load_fallback_batch(tier, lang)["snippets"]
    rotated = load_fallback_batch(tier, lang, cycle_offset=3)["snippets"]
    assert rotated[0] == snippets[3]


def test_r008_refill_request_deduplication() -> None:
    assert should_accept_refill(1, 0) is True
    assert should_accept_refill(1, 1) is False
    assert should_accept_refill(2, 1) is True

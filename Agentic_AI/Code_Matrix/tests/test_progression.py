from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from catalog import get_tier_info, load_fallback_batch


@pytest.mark.parametrize("tier", [1, 2, 3, 4, 5])
def test_r009_fallback_cycle_offset_rotates_the_batch(tier: int) -> None:
    lang = get_tier_info(tier).languages[-1]
    snippets = load_fallback_batch(tier, lang)["snippets"]
    rotated = load_fallback_batch(tier, lang, cycle_offset=3)["snippets"]
    assert rotated[0] == snippets[3]

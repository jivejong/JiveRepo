from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from catalog import get_tier_info, load_fallback_batch
from progression import (
    advance_polyglot_tier,
    should_accept_refill,
    speed_for_cleared,
)


@pytest.mark.parametrize("tier", [1, 2, 3, 4, 5])
def test_r009_fallback_bank_has_50_balanced_snippets(tier: int) -> None:
    lang = get_tier_info(tier).languages[-1]
    batch = load_fallback_batch(tier, lang)
    snippets = batch["snippets"]
    assert len(snippets) == 10
    assert all(s["language"] == lang for s in snippets)
    assert sum(1 for s in snippets if s["is_valid"]) == 5
    assert sum(1 for s in snippets if not s["is_valid"]) == 5
    rotated = load_fallback_batch(tier, lang, cycle_offset=3)["snippets"]
    assert rotated[0] == snippets[3]


@pytest.mark.parametrize(
    ("cleared", "expected_speed"),
    [(0, "Slow"), (2, "Slow"), (3, "Medium"), (5, "Medium"), (6, "Fast"), (8, "Fast")],
)
def test_r005_polyglot_tier_progression_and_victory(
    cleared: int, expected_speed: str
) -> None:
    assert speed_for_cleared("polyglot", cleared) == expected_speed
    assert advance_polyglot_tier(1, 8, 2) == "active"
    assert advance_polyglot_tier(1, 9, 2) == "tier_cleared"
    assert advance_polyglot_tier(4, 9, 0) == "tier_cleared"
    assert advance_polyglot_tier(5, 9, 2) == "victory"
    assert advance_polyglot_tier(5, 9, 3) == "game_over"


@pytest.mark.parametrize(
    ("cleared", "expected_speed"),
    [(0, "Slow"), (4, "Slow"), (5, "Medium"), (9, "Medium"), (10, "Fast"), (14, "Fast"), (15, "Overdrive")],
)
def test_r006_single_language_speed_escalation(
    cleared: int, expected_speed: str
) -> None:
    assert speed_for_cleared("single", cleared) == expected_speed


def test_r008_refill_request_deduplication() -> None:
    assert should_accept_refill(1, 0) is True
    assert should_accept_refill(1, 1) is False
    assert should_accept_refill(2, 1) is True

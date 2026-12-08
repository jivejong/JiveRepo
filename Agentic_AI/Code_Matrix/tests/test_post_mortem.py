from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from progression import build_post_mortem_rows, compute_post_mortem_metrics


@pytest.mark.parametrize(
    ("cards", "elapsed_ms", "expected_acc", "expected_rpm"),
    [
        ([], 0, 0.0, 0.0),
        ([{"is_correct": True}, {"is_correct": False}, {"is_correct": True}, {"is_correct": False}], 30000, 50.0, 8.0),
        ([{"is_correct": True} for _ in range(9)], 60000, 100.0, 9.0),
    ],
)
def test_r012_accuracy_and_rpm_metrics(
    cards: list[dict], elapsed_ms: int, expected_acc: float, expected_rpm: float
) -> None:
    accuracy, rpm = compute_post_mortem_metrics(cards, elapsed_ms)
    assert accuracy == expected_acc
    assert rpm == expected_rpm


@pytest.mark.parametrize("strike_count", [0, 1, 2, 3])
def test_r012_post_mortem_rows_for_zero_to_three_strikes(strike_count: int) -> None:
    strikes = [
        {
            "language": "Python",
            "code": f"x = {i}\nprint(x / 0)",
            "player_decision": "approve",
            "is_valid": False,
            "defect_category": "runtime",
            "explanation": "Divides by zero.",
        }
        for i in range(strike_count)
    ]
    rows = build_post_mortem_rows(strikes)
    assert len(rows) == strike_count
    for i, row in enumerate(rows):
        assert row["Language"] == "Python"
        assert row["Code Snippet"] == f"x = {i}\nprint(x / 0)"
        assert row["Your Decision"] == "APPROVE"
        assert row["Ground Truth"] == "DEFECTIVE"
        assert row["Defect Category"] == "runtime"
        assert row["Explanation"] == "Divides by zero."

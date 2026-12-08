from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from catalog import (
    TIER_CATALOG,
    find_language_tier,
    get_all_languages,
    get_tier_info,
    load_fallback_batch,
)


def test_r002_five_tier_roster_and_whitespace_excluded() -> None:
    assert list(TIER_CATALOG.keys()) == [1, 2, 3, 4, 5]
    all_languages = get_all_languages()
    assert len(all_languages) == 34
    assert len(set(all_languages)) == 34
    assert "Whitespace" not in all_languages
    assert get_tier_info(1).presenter == "Gavin Belson"
    assert get_tier_info(5).title == "Tenured Resident of Malebolge"


@pytest.mark.parametrize(
    ("language", "expected_tier"),
    [("Python", 1), ("COBOL", 2), ("Forth", 3), ("Verilog", 4), ("Malbolge", 5)],
)
def test_r001_language_tier_lookup_and_invalid_boundary(
    language: str, expected_tier: int
) -> None:
    assert find_language_tier(language) == expected_tier
    with pytest.raises(ValueError, match="Whitespace"):
        find_language_tier("Whitespace")
    with pytest.raises(ValueError, match="tier"):
        get_tier_info(9)


@pytest.mark.parametrize("tier", [1, 2, 3, 4, 5])
def test_r009_fallback_bank_structure_and_language_priority(tier: int) -> None:
    info = get_tier_info(tier)
    for language in info.languages:
        batch = load_fallback_batch(tier, language)
        snippets = batch["snippets"]
        assert len(snippets) == 10
        assert len({item["code"] for item in snippets}) == 10
        assert batch["presenter_roast"]
        assert all(item["language"] == language for item in snippets)
        assert sum(1 for item in snippets if item["is_valid"] is True) == 5
        assert sum(1 for item in snippets if item["is_valid"] is False) == 5
        for item in snippets:
            lines = item["code"].splitlines()
            assert 3 <= len(lines) <= 5
            assert all(line.strip() for line in lines)
            assert item["explanation"].strip()
            assert (item["bug_line"] == 0) if item["is_valid"] else (1 <= item["bug_line"] <= len(lines))

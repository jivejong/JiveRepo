from pathlib import Path
import sys

from PIL import Image
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from badges import DEFAULT_BADGES_DIR, build_badge_payload, encode_badge_data_uri


@pytest.mark.parametrize(
    "filename",
    ["tier_1.png", "tier_2.png", "tier_3.png", "tier_4.png", "tier_5.png", "tier_single.png"],
)
def test_r010_six_base_badge_pngs_are_1200x675(filename: str) -> None:
    path = DEFAULT_BADGES_DIR / filename
    assert path.exists()
    with Image.open(path) as img:
        assert img.format == "PNG"
        assert img.size == (1200, 675)
    uri = encode_badge_data_uri(path)
    assert uri.startswith("data:image/png;base64,")


def test_r010_polyglot_vs_single_badge_rules_and_ip_safety() -> None:
    telemetry = {"llm_tokens": 1200}
    poly_outcome = {
        "mode": "polyglot",
        "highest_tier_cleared": 3,
        "peak_speed": "Fast",
        "audited_languages": ["Python", "C", "Forth"],
        "accuracy_pct": 92.5,
        "rpm": 36.0,
        "presenter_roast": "Saved on punch cards.",
    }
    poly = build_badge_payload(poly_outcome, telemetry)
    assert poly["presenter_award"]["presenter_name"] == "Lewis Skolnick"
    args = poly["component_args"]
    assert args["title"] == "TIER 3: MAINFRAME ARCHAEOLOGIST"
    assert "100% Jive Certified" in args["share_text"]
    assert "github.com/jivejong/jiverepo" in args["share_text"]
    assert "footer_primary" not in args and "footer_secondary" not in args
    assert not any("portrait" in k or "avatar" in k for k in args)

    single_outcome = {
        "mode": "single",
        "selected_language": "Rust",
        "highest_tier_cleared": 0,
        "peak_speed": "Fast",
        "audited_languages": ["Rust"],
        "accuracy_pct": 88.0,
        "rpm": 41.0,
        "presenter_roast": "Borrow checker approved.",
    }
    single = build_badge_payload(single_outcome, telemetry)
    assert single["presenter_award"] is None
    assert single["component_args"]["title"] == "SINGLE-STACK AUDIT: RUST"
    assert single["component_args"]["subtitle"] == "PEAK SPEED: FAST"
    assert "TIER " not in single["component_args"]["title"]

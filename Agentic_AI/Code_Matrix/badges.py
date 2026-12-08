import base64
from pathlib import Path

from catalog import get_tier_info

DEFAULT_BADGES_DIR = Path(__file__).parent / "assets" / "badges"
FOOTER_PRIMARY = "100% Jive Certified"
FOOTER_SECONDARY = "github.com/jivejong/jiverepo"


def encode_badge_data_uri(path: Path) -> str:
    if not path.exists():
        raise ValueError(f"badge asset {path}: file does not exist")
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def _build_mode_details(outcome: dict, assets_dir: Path) -> tuple[Path, str, str, dict | None]:
    if outcome.get("mode") == "polyglot":
        cleared = int(outcome.get("highest_tier_cleared", 0))
        badge_tier = max(1, min(5, cleared))
        info = get_tier_info(badge_tier)
        title = f"TIER {badge_tier}: {info.title.upper()}"
        subtitle = (
            f"POLYGLOT MASTER - {info.name.upper()}"
            if cleared > 0
            else "POLYGLOT MASTER - TIER 1 ATTEMPT"
        )
        award = {
            "presenter_name": info.presenter,
            "tier_title": info.title,
            "roast": str(outcome.get("presenter_roast", "")),
        }
        return (assets_dir / f"tier_{badge_tier}.png", title, subtitle, award)

    audited = outcome.get("audited_languages") or ["Code"]
    primary_lang = str(outcome.get("selected_language") or audited[0])
    peak_speed = str(outcome.get("peak_speed", "Slow"))
    return (
        assets_dir / "tier_single.png",
        f"SINGLE-STACK AUDIT: {primary_lang.upper()}",
        f"PEAK SPEED: {peak_speed.upper()}",
        None,
    )


def build_badge_payload(
    outcome: dict,
    telemetry: dict,
    assets_dir: Path = DEFAULT_BADGES_DIR,
) -> dict:
    badge_path, title, subtitle, award = _build_mode_details(outcome, assets_dir)
    languages = list(outcome.get("audited_languages") or [])
    accuracy = outcome.get("accuracy_pct", 0.0)
    rpm = outcome.get("rpm", 0.0)
    tokens = int(telemetry.get("llm_tokens", 0))
    quote = str(outcome.get("presenter_roast", ""))
    stack_label = ", ".join(languages) if languages else "N/A"
    share_text = (
        f"Code_Matrix Audit: {title} ({subtitle}) | "
        f"{accuracy}% accuracy at {rpm} RPM across {stack_label}. "
        f"{FOOTER_PRIMARY} - https://{FOOTER_SECONDARY}"
    )
    return {
        "presenter_award": award,
        "component_args": {
            "base_png_uri": encode_badge_data_uri(badge_path),
            "mode": outcome.get("mode", "polyglot"),
            "title": title,
            "subtitle": subtitle,
            "audited_languages": languages,
            "accuracy_pct": accuracy,
            "rpm": rpm,
            "llm_tokens": tokens,
            "quote": quote,
            "share_text": share_text,
        },
    }

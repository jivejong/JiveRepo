from dataclasses import dataclass
import json
from pathlib import Path

DEFAULT_FALLBACK_PATH = Path(__file__).parent / "fallback_snippets.json"


@dataclass(frozen=True)
class TierInfo:
    tier: int
    name: str
    languages: tuple[str, ...]
    presenter: str
    title: str


@dataclass(frozen=True)
class RunConfig:
    mode: str
    selected_language: str
    access_code: str | None = None


TIER_CATALOG: dict[int, TierInfo] = {
    1: TierInfo(
        tier=1,
        name="Modern Contemporary",
        languages=(
            "Python",
            "TypeScript/JS",
            "Node",
            "React",
            "Go",
            "Rust",
            "Java",
            "C#",
            "C++",
            "SQL",
        ),
        presenter="Gavin Belson",
        title="LGTM Intern",
    ),
    2: TierInfo(
        tier=2,
        name="Legacy Workhorses",
        languages=("Perl", "PHP", "Ruby", "BASIC", "Pascal", "COBOL", "Fortran", "C"),
        presenter="Bill Lumbergh",
        title="Y2K Survivor",
    ),
    3: TierInfo(
        tier=3,
        name="Historic & Rarely Used",
        languages=("PL/I", "Ada", "LISP", "Logo", "Smalltalk", "Forth"),
        presenter="Lewis Skolnick",
        title="Mainframe Archaeologist",
    ),
    4: TierInfo(
        tier=4,
        name="Specialized & Domain",
        languages=("APL", "Tcl", "Lingo", "x86/6502 Assembly", "Verilog", "R"),
        presenter="Jeff Albertson",
        title="Bare-Metal Whisperer",
    ),
    5: TierInfo(
        tier=5,
        name="Dante's Code Review Inferno",
        languages=("Brainfuck", "Chef", "ArnoldC", "Malbolge"),
        presenter="Dilbert",
        title="Tenured Resident of Malebolge",
    ),
}


def get_tier_info(tier: int) -> TierInfo:
    if tier not in TIER_CATALOG:
        raise ValueError(f"tier {tier!r}: expected integer 1..5")
    return TIER_CATALOG[tier]


def get_all_languages() -> list[str]:
    return [language for info in TIER_CATALOG.values() for language in info.languages]


def find_language_tier(language: str) -> int:
    for tier, info in TIER_CATALOG.items():
        if language in info.languages:
            return tier
    raise ValueError(f"language {language!r}: not found in 5-tier catalog")


def load_fallback_batch(
    tier: int,
    language: str,
    path: Path = DEFAULT_FALLBACK_PATH,
    cycle_offset: int = 0,
) -> dict:
    info = get_tier_info(tier)
    if language not in info.languages:
        raise ValueError(f"language {language!r}: not assigned to tier {tier}")
    if not path.exists():
        raise ValueError(f"fallback bank {path}: file does not exist")

    raw = json.loads(path.read_text(encoding="utf-8"))
    tier_entry = raw.get("tiers", {}).get(str(tier))
    if not isinstance(tier_entry, dict) or not tier_entry.get("snippets"):
        raise ValueError(f"fallback bank {path}: missing snippets for tier {tier}")

    snippets = tier_entry["snippets"]
    matching = [item for item in snippets if item.get("language") == language]
    if not matching:
        raise ValueError(f"fallback bank {path}: no snippets for {language!r} in tier {tier}")

    valid = [item for item in matching if item.get("is_valid")]
    defective = [item for item in matching if not item.get("is_valid")]
    ordered: list[dict] = []
    for idx in range(5):
        ordered.append(valid[idx % len(valid)])
        ordered.append(defective[idx % len(defective)])

    if cycle_offset > 0:
        shift = cycle_offset % len(ordered)
        ordered = ordered[shift:] + ordered[:shift]
    return {
        "snippets": ordered,
        "presenter_roast": str(tier_entry.get("presenter_roast", "")),
    }

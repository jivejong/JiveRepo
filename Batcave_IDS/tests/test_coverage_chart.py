"""docs/images/generate_coverage_chart.py - render_svg for a fixed input."""

import hashlib
import runpy
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "docs" / "images" / "generate_coverage_chart.py"


def test_render_svg_output_is_unchanged():
    # A zero bar, a missing source and an empty tier, alongside ordinary bars.
    data = {
        "high": {"baseline": (50.0, 3, 40), "llm": (75.5, 3, 40)},
        "partial": {"baseline": (100.0, 5, 12), "llm": (0.0, 5, 12)},
        "low_camouflaged": {"baseline": (12.5, 1, 7)},
        "low_no_evidence": {},
    }

    svg = runpy.run_path(str(SCRIPT))["render_svg"](data)

    assert hashlib.sha256(svg.encode()).hexdigest() == (
        "aa1772e3672b420ea8e3e8c14e55d2e1a50ee4054242816914351287a1024a85"
    )

"""Layer 1 BehaviorProfile (services/simulator/behavior.py). Checks the
derivation's ordering properties — that the stats drive the parameters in the
documented direction — not exact tuned coefficients, which move during the
separability loop."""

import pytest

from services.simulator.behavior import BehaviorProfile
from services.simulator.catalog import load_villains


def _profiles():
    return {slug: BehaviorProfile.from_villain(v) for slug, v in load_villains().items()}


@pytest.mark.parametrize(
    ("derived", "higher", "lower"),
    [
        ("evasion", "558-riddler", "386-killer-croc"),  # INT 100 vs 19
        ("rotates_user_agent", "558-riddler", "386-killer-croc"),  # INT 100 vs 19
        ("requests_per_min", "386-killer-croc", "457-mister-freeze"),  # SPD 35 vs 12
        ("session_duration_s", "386-killer-croc", "558-riddler"),  # DUR 90 vs 14
        ("failure_tolerance", "386-killer-croc", "558-riddler"),  # DUR 90 vs 14
        ("body_growth", "522-poison-ivy", "678-two-face"),  # PWR 100 vs 9
        ("tier_aggression", "538-ras-al-ghul", "558-riddler"),  # CMB 100 vs 14
    ],
)
def test_a_higher_stat_gives_a_higher_property(derived, higher, lower):
    profiles = _profiles()
    assert getattr(profiles[higher], derived) > getattr(profiles[lower], derived)

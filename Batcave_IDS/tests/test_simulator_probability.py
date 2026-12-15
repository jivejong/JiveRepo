"""docs/07's probability formula and this phase's detected-outcome logic.
Uses a scripted fake RNG rather than real randomness, so each branch of
resolve_attempt's outcome logic is exercised deterministically."""

import pytest

from services.simulator.catalog import Stage, Technique, Villain, load_stages, load_techniques
from services.simulator.probability import (
    compute_detection_probability,
    compute_noise_generated,
    compute_probability,
    resolve_attempt,
)


class _ScriptedRandom:
    """Returns queued values from .random() in order, one call per value."""

    def __init__(self, values: list[float]) -> None:
        self._values = list(values)

    def random(self) -> float:
        return self._values.pop(0)


@pytest.fixture
def brute_force() -> Technique:
    return next(t for t in load_techniques() if t.technique_id == "brute_force")


@pytest.fixture
def stage2() -> Stage:
    return load_stages()[2]


@pytest.fixture
def bane() -> Villain:
    from services.simulator.catalog import load_villains

    return load_villains()["60-bane"]


def test_probability_clamped_to_bounds(brute_force, stage2, bane):
    p = compute_probability(brute_force, bane, stage2, technique_attempt_seq=1)
    assert 0.02 <= p <= 0.95


def test_repeating_a_technique_lowers_success_and_raises_noise(brute_force, stage2, bane):
    first = compute_probability(brute_force, bane, stage2, technique_attempt_seq=1)
    second = compute_probability(brute_force, bane, stage2, technique_attempt_seq=2)
    assert second < first
    assert compute_noise_generated(brute_force, 2) > compute_noise_generated(brute_force, 1)


@pytest.mark.parametrize(
    ("quieter", "louder"),  # each is (noise_generated, evasion)
    [
        ((5, 1.0), (5, 0.0)),  # evasion suppresses detection
        ((5, 1.0), (5, 0.19)),  # the most capable villain is harder to catch than Croc
        ((1, 0.5), (10, 0.5)),  # noise raises detection
    ],
)
def test_detection_rises_with_noise_and_falls_with_evasion(quieter, louder):
    low = compute_detection_probability(*quieter)
    assert 0.0 <= low < compute_detection_probability(*louder)


def test_low_noise_single_attempt_is_quiet_baseline():
    # A single low-noise (noise_level=1) attempt by an average villain should
    # be a low baseline, not a coin flip — otherwise everyone is loud.
    assert compute_detection_probability(noise_generated=1, evasion=0.5) < 0.10


@pytest.mark.parametrize(
    ("detection_roll", "success_roll", "attempt_seq", "outcome"),
    [
        (0.0, 0.0, 3, "detected"),  # detection wins even when the success roll would too
        (0.99, 0.0, 1, "success"),
        (0.99, 0.99, 1, "failure"),
    ],
)
def test_resolution_checks_detection_before_success(
    brute_force, stage2, bane, detection_roll, success_roll, attempt_seq, outcome
):
    rng = _ScriptedRandom([detection_roll, success_roll])
    result = resolve_attempt(brute_force, bane, stage2, attempt_seq, rng=rng)
    assert result.outcome == outcome
    assert result.computed_probability == compute_probability(
        brute_force, bane, stage2, attempt_seq
    )
    assert result.noise_generated == compute_noise_generated(brute_force, attempt_seq)

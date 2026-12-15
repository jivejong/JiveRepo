"""Layer 2 signatures (services/simulator/signatures.py). Each signature's
deterministic quirk, checked on the request-spec transform in isolation."""

import random

import pytest

from services.simulator.signatures import signature_for

SPECS = [("GET", "/admin"), ("POST", "/login")] * 50  # enough for Joker's 25% chance


@pytest.mark.parametrize(
    ("slug", "has_its_quirk"),
    [
        ("558-riddler", lambda sig, out: all("riddle=" in path for _, path in out)),
        ("678-two-face", lambda sig, out: sorted(out) == sorted(SPECS * 2)),
        ("370-joker", lambda sig, out: {method for method, _ in out} - {"GET", "POST"}),
        ("370-joker", lambda sig, out: sig.burstiness == 0),
        (
            "576-scarecrow",
            lambda sig, out: len(out) > len(SPECS) and any("/admin/" in path for _, path in out),
        ),
        ("514-penguin", lambda sig, out: sig.rotate_ip),
        ("60-bane", lambda sig, out: not sig.rotate_ip),
        ("309-harley-quinn", lambda sig, out: sig.burstiness > 0),
        # A long response delay gives high response_time_ms and duration (docs/03).
        ("457-mister-freeze", lambda sig, out: sig.response_delay_ms > 0),
        ("386-killer-croc", lambda sig, out: sig.response_delay_ms == 0),
        # Clean operators exit when the stage machine resolves; Croc grinds on.
        ("538-ras-al-ghul", lambda sig, out: sig.clean_operator),
        ("165-catwoman", lambda sig, out: sig.clean_operator),
        ("386-killer-croc", lambda sig, out: not sig.clean_operator),
        ("999-nobody", lambda sig, out: out == SPECS and not sig.rotate_ip),
    ],
)
def test_each_villain_signature_has_its_quirk(slug, has_its_quirk):
    signature = signature_for(slug)
    assert has_its_quirk(signature, signature.transform(SPECS, random.Random(1)))

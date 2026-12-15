"""Per-run / per-request network identity (services/simulator/identity.py)."""

import random

import pytest

from services.simulator.identity import RunIdentity


@pytest.mark.parametrize(
    ("rotation", "header", "varies"),
    [
        ({}, "X-Forwarded-For", False),
        ({}, "User-Agent", False),
        ({"rotate_ip": True}, "X-Forwarded-For", True),
        ({"rotate_user_agent": True}, "User-Agent", True),
    ],
)
def test_a_header_varies_within_a_run_only_when_rotated(rotation, header, varies):
    identity = RunIdentity(random.Random(1), **rotation)
    values = {identity.headers()[header] for _ in range(30)}
    assert (len(values) > 1) is varies


def test_source_ip_is_test_net():
    ident = RunIdentity(random.Random(3))
    ip = ident.headers()["X-Forwarded-For"]
    assert ip.startswith("192.0.2.")
    octet = int(ip.rsplit(".", 1)[1])
    assert 1 <= octet <= 254


def test_different_runs_get_different_base_ips():
    ips = {RunIdentity(random.Random(seed)).headers()["X-Forwarded-For"] for seed in range(20)}
    assert len(ips) > 1, "distinct runs should not all share one source IP"

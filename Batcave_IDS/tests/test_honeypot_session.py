"""Cookie-based, gap-enforced session derivation (services/honeypot/session.py).

Uses explicit epoch timestamps rather than real sleeps, so the boundary
case is exact and fast rather than flaky.
"""

import pytest

from services.honeypot.session import SessionTracker


@pytest.mark.parametrize("cookie", [None, "never-issued-this-token"])
def test_a_missing_or_unknown_cookie_mints_a_new_session(cookie):
    tracker = SessionTracker(gap_seconds=120)
    sid = tracker.session_id_for(cookie, now_epoch=1000.0)
    assert sid and sid != cookie


@pytest.mark.parametrize(
    ("idle_seconds", "continues"),
    [(1.0, True), (50.0, True), (119.9, True), (120.0, False), (120.1, False)],
)
def test_a_known_cookie_continues_its_session_only_within_the_gap(idle_seconds, continues):
    tracker = SessionTracker(gap_seconds=120)
    first = tracker.session_id_for(None, now_epoch=1000.0)
    second = tracker.session_id_for(first, now_epoch=1000.0 + idle_seconds)
    assert (second == first) is continues


@pytest.mark.parametrize(("idle_seconds", "sessions_held"), [(40.0, 2), (40.1, 1)])
def test_state_is_evicted_after_four_times_the_gap(idle_seconds, sessions_held):
    tracker = SessionTracker(gap_seconds=10)
    tracker.session_id_for(None, now_epoch=0.0)
    tracker.session_id_for(None, now_epoch=idle_seconds)  # a second client triggers the sweep
    assert len(tracker) == sessions_held

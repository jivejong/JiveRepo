"""services.triage.baseline — the nearest-centroid classifier and hard
discriminators, checked against a small synthetic warehouse (no live corpus
needed) and against docs/02's own disambiguating-feature list.
"""

from pathlib import Path

import duckdb
import pytest

from services.simulator.catalog import load_villains
from services.triage.__main__ import _select_sessions, _select_stratified_sessions
from services.triage.baseline import (
    CENTROID_FEATURES,
    HARD_DISCRIMINATORS,
    build_reference_profiles,
    classify_techniques,
    classify_villain,
    load_reference_profiles,
)
from services.triage.reference import sample_session_ids


def _feature_row(**overrides):
    row = dict.fromkeys(CENTROID_FEATURES, 0.0)
    row.update(overrides)
    return row


@pytest.fixture
def con():
    connection = duckdb.connect()
    cols = ", ".join(f"{c} double" for c in CENTROID_FEATURES)
    connection.execute(
        f"create table int_session_features_observed (session_id varchar, run_id varchar, {cols})"
    )
    connection.execute(
        "create table fct_attack_runs "
        "(run_id varchar, villain_slug varchar, session_source varchar default 'headless')"
    )

    # Two well-separated synthetic villains: "loud" has high everything,
    # "quiet" has low everything - trivially separable, to check the
    # mechanics without needing the real corpus's noise.
    for i in range(5):
        connection.execute(
            "insert into int_session_features_observed values (?, ?, "
            + ",".join(["?"] * len(CENTROID_FEATURES))
            + ")",
            [f"loud-session-{i}", f"loud-{i}"] + [100.0 + i] * len(CENTROID_FEATURES),
        )
        connection.execute(
            "insert into fct_attack_runs (run_id, villain_slug) values (?, 'loud-villain')",
            [f"loud-{i}"],
        )
        connection.execute(
            "insert into int_session_features_observed values (?, ?, "
            + ",".join(["?"] * len(CENTROID_FEATURES))
            + ")",
            [f"quiet-session-{i}", f"quiet-{i}"] + [1.0 + i * 0.1] * len(CENTROID_FEATURES),
        )
        connection.execute(
            "insert into fct_attack_runs (run_id, villain_slug) values (?, 'quiet-villain')",
            [f"quiet-{i}"],
        )
    return connection


def test_build_reference_profiles_has_one_centroid_per_villain(con):
    profiles = build_reference_profiles(con)
    assert set(profiles["centroids"]) == {"loud-villain", "quiet-villain"}


def test_nearest_centroid_classifies_a_clear_case_correctly(con):
    profiles = build_reference_profiles(con)
    loud_session = _feature_row(**{f: 102.0 for f in CENTROID_FEATURES})
    predicted, alternates, confidence = classify_villain(loud_session, profiles)
    assert predicted == "loud-villain"
    assert confidence > 0


def test_build_reference_profiles_raises_on_empty_warehouse():
    empty = duckdb.connect()
    cols = ", ".join(f"{c} double" for c in CENTROID_FEATURES)
    empty.execute(
        f"create table int_session_features_observed (session_id varchar, run_id varchar, {cols})"
    )
    empty.execute(
        "create table fct_attack_runs "
        "(run_id varchar, villain_slug varchar, session_source varchar)"
    )
    with pytest.raises(ValueError, match="no labeled sessions"):
        build_reference_profiles(empty)


def test_reference_leaves_out_excluded_and_console_sessions(con):
    con.execute("update fct_attack_runs set session_source = 'console' where run_id = 'loud-0'")
    profiles = build_reference_profiles(con, exclude_session_ids=["quiet-session-1"])
    ids = set(profiles["session_ids"])
    assert "loud-session-0" not in ids
    assert "quiet-session-1" not in ids
    assert len(ids) == 8


def test_committed_reference_covers_the_whole_roster():
    profiles = load_reference_profiles()
    assert set(profiles["centroids"]) == set(load_villains())
    assert set(profiles["sessions_per_villain"]) == set(load_villains())
    assert sum(profiles["sessions_per_villain"].values()) == len(profiles["session_ids"])


def test_committed_reference_shares_no_session_with_the_committed_sample():
    """A clean clone triages the sample, so an overlap would grade the baseline
    on sessions it was built from."""
    reference = set(load_reference_profiles()["session_ids"])
    sample = sample_session_ids(Path(__file__).resolve().parents[1] / "data")
    assert sample, "no committed sample found - this check would be vacuous"
    assert not reference & sample


def test_reference_built_for_other_features_is_rejected(tmp_path):
    path = tmp_path / "reference_profiles.json"
    path.write_text('{"stats": {"request_count": [0, 1]}, "centroids": {}, "session_ids": []}')
    with pytest.raises(ValueError, match="does not match CENTROID_FEATURES"):
        load_reference_profiles(path)


def test_both_selectors_skip_reference_sessions():
    warehouse = duckdb.connect()
    warehouse.execute(
        "create table mart_threat_scores as select * from (values "
        "('ref', 'r1', 90.0, true), ('new', 'r2', 80.0, true)) "
        "t(session_id, run_id, threat_score, above_triage_threshold)"
    )
    warehouse.execute(
        "create table fct_attack_runs as select * from (values "
        "('r1', '60-bane', 'headless'), ('r2', '60-bane', 'headless')) "
        "t(run_id, villain_slug, session_source)"
    )
    assert _select_sessions(warehouse, 10, ["ref"]) == [("new", "r2")]
    assert _select_stratified_sessions(warehouse, 1, ["ref"]) == [("new", "r2")]


def test_stratified_selection_gives_no_slot_to_a_console_session():
    """The evaluation marts drop console sessions, so a higher-scoring one must
    not displace the headless session that would have been scored."""
    warehouse = duckdb.connect()
    warehouse.execute(
        "create table mart_threat_scores as select * from (values "
        "('console', 'r1', 90.0), ('headless', 'r2', 80.0)) t(session_id, run_id, threat_score)"
    )
    warehouse.execute(
        "create table fct_attack_runs as select * from (values "
        "('r1', '60-bane', 'console'), ('r2', '60-bane', 'headless')) "
        "t(run_id, villain_slug, session_source)"
    )
    assert _select_stratified_sessions(warehouse, 1, []) == [("headless", "r2")]


# --- hard discriminators: docs/02's own list, made executable ------------


@pytest.mark.parametrize(
    ("slug", "features", "fires"),
    [
        ("558-riddler", {"riddle_param_count": 1}, True),
        ("558-riddler", {"riddle_param_count": 0}, False),
        ("514-penguin", {"distinct_source_ips": 2}, True),
        ("514-penguin", {"distinct_source_ips": 1}, False),
        ("522-poison-ivy", {"body_bytes_trend": 0.5}, True),
        ("522-poison-ivy", {"body_bytes_trend": 0.49}, False),
        ("576-scarecrow", {"error_ratio": 0.4, "duration_s": 29.0}, True),
        ("576-scarecrow", {"error_ratio": 0.4, "duration_s": 30.0}, False),
        ("576-scarecrow", {"error_ratio": 0.39, "duration_s": 10.0}, False),
        ("538-ras-al-ghul", {"wasted_request_ratio": 0.05, "max_path_tier": 3}, True),
        ("538-ras-al-ghul", {"wasted_request_ratio": 0.06, "max_path_tier": 4}, False),
        ("538-ras-al-ghul", {"wasted_request_ratio": 0.0, "max_path_tier": 2}, False),
        # Croc needs both high volume and a capped tier: the ground-truth
        # discriminator (attempts_per_stage_reached) isn't observable.
        ("386-killer-croc", {"request_count": 40, "max_path_tier": 1}, True),
        ("386-killer-croc", {"request_count": 40, "max_path_tier": 4}, False),
    ],
)
def test_a_hard_discriminator_fires_only_on_its_own_evidence(slug, features, fires):
    assert HARD_DISCRIMINATORS[slug](_feature_row(**features)) is fires


def test_twoface_has_no_hard_discriminator():
    """Found live on the real corpus: exact_duplicate_path_pairs (docs/02's
    named disambiguating feature for him) fired on 143 of 381 sessions when
    only ~28 are really his - Killer Croc's retry-driven path revisits
    produce a nearly identical mean. No single-feature threshold tried
    isolated him; nearest-centroid, which weighs this feature alongside the
    other twelve, is the more principled fallback. Guards against silently
    reintroducing an unreliable rule."""
    assert "678-two-face" not in HARD_DISCRIMINATORS


def test_hard_discriminator_overrides_nearest_centroid(con):
    """A session that LOOKS like loud-villain by centroid distance but
    trips Riddler's discriminator must still be called Riddler - the
    override is deliberate (docs/02: signature features as hard
    discriminators, not just distance inputs)."""
    profiles = build_reference_profiles(con)
    profiles["centroids"]["558-riddler"] = {f: 0.0 for f in CENTROID_FEATURES}
    loud_but_riddler = _feature_row(**{f: 102.0 for f in CENTROID_FEATURES})
    loud_but_riddler["riddle_param_count"] = 5
    predicted, _, confidence = classify_villain(loud_but_riddler, profiles)
    assert predicted == "558-riddler"
    assert confidence == 0.9  # the fixed hard-discriminator confidence, not a distance-based one


# --- technique reconstruction: the six enforced evidence mappings --------


# The six pairs must stay in lockstep with
# assert_high_observability_techniques_leave_evidence (docs/02).
@pytest.mark.parametrize(
    ("features", "techniques"),
    [
        ({}, set()),  # no evidence means no guess, not a fallback prediction
        ({"path_enumeration_runs": 1}, {"active_scan", "account_discovery"}),
        ({"repeated_auth_failure_runs": 1}, {"brute_force"}),
        ({"traversal_pattern_count": 1}, {"exploit_public_app"}),
        ({"injection_pattern_count": 1}, {"exploit_remote_svc"}),
        ({"sensitive_data_access_runs": 1}, {"data_local_system"}),
        (
            {"repeated_auth_failure_runs": 2, "traversal_pattern_count": 1},
            {"brute_force", "exploit_public_app"},
        ),
    ],
)
def test_a_technique_is_predicted_only_from_its_own_evidence(features, techniques):
    predictions = classify_techniques(_feature_row(**features))
    assert {p["technique_id"] for p in predictions} == techniques

"""services.triage.prompt — renders against a small in-memory warehouse (no
live corpus needed), and checks the contract docs/04 specifies: all twelve
slugs present, observability withheld, every attack_id from the seeds, valid
JSON output shape embedded, no Windows-console-mojibake characters. Every
prompt version loads, and v1 still renders exactly as it did when measured.
"""

from pathlib import Path

import duckdb
import pytest

from services.triage.prompt import (
    ARCHETYPES,
    PROMPT_VERSION,
    PROMPTS_DIR,
    build_system_prompt,
    load_signature_notes,
)

VERSIONS = sorted(p.name for p in PROMPTS_DIR.iterdir() if p.is_dir())
SEEDS = Path(__file__).parents[1] / "transform" / "seeds"
V1_SNAPSHOT = Path(__file__).parent / "fixtures" / "system_prompt_v1.txt"


@pytest.fixture
def con():
    connection = duckdb.connect()
    connection.execute("""
        create table dim_villains (
            villain_slug varchar, villain_name varchar, archetype varchar,
            intelligence int, strength int, speed int, durability int, power int, combat int
        )
    """)
    connection.execute("""
        insert into dim_villains values
        ('370-joker', 'Joker', 'chaotic', 100, 10, 12, 60, 43, 70),
        ('558-riddler', 'Riddler', 'cerebral', 100, 10, 12, 14, 10, 14)
    """)
    connection.execute("""
        create table dim_techniques (
            technique_id varchar, attack_id varchar, display_name varchar,
            stage int, detection_signature varchar, observability varchar
        )
    """)
    connection.execute("""
        insert into dim_techniques values
        ('brute_force', 'T1110', 'Credential Brute Force', 2,
         'repeated POST /login with consecutive 401s', 'high')
    """)
    return connection


def test_renders_without_error(con):
    prompt = build_system_prompt(con)
    assert len(prompt) > 1000


def test_observability_is_never_leaked(con):
    """docs/04: inferring which techniques are detectable is part of the
    task - the tier itself must never appear."""
    prompt = build_system_prompt(con)
    assert "observability" not in prompt.lower()
    assert "'high'" not in prompt and '"high"' not in prompt


def test_every_villain_in_the_fixture_appears(con):
    prompt = build_system_prompt(con)
    assert "370-joker" in prompt
    assert "558-riddler" in prompt
    assert "Joker" in prompt
    assert "Riddler" in prompt


def test_every_catalog_technique_appears(con):
    prompt = build_system_prompt(con)
    assert "T1110" in prompt
    assert "repeated POST /login with consecutive 401s" in prompt


def test_output_contract_fields_present(con):
    """The JSON shape from docs/04 must survive the {{ }} escaping intact."""
    prompt = build_system_prompt(con)
    for field in (
        "threat_level",
        "suspected_villain",
        "alternate_suspects",
        "suspected_archetype",
        "confidence",
        "identified_techniques",
        "identified_tactics",
        "reconstructed_stage_reached",
        "reasoning",
        "in_person_intervention_required",
        "recommended_countermeasures",
        "attack_pattern_summary",
    ):
        assert f'"{field}"' in prompt, f"missing output field: {field}"


def test_no_em_dash_mojibake(con):
    """This project's established fix for Windows console mojibake (Phase 3):
    ASCII dashes only."""
    prompt = build_system_prompt(con)
    assert "—" not in prompt


def test_missing_signature_note_raises_rather_than_silently_omitting(con):
    """A roster grown past the signature notes must fail loudly, not prompt the
    model with an incomplete signature set."""
    con.execute(
        "insert into dim_villains values "
        "('999-new-villain', 'New Villain', 'chaotic', 50, 50, 50, 50, 50, 50)"
    )
    with pytest.raises(ValueError, match="999-new-villain"):
        build_system_prompt(con)


def test_archetypes_cover_all_twelve_real_slugs():
    """Sanity check on the static ARCHETYPES table against the real roster
    shape - five archetypes, twelve members, no duplicates."""
    all_slugs = [s for members in ARCHETYPES.values() for s in members]
    assert len(all_slugs) == 12
    assert len(set(all_slugs)) == 12
    assert len(ARCHETYPES) == 5


def test_current_version_is_v2():
    assert PROMPT_VERSION == "v2"
    assert VERSIONS == ["v1", "v2"]


@pytest.fixture
def seeded():
    """The two dimensions the prompt reads, built from the real seeds."""
    connection = duckdb.connect()
    connection.execute(
        "create table dim_villains as select slug as villain_slug, name as villain_name, "
        "archetype, intelligence, strength, speed, durability, power, combat "
        f"from read_csv('{(SEEDS / 'villains.csv').as_posix()}')"
    )
    connection.execute(
        "create table dim_techniques as select * "
        f"from read_csv('{(SEEDS / 'techniques.csv').as_posix()}')"
    )
    return connection


def test_v1_renders_exactly_as_measured(seeded):
    """The fixture was rendered before v1's notes moved out of prompt.py. A
    seed edit changes it too: regenerate only then, never to fit a v1 edit."""
    assert build_system_prompt(seeded, "v1") == V1_SNAPSHOT.read_text(encoding="utf-8")


def test_v2_says_stage_reached_means_attempted(seeded):
    prompt = " ".join(build_system_prompt(seeded, "v2").split())
    assert "that the attacker attempted, whether or not the attempt succeeded" in prompt


@pytest.mark.parametrize("version", VERSIONS)
def test_every_version_renders_all_twelve_real_villains(seeded, version):
    prompt = build_system_prompt(seeded, version)
    for slug, note in load_signature_notes(version).items():
        assert f"(`{slug}`): {note}" in prompt


@pytest.mark.parametrize("version", VERSIONS)
def test_signature_notes_cover_all_twelve_real_villains(version):
    from services.simulator.catalog import load_villains

    real_slugs = set(load_villains())
    assert set(load_signature_notes(version)) == real_slugs

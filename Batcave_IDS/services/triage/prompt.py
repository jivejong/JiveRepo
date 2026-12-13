"""Builds the system prompt from the versioned template plus live catalog data
(docs/04 "Prompt design").

The roster, archetype list, and technique catalog are rendered from the
warehouse (`dim_villains`, `dim_techniques`) rather than baked into the
template as static text, so the prompt can never drift from the seeds it's
supposed to describe - a seed update automatically reaches the prompt on the
next render. The `observability` column is never selected: inferring which
techniques are detectable is part of the task (docs/04).

Signature notes are hand-written prose, kept beside the template in
`prompts/v<N>/signature_notes.json`, because they describe *measured behavior*
- nothing in the warehouse encodes "how a villain's traffic looks" in prose
form, and shouldn't; that's exactly the reconstruction the model is being asked
to do blind.

`PROMPT_VERSION` is recorded on every evaluation row (docs/04) so a reader can
tell which prompt produced which numbers. Bump it and add a new
`prompts/v<N>/` directory rather than editing an earlier one in place once real
numbers have been recorded against it.
"""

from __future__ import annotations

import json
from pathlib import Path

import duckdb

PROMPT_VERSION = "v2"
PROMPTS_DIR = Path(__file__).parent / "prompts"

ARCHETYPES: dict[str, list[str]] = {
    "cerebral": ["riddler", "two-face", "scarecrow", "penguin"],
    "brute": ["bane", "killer-croc"],
    "chaotic": ["joker", "harley-quinn"],
    "stealth": ["catwoman", "poison-ivy"],
    "methodical": ["ras-al-ghul", "mister-freeze"],
}


def load_signature_notes(version: str = PROMPT_VERSION) -> dict[str, str]:
    """Threat-intelligence notes on each villain's OBSERVABLE behavior, not
    character description, keyed by slug."""
    path = PROMPTS_DIR / version / "signature_notes.json"
    return json.loads(path.read_text(encoding="utf-8"))


def _villain_display(slug: str) -> str:
    """658-riddler -> Riddler (drop the numeric id, title-case the name)."""
    return slug.split("-", 1)[1].replace("-", " ").title()


def _render_roster_table(con: duckdb.DuckDBPyConnection) -> str:
    rows = con.sql(
        """
        select villain_slug, villain_name, archetype, intelligence, strength, speed, durability,
               power, combat
        from dim_villains order by villain_slug
        """
    ).fetchall()
    lines = []
    for slug, name, archetype, intel, strength, speed, dur, power, combat in rows:
        lines.append(
            f"| {name} (`{slug}`) | {archetype} | {intel} | {strength} | {speed} | "
            f"{dur} | {power} | {combat} |"
        )
    return "\n".join(lines)


def _render_archetype_list() -> str:
    lines = []
    for archetype, slugs in sorted(ARCHETYPES.items()):
        names = ", ".join(_villain_display(f"x-{s}") for s in slugs)
        lines.append(f"- **{archetype}**: {names}")
    return "\n".join(lines)


def _render_catalog_table(con: duckdb.DuckDBPyConnection) -> str:
    # Deliberately NOT selecting observability - docs/04: inferring which
    # techniques are detectable is part of the task.
    rows = con.sql(
        "select attack_id, display_name, stage, detection_signature "
        "from dim_techniques order by stage, attack_id"
    ).fetchall()
    return "\n".join(
        f"| {attack_id} | {name} | {stage} | {signature} |"
        for attack_id, name, stage, signature in rows
    )


def _render_signature_notes(con: duckdb.DuckDBPyConnection, version: str) -> str:
    notes = load_signature_notes(version)
    slugs = [
        r[0]
        for r in con.sql("select villain_slug from dim_villains order by villain_slug").fetchall()
    ]
    missing = set(slugs) - set(notes)
    if missing:
        raise ValueError(
            f"no signature note for: {sorted(missing)} - the roster grew, the prompt didn't"
        )
    lines = []
    for slug in slugs:
        lines.append(f"**{_villain_display(slug)}** (`{slug}`): {notes[slug]}")
    return "\n\n".join(lines)


def build_system_prompt(con: duckdb.DuckDBPyConnection, version: str = PROMPT_VERSION) -> str:
    """The full system prompt, rendered from one version's template and notes
    plus live catalog data. Raises if the roster has grown past what the notes
    cover, rather than silently prompting with an incomplete roster."""
    template = (PROMPTS_DIR / version / "system_template.md").read_text(encoding="utf-8")
    return template.format(
        roster_table=_render_roster_table(con),
        archetype_list=_render_archetype_list(),
        signature_notes=_render_signature_notes(con, version),
        catalog_table=_render_catalog_table(con),
    )

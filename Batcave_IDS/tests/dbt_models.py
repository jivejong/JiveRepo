"""Runs dbt models' own SQL over small DuckDB tables, with refs swapped for plain
table names. Lets a test check a model without a dbt project or a warehouse."""

from pathlib import Path

import jinja2

TRANSFORM = Path(__file__).resolve().parents[1] / "transform"


def render(path: str, variables: dict | None = None) -> str:
    variables = variables or {}
    template = jinja2.Environment().from_string((TRANSFORM / path).read_text(encoding="utf-8"))
    return template.render(
        ref=lambda name: name,
        source=lambda _source, name: name,
        config=lambda **_: "",
        var=lambda name, default=None: variables.get(name, default),
    )


def build(con, models: tuple[str, ...], **variables) -> None:
    """Builds `models` as tables, in the order given."""
    for model in models:
        sql = render(f"models/marts/{model}.sql", variables)
        con.execute(f"create or replace table {model} as {sql}")

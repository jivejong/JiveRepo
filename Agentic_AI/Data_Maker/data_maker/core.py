import csv
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import TextIO

from .model import Field, ModelService

BATCH_SIZE = 50
MIN_ROWS = 10
MAX_ROWS = 100_000


@dataclass(frozen=True)
class Inputs:
    description: str
    fields: list[Field]
    rows: int


@dataclass(frozen=True)
class RunResult:
    delivered: int


def parse_schema(text: str) -> list[Field]:
    fields = []
    for entry in re.split(r"[,\n]", text):
        if not entry.strip():
            continue
        name, _, field_type = entry.partition(":")
        name, field_type = name.strip(), field_type.strip()
        if not name:
            raise ValueError(f"schema field {entry.strip()!r} has no name")
        if field_type not in TYPE_CHECKS:
            allowed = ", ".join(TYPE_CHECKS)
            raise ValueError(
                f"schema field {name!r} has type {field_type!r}; use one of {allowed}"
            )
        if any(field.name == name for field in fields):
            raise ValueError(f"schema field {name!r} is listed more than once")
        fields.append(Field(name, field_type))
    if not fields:
        raise ValueError("schema has no fields")
    return fields


def load_schema(schema_text: str | None, schema_file: Path | None) -> list[Field]:
    if schema_file is not None:
        try:
            # utf-8-sig drops the byte order mark that Windows tools often write.
            schema_text = schema_file.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as failure:
            message = f"cannot read schema file {schema_file}: {failure}"
            raise ValueError(message) from failure
    if schema_text is None:
        raise ValueError("schema required (--schema or --schema-file)")
    return parse_schema(schema_text)


def parse_row_count(rows_text: str | None) -> int | None:
    try:
        rows = int(rows_text)
    except (TypeError, ValueError):
        return None
    return rows if MIN_ROWS <= rows <= MAX_ROWS else None


def check_inputs(
    description: str | None,
    schema_text: str | None,
    schema_file: Path | None,
    rows_text: str | None,
) -> Inputs | list[str]:
    errors = []
    if not description or not description.strip():
        errors.append("description is missing or empty")
    try:
        fields = load_schema(schema_text, schema_file)
    except ValueError as failure:
        errors.append(str(failure))
    rows = parse_row_count(rows_text)
    if rows is None:
        errors.append(
            f"row count {rows_text or '(missing)'} is not valid; "
            f"allowed range: {MIN_ROWS} to {MAX_ROWS}"
        )
    if errors:
        return errors
    return Inputs(description, fields, rows)


def is_calendar_date(value: str) -> bool:
    # fromisoformat also accepts forms such as 20260101, so pin the shape first.
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value, re.ASCII):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


TYPE_CHECKS = {
    "string": lambda value: True,
    "integer": lambda value: re.fullmatch(r"-?\d+", value, re.ASCII),
    "decimal": lambda value: re.fullmatch(r"-?\d+(\.\d+)?", value, re.ASCII),
    "boolean": lambda value: value.lower() in ("true", "false"),
    "date": is_calendar_date,
}


def passes_schema(row: dict, fields: list[Field]) -> bool:
    if row.keys() != {field.name for field in fields}:
        return False
    return all(
        isinstance(row[field.name], str) and TYPE_CHECKS[field.type](row[field.name])
        for field in fields
    )


def csv_values(row: dict, fields: list[Field]) -> list[str]:
    return [
        row[field.name].lower() if field.type == "boolean" else row[field.name]
        for field in fields
    ]


def run(inputs: Inputs, model: ModelService, out_stream: TextIO) -> RunResult:
    writer = csv.writer(out_stream)
    writer.writerow(field.name for field in inputs.fields)
    delivered = 0
    for batch_start in range(0, inputs.rows, BATCH_SIZE):
        batch_size = min(BATCH_SIZE, inputs.rows - batch_start)
        generated = model.generate(inputs.description, inputs.fields, batch_size)
        accepted = [
            row for row in generated[:batch_size] if passes_schema(row, inputs.fields)
        ]
        writer.writerows(csv_values(row, inputs.fields) for row in accepted)
        delivered += len(accepted)
    return RunResult(delivered)

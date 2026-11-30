import csv
import re
from dataclasses import dataclass
from datetime import date
from typing import TextIO

from .model import Field, ModelService

BATCH_SIZE = 50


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
        name, field_type = entry.split(":")
        fields.append(Field(name.strip(), field_type.strip()))
    return fields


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

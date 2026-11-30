import csv
import re
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import TextIO

from .model import Field, ModelFailure, ModelService, QuotaRefused

BATCH_SIZE = 50
MIN_ROWS = 10
MAX_ROWS = 100_000
FIRST_JUDGED = 100
# R-009: more than this many rejections in the first 100 rows -> percent judged after.
RATE_STEPS = ((49, 100), (40, 80), (30, 60), (20, 40), (10, 20), (-1, 10))


@dataclass(frozen=True)
class Inputs:
    description: str
    fields: list[Field]
    rows: int


@dataclass(frozen=True)
class RunResult:
    delivered: int
    judged: int
    rejected: int
    sample_rate: int
    fail_a: int
    fail_b: int
    fail_c: int
    stopped_by_quota: bool
    model_failure: str | None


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


def schema_valid_parts(
    inputs: Inputs, model: ModelService
) -> Iterator[tuple[int, list[dict], list[dict]]]:
    """Yields the number of a part's first row, the part, and its batch's later rows.

    Rows are the schema-valid ones, numbered from 1. Each batch comes in two parts,
    split after row 100, so no part holds rows from both sides of it. Either part
    may be empty.
    """
    next_number = 1
    for batch_start in range(0, inputs.rows, BATCH_SIZE):
        batch_size = min(BATCH_SIZE, inputs.rows - batch_start)
        generated = model.generate(inputs.description, inputs.fields, batch_size)
        valid = [
            row for row in generated[:batch_size] if passes_schema(row, inputs.fields)
        ]
        head = valid[: max(FIRST_JUDGED + 1 - next_number, 0)]
        tail = valid[len(head) :]
        yield next_number, head, tail
        yield next_number + len(head), tail, []
        next_number += len(valid)


def sample_rate_for(rejections: int) -> int:
    return next(rate for above, rate in RATE_STEPS if rejections > above)


def is_sampled(number: int, rate: int) -> bool:
    after_first = number - FIRST_JUDGED
    # Integer floors keep the rate exact, with no float drift (D-005).
    return after_first <= 0 or (
        after_first * rate // 100 > (after_first - 1) * rate // 100
    )


def judge_sample(
    inputs: Inputs, model: ModelService, rows: list[dict], first_number: int, rate: int
) -> dict[int, list[str] | None]:
    """Maps the position in rows of each sampled row to its verdict."""
    positions = [
        position
        for position in range(len(rows))
        if is_sampled(first_number + position, rate)
    ]
    if not positions:
        return {}
    sampled = [rows[position] for position in positions]
    verdicts = model.judge(inputs.description, inputs.fields, sampled)
    return dict(zip(positions, verdicts))


def judge_part(
    inputs: Inputs,
    model: ModelService,
    rows: list[dict],
    first_number: int,
    rate: int,
    totals: Counter,
) -> list[dict]:
    """Returns the rows of a part to write, adding its verdicts to the totals."""
    verdicts = judge_sample(inputs, model, rows, first_number, rate)
    # Only an empty list passes; no verdict (None) rejects with no failed check.
    rejected = {
        position: failed for position, failed in verdicts.items() if failed != []
    }
    totals["judged"] += len(verdicts)
    totals["rejected"] += len(rejected)
    for failed in rejected.values():
        totals.update(set(failed or ()))
    return [row for position, row in enumerate(rows) if position not in rejected]


def append_rows(writer, rows: list[dict], fields: list[Field], totals: Counter) -> None:
    writer.writerows(csv_values(row, fields) for row in rows)
    totals["delivered"] += len(rows)


def run(inputs: Inputs, model: ModelService, out_stream: TextIO) -> RunResult:
    writer = csv.writer(out_stream)
    writer.writerow(field.name for field in inputs.fields)
    totals = Counter()
    rate = 100
    unwritten = []
    stopped_by_quota = False
    model_failure = None
    try:
        for first_number, rows, later_rows in schema_valid_parts(inputs, model):
            unwritten = rows + later_rows
            # At row 101 the rejections so far are exactly those of rows 1 to 100.
            rate_is_due = (
                first_number == FIRST_JUDGED + 1 and inputs.rows > FIRST_JUDGED
            )
            rate = sample_rate_for(totals["rejected"]) if rate_is_due else rate
            accepted = judge_part(inputs, model, rows, first_number, rate, totals)
            append_rows(writer, accepted, inputs.fields, totals)
            unwritten = later_rows
    except QuotaRefused:
        # R-006: these passed the schema check, so they are kept without a verdict.
        append_rows(writer, unwritten, inputs.fields, totals)
        stopped_by_quota = True
    except ModelFailure as failure:
        model_failure = str(failure)
    return RunResult(
        delivered=totals["delivered"],
        judged=totals["judged"],
        rejected=totals["rejected"],
        sample_rate=rate,
        fail_a=totals["a"],
        fail_b=totals["b"],
        fail_c=totals["c"],
        stopped_by_quota=stopped_by_quota,
        model_failure=model_failure,
    )

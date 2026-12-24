import csv
import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import TextIO

from .model import Field, ModelFailure, ModelService, QuotaRefused

BATCH_SIZE = 50
MIN_ROWS = 10
MAX_ROWS = 100_000
FIRST_JUDGED = 100
# R-009: more than this many rejections in the first 100 rows -> percent judged after.
RATE_STEPS = ((49, 100), (40, 80), (30, 60), (20, 40), (10, 20), (-1, 10))
# Why a repair is not kept.
FAILED_SCHEMA = "its repair failed the schema check"
UNCHANGED = "its repair changed nothing"


@dataclass(frozen=True)
class Inputs:
    description: str
    fields: list[Field]
    rows: int


@dataclass(frozen=True)
class RunResult:
    requested: int
    delivered: int
    judged: int
    rejected: int
    sample_rate: int
    fail_a: int
    fail_b: int
    fail_c: int
    fail_schema: int
    stopped_by_quota: bool
    model_failure: str | None


def validate_fields(entries: Iterable[tuple[str, str]]) -> list[Field]:
    fields = []
    for raw_name, raw_type in entries:
        name, field_type = raw_name.strip(), raw_type.strip()
        if not name:
            raise ValueError(f"schema field {f'{name}:{field_type}'!r} has no name")
        if field_type not in SCHEMA_TYPES:
            allowed = ", ".join(SCHEMA_TYPES)
            raise ValueError(
                f"schema field {name!r} has type {field_type!r}; use one of {allowed}"
            )
        if any(field.name == name for field in fields):
            raise ValueError(f"schema field {name!r} is listed more than once")
        if field_type == "primary_key" and any(
            field.type == "primary_key" for field in fields
        ):
            raise ValueError(
                f"schema field {name!r} cannot be primary_key; "
                "at most one primary_key field is allowed"
            )
        fields.append(Field(name, field_type))
    if not fields:
        raise ValueError("schema has no fields")
    if all(field.type == "primary_key" for field in fields):
        raise ValueError(
            f"schema field {fields[0].name!r} cannot be the only field; "
            "add at least one non-primary_key field"
        )
    return fields


def parse_schema(text: str) -> list[Field]:
    entries = []
    for entry in re.split(r"[,\n]", text):
        if not entry.strip():
            continue
        name, _, field_type = entry.partition(":")
        entries.append((name, field_type))
    return validate_fields(entries)


def load_schema(schema_text: str | None, schema_file: Path | None) -> list[Field]:
    if schema_file is not None:
        try:
            # utf-8-sig drops the byte order mark that Windows tools often write.
            schema_text = schema_file.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as failure:
            message = f"cannot read schema file {schema_file}: {failure}"
            raise ValueError(message) from failure
    return parse_schema(schema_text)


def parse_row_count(rows_text: str | None) -> int | None:
    try:
        rows = int(rows_text)
    except (TypeError, ValueError):
        return None
    return rows if MIN_ROWS <= rows <= MAX_ROWS else None


def check_request(description: str | None, rows_text: str | None) -> list[str]:
    """Checks what every request needs, with or without a schema."""
    errors = []
    if not description or not description.strip():
        errors.append("description is missing or empty")
    if parse_row_count(rows_text) is None:
        errors.append(
            f"row count {rows_text or '(missing)'} is not valid; "
            f"allowed range: {MIN_ROWS} to {MAX_ROWS}"
        )
    return errors


def check_inputs(
    description: str | None,
    schema_text: str | None,
    schema_file: Path | None,
    rows_text: str | None,
    columns: list[tuple[str, str]] | None = None,
) -> Inputs | list[str]:
    errors = check_request(description, rows_text)
    try:
        if columns is not None:
            if all(not name.strip() for name, _ in columns):
                fields = validate_fields([])
            else:
                fields = validate_fields(columns)
        else:
            fields = load_schema(schema_text, schema_file)
    except ValueError as failure:
        errors.append(str(failure))
    if errors:
        return errors
    return Inputs(description, fields, parse_row_count(rows_text))


def is_calendar_date(value: str) -> bool:
    # fromisoformat also accepts forms such as 20260101, so pin the shape first.
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value, re.ASCII):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def is_iso_datetime(value: str) -> bool:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", value, re.ASCII):
        return False
    try:
        datetime.fromisoformat(value)
    except ValueError:
        return False
    return True


TYPE_CHECKS = {
    "string": lambda value: True,
    "integer": lambda value: re.fullmatch(r"-?\d+", value, re.ASCII),
    "decimal": lambda value: re.fullmatch(r"-?\d+(\.\d+)?", value, re.ASCII),
    "boolean": lambda value: value.lower() in ("true", "false"),
    "date": is_calendar_date,
    "datetime": is_iso_datetime,
}
SCHEMA_TYPES = (*TYPE_CHECKS, "primary_key")


def model_fields(fields: list[Field]) -> list[Field]:
    return [field for field in fields if field.type != "primary_key"]


def passes_schema(row: dict, fields: list[Field]) -> bool:
    if row.keys() != {field.name for field in fields}:
        return False
    return all(
        isinstance(row[field.name], str) and TYPE_CHECKS[field.type](row[field.name])
        for field in fields
    )


def csv_values(
    row: dict, fields: list[Field], primary_key: int | None = None
) -> list[str]:
    values = []
    for field in fields:
        if field.type == "primary_key":
            values.append(str(primary_key))
        elif field.type == "boolean":
            values.append(row[field.name].lower())
        else:
            values.append(row[field.name])
    return values


def generate_valid_rows(
    inputs: Inputs, model: ModelService, count: int, totals: Counter
) -> list[dict]:
    """Asks for count rows and returns those that pass the schema check.

    The others are added to the schema failures in totals.
    """
    llm_fields = model_fields(inputs.fields)
    generated = model.generate(inputs.description, llm_fields, count)
    # Rows past the number asked for are discarded unchecked.
    kept = generated[:count]
    valid = [row for row in kept if passes_schema(row, llm_fields)]
    totals["schema"] += len(kept) - len(valid)
    return valid


def first_part(rows: list[dict], first_number: int) -> list[dict]:
    """Returns the leading rows to judge together: none from both sides of row 100."""
    if first_number > FIRST_JUDGED:
        return rows
    return rows[: FIRST_JUDGED + 1 - first_number]


def rate_for_rejections(rejections: int) -> int:
    return next(rate for above, rate in RATE_STEPS if rejections > above)


def rate_after_part(
    next_number: int, row_count: int, rejections: int, rate: int
) -> int:
    """Returns the sample rate that applies from row next_number on."""
    # At row 101 the rejections so far are exactly those of rows 1 to 100.
    if next_number == FIRST_JUDGED + 1 and row_count > FIRST_JUDGED:
        return rate_for_rejections(rejections)
    return rate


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
    verdicts = model.judge(inputs.description, model_fields(inputs.fields), sampled)
    return dict(zip(positions, verdicts))


def is_rejection(verdict: list[str] | None) -> bool:
    # Only an empty list passes; no verdict (None) rejects with no failed check.
    return verdict != []


def tally_verdicts(
    verdicts: dict[int, list[str] | None],
    rejected: dict[int, list[str] | None],
    totals: Counter,
) -> None:
    totals["judged"] += len(verdicts)
    totals["rejected"] += len(rejected)
    for failed in rejected.values():
        totals.update(set(failed or ()))


def judge_part(
    inputs: Inputs,
    model: ModelService,
    rows: list[dict],
    first_number: int,
    rate: int,
    totals: Counter,
) -> tuple[list[dict], list[tuple[dict, list[str]]]]:
    """Returns the rows of a part to write, and those to repair with their failed checks.

    Adds the part's verdicts to the totals.
    """
    verdicts = judge_sample(inputs, model, rows, first_number, rate)
    rejected = {
        position: failed
        for position, failed in verdicts.items()
        if is_rejection(failed)
    }
    tally_verdicts(verdicts, rejected, totals)
    accepted = [row for position, row in enumerate(rows) if position not in rejected]
    # A row with no verdict is dropped: there is no failed check to repair.
    to_repair = [
        (rows[position], failed)
        for position, failed in rejected.items()
        if failed is not None
    ]
    return accepted, to_repair


def judge_next_part(
    inputs: Inputs,
    model: ModelService,
    unwritten: list[dict],
    first_number: int,
    rate: int,
    totals: Counter,
) -> tuple[int, list[dict], list[tuple[dict, list[str]]]]:
    """Judges the first part of the unwritten rows, on new rows if the request fails.

    Returns the size of the part judged, then what judge_part returns for it. A
    failure on the new rows is raised.
    """
    try:
        part = first_part(unwritten, first_number)
        accepted, to_repair = judge_part(
            inputs, model, part, first_number, rate, totals
        )
    except ModelFailure:
        # R-024: replaced in place and only once the new rows exist, so a quota
        # refusal writes whichever rows are unwritten at that moment.
        unwritten[:] = generate_valid_rows(inputs, model, len(unwritten), totals)
        part = first_part(unwritten, first_number)
        accepted, to_repair = judge_part(
            inputs, model, part, first_number, rate, totals
        )
    return len(part), accepted, to_repair


def append_rows(writer, rows: list[dict], fields: list[Field], totals: Counter) -> None:
    start = totals["delivered"] + 1
    writer.writerows(
        csv_values(row, fields, start + offset) for offset, row in enumerate(rows)
    )
    totals["delivered"] += len(rows)


def repair_problem(row: dict, repaired: dict, fields: list[Field]) -> str | None:
    """Says why a repair of row is not kept, or returns None if it is kept."""
    if not passes_schema(repaired, fields):
        return FAILED_SCHEMA
    # R-011: an unchanged repair would write the row in its rejected form.
    if csv_values(repaired, fields) == csv_values(row, fields):
        return UNCHANGED
    return None


def append_repairs(
    writer,
    inputs: Inputs,
    model: ModelService,
    to_repair: list[tuple[dict, list[str]]],
    totals: Counter,
) -> None:
    """Makes one repair attempt on each row and appends the repairs that can be kept."""
    llm_fields = model_fields(inputs.fields)
    for row, failed_checks in to_repair:
        repaired = model.repair(inputs.description, llm_fields, row, failed_checks)
        problem = repair_problem(row, repaired, llm_fields)
        if problem == FAILED_SCHEMA:
            totals["schema"] += 1
        elif problem is None:
            append_rows(writer, [repaired], inputs.fields, totals)


def run_result(
    inputs: Inputs,
    totals: Counter,
    rate: int,
    stopped_by_quota: bool,
    model_failure: str | None,
) -> RunResult:
    return RunResult(
        requested=inputs.rows,
        delivered=totals["delivered"],
        judged=totals["judged"],
        rejected=totals["rejected"],
        sample_rate=rate,
        fail_a=totals["a"],
        fail_b=totals["b"],
        fail_c=totals["c"],
        fail_schema=totals["schema"],
        stopped_by_quota=stopped_by_quota,
        model_failure=model_failure,
    )


def run(inputs: Inputs, model: ModelService, out_stream: TextIO) -> RunResult:
    writer = csv.writer(out_stream)
    writer.writerow(field.name for field in inputs.fields)
    totals = Counter()
    next_number = 1
    rate = 100
    unwritten = []
    stopped_by_quota = False
    model_failure = None
    try:
        for batch_start in range(0, inputs.rows, BATCH_SIZE):
            batch_size = min(BATCH_SIZE, inputs.rows - batch_start)
            unwritten = generate_valid_rows(inputs, model, batch_size, totals)
            while unwritten:
                part_size, accepted, to_repair = judge_next_part(
                    inputs, model, unwritten, next_number, rate, totals
                )
                next_number += part_size
                rate = rate_after_part(
                    next_number, inputs.rows, totals["rejected"], rate
                )
                append_rows(writer, accepted, inputs.fields, totals)
                # Removed before the repairs, so a refused repair writes no
                # rejected row.
                del unwritten[:part_size]
                append_repairs(writer, inputs, model, to_repair, totals)
    except QuotaRefused:
        # R-006: these passed the schema check, so they are kept without a verdict.
        append_rows(writer, unwritten, inputs.fields, totals)
        stopped_by_quota = True
    except ModelFailure as failure:
        model_failure = str(failure)
    return run_result(inputs, totals, rate, stopped_by_quota, model_failure)


def format_report(result: RunResult) -> str:
    return "\n".join(
        [
            f"Rows requested: {result.requested}",
            f"Rows delivered: {result.delivered}",
            f"Schema validation failures: {result.fail_schema}",
            f"Check (a) ranges failures: {result.fail_a}",
            f"Check (b) consistency failures: {result.fail_b}",
            f"Check (c) vocabulary failures: {result.fail_c}",
            f"Rows judged: {result.judged}",
            f"Rows rejected: {result.rejected}",
            f"Sample rate: {result.sample_rate}%",
        ]
    )

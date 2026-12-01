import argparse
import os
import sys
from pathlib import Path

from .core import (
    RunResult,
    check_inputs,
    check_request,
    format_report,
    parse_schema,
    run,
)
from .model import GeminiService, ModelFailure, ModelService, QuotaRefused

QUOTA_REFUSAL = "model service refused the request (rate limit or quota)"


def main(argv: list[str] | None = None, model: ModelService | None = None) -> None:
    parser = argparse.ArgumentParser(prog="data_maker")
    parser.add_argument("--description")
    schema_source = parser.add_mutually_exclusive_group()
    schema_source.add_argument("--schema")
    schema_source.add_argument("--schema-file", type=Path)
    parser.add_argument("--rows")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    if args.schema is None and args.schema_file is None:
        print_suggested_schema(args.description, args.rows, model)
        return
    if args.out is None:
        parser.error("the following arguments are required: --out")
    inputs = check_inputs(args.description, args.schema, args.schema_file, args.rows)
    if isinstance(inputs, list):
        sys.exit("\n".join(error_lines(inputs)))
    if model is None:
        model = connect_model()
    try:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        out_stream = args.out.open("w", newline="", encoding="utf-8")
    except OSError as failure:
        sys.exit(f"error: cannot write to output path {args.out}: {failure.strerror}")
    with out_stream:
        result = run(inputs, model, out_stream)
    report_outcome(result, args.out.with_name(f"{args.out.stem}.report.txt"))


def connect_model() -> GeminiService:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        sys.exit("error: environment variable GEMINI_API_KEY is not set")
    return GeminiService(api_key)


def one_line(text: str) -> str:
    """Joins error text that can span lines, as library errors do, onto one line."""
    return " ".join(text.split())


def error_lines(messages: list[str]) -> list[str]:
    return [f"error: {message}" for message in messages]


def print_suggested_schema(
    description: str | None, rows_text: str | None, model: ModelService | None
) -> None:
    errors = check_request(description, rows_text)
    if errors:
        sys.exit("\n".join(error_lines(errors)))
    if model is None:
        model = connect_model()
    try:
        suggestion = model.suggest_schema(description)
    except QuotaRefused:
        sys.exit(f"error: {QUOTA_REFUSAL}")
    except ModelFailure as failure:
        sys.exit(f"error: {one_line(str(failure))}")
    try:
        fields = parse_schema(suggestion)
    except ValueError as failure:
        sys.exit(f"error: the suggested schema is not usable: {failure}")
    # Printed from the parsed fields, so it is one line that --schema accepts.
    print(", ".join(f"{field.name}:{field.type}" for field in fields))


def report_outcome(result: RunResult, report_path: Path) -> None:
    report = format_report(result)
    print(report)
    if result.stopped_by_quota:
        print(f"stopped: {QUOTA_REFUSAL}")
    if result.model_failure:
        print(f"error: {one_line(result.model_failure)}", file=sys.stderr)
    print(
        f"Judging: {result.judged} judged, {result.rejected} rejected, "
        f"sample rate {result.sample_rate}%"
    )
    try:
        report_path.write_text(report + "\n", encoding="utf-8")
    except OSError as failure:
        sys.exit(f"error: cannot write report file {report_path}: {failure.strerror}")
    if result.stopped_by_quota or result.model_failure:
        sys.exit(1)

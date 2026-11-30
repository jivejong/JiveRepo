import argparse
import os
import sys
from pathlib import Path

from .core import RunResult, check_inputs, format_report, run
from .model import GeminiService, ModelService


def main(argv: list[str] | None = None, model: ModelService | None = None) -> None:
    parser = argparse.ArgumentParser(prog="data_maker")
    parser.add_argument("--description")
    schema_source = parser.add_mutually_exclusive_group()
    schema_source.add_argument("--schema")
    schema_source.add_argument("--schema-file", type=Path)
    parser.add_argument("--rows")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    inputs = check_inputs(args.description, args.schema, args.schema_file, args.rows)
    if isinstance(inputs, list):
        sys.exit("\n".join(f"error: {message}" for message in inputs))
    if model is None:
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            sys.exit("error: environment variable GEMINI_API_KEY is not set")
        model = GeminiService(api_key)
    try:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        out_stream = args.out.open("w", newline="", encoding="utf-8")
    except OSError as failure:
        sys.exit(f"error: cannot write to output path {args.out}: {failure.strerror}")
    with out_stream:
        result = run(inputs, model, out_stream)
    report_outcome(result, args.out.with_name(f"{args.out.stem}.report.txt"))


def report_outcome(result: RunResult, report_path: Path) -> None:
    report = format_report(result)
    print(report)
    if result.stopped_by_quota:
        print("stopped: model service refused the request (rate limit or quota)")
    if result.model_failure:
        # Library error text can span lines; the error stays on one.
        print(f"error: {' '.join(result.model_failure.split())}", file=sys.stderr)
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

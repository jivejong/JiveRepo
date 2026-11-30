import argparse
import os
import sys
from pathlib import Path

from .core import Inputs, parse_schema, run
from .model import GeminiService, ModelService


def main(argv: list[str] | None = None, model: ModelService | None = None) -> None:
    parser = argparse.ArgumentParser(prog="data_maker")
    parser.add_argument("--description", required=True)
    parser.add_argument("--schema", required=True)
    parser.add_argument("--rows", required=True, type=int)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    if model is None:
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            sys.exit("error: environment variable GEMINI_API_KEY is not set")
        model = GeminiService(api_key)
    inputs = Inputs(args.description, parse_schema(args.schema), args.rows)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as out_stream:
        run(inputs, model, out_stream)

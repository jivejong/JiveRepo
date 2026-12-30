import argparse
from dataclasses import dataclass
from pathlib import Path

DEFAULT_IGNORE_DIRS = frozenset({".git", "node_modules", "__pycache__", ".venv", "venv"})


@dataclass(frozen=True)
class RunConfig:
    source: Path
    destination: Path
    ignore_dirs: frozenset[str]
    snippet_chars: int


def parse_args(argv: list[str] | None) -> RunConfig:
    parser = argparse.ArgumentParser(prog="file_cleanup", description="Plan a folder cleanup.")
    parser.add_argument("source", type=Path, help="folder to scan")
    parser.add_argument("destination", type=Path, help="folder that receives sorted files")
    parser.add_argument(
        "--ignore-dir",
        action="append",
        default=[],
        metavar="DIR",
        help="extra folder name to skip (repeatable)",
    )
    parser.add_argument(
        "--snippet-chars",
        type=int,
        default=2000,
        metavar="N",
        help="characters of file text kept for classification (default: %(default)s)",
    )
    args = parser.parse_args(argv)
    if args.snippet_chars < 1:
        parser.error(f"--snippet-chars must be at least 1: {args.snippet_chars}")
    if not args.source.is_dir():
        parser.error(f"source folder does not exist or is not a folder: {args.source}")
    if args.destination.exists() and not args.destination.is_dir():
        parser.error(f"destination is not a folder: {args.destination}")
    return RunConfig(
        source=args.source.resolve(),
        destination=args.destination.resolve(),
        ignore_dirs=DEFAULT_IGNORE_DIRS.union(args.ignore_dir),
        snippet_chars=args.snippet_chars,
    )

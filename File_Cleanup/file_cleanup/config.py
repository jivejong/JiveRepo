import argparse
import os
import tomllib
from dataclasses import dataclass
from pathlib import Path, PureWindowsPath

LOGS_DIR = "_logs"
DEFAULT_IGNORE_DIRS =frozenset({".git", "node_modules", "__pycache__", ".venv", "venv"})
DEFAULT_FOLDERS = (
    "Documents/Finance_Taxes",
    "Documents/Receipts_Invoices",
    "Documents/Medical",
    "Documents/Legal_Contracts",
    "Documents/Manuals_Guides",
    "Documents/Work_Career",
    "Documents/Personal",
    "Media/Photos",
    "Media/Screenshots",
    "Media/Videos_Audio",
    "Software/Installers_Archives",
    "Code_Projects",
    "_Duplicates",
    "_Quarantine",
    "_Review",
)


@dataclass(frozen=True)
class RunConfig:
    source: Path
    destination: Path
    ignore_dirs: frozenset[str]
    snippet_chars: int
    folders: tuple[str, ...]
    confidence_threshold: float
    ollama_url: str
    text_model: str
    vision_model: str
    tier2_mode: str
    min_chars: int
    apply: bool


@dataclass(frozen=True)
class UndoConfig:
    log_path: Path
    run_id: str | None


def parse_args(argv: list[str] | None) -> RunConfig | UndoConfig:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.undo is not None:
        if args.source is not None or args.apply:
            parser.error("--undo takes no source, destination or --apply")
        return UndoConfig(log_path=args.undo, run_id=args.run_id)
    if args.run_id is not None:
        parser.error("--run-id is only used with --undo")
    if args.destination is None:
        parser.error("source and destination folders are required")
    if not 0.0 <= args.confidence_threshold <= 1.0:
        parser.error(f"--confidence-threshold must be from 0 to 1: {args.confidence_threshold}")
    try:
        folders = load_folders(args.taxonomy)
    except (OSError, ValueError) as error:
        parser.error(f"taxonomy {args.taxonomy}: {error}")
    if args.snippet_chars < 1:
        parser.error(f"--snippet-chars must be at least 1: {args.snippet_chars}")
    if args.min_chars < 1:
        parser.error(f"--min-chars must be at least 1: {args.min_chars}")
    if not args.source.is_dir():
        parser.error(f"source folder does not exist or is not a folder: {args.source}")
    if args.destination.exists() and not args.destination.is_dir():
        parser.error(f"destination is not a folder: {args.destination}")
    return RunConfig(
        source=args.source.resolve(),
        destination=args.destination.resolve(),
        ignore_dirs=DEFAULT_IGNORE_DIRS.union(args.ignore_dir),
        snippet_chars=args.snippet_chars,
        folders=folders,
        confidence_threshold=args.confidence_threshold,
        ollama_url=args.ollama_url,
        text_model=args.text_model,
        vision_model=args.vision_model,
        tier2_mode=args.tier2_mode,
        min_chars=args.min_chars,
        apply=args.apply,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="file_cleanup", description="Plan a folder cleanup.")
    add_run_options(parser)
    add_classification_options(parser)
    add_tier2_options(parser)
    return parser


def add_run_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("source",type=Path, nargs="?", help="folder to scan")
    parser.add_argument(
        "destination", type=Path, nargs="?", help="folder that receives sorted files"
    )
    parser.add_argument(
        "--apply", action="store_true", help="move the files (default: dry run, moves nothing)"
    )
    parser.add_argument("--undo", type=Path, metavar="LOG", help="reverse the moves in an undo log")
    parser.add_argument("--run-id", metavar="ID", help="run to undo (default: the latest)")
    parser.add_argument(
        "--ignore-dir",
        action="append",
        default=[],
        metavar="DIR",
        help="extra folder name to skip (repeatable)",
    )


def add_classification_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--snippet-chars",
        type=int,
        default=2000,
        metavar="N",
        help="characters of file text kept for classification (default: %(default)s)",
    )
    parser.add_argument(
        "--taxonomy", type=Path, metavar="FILE", help="TOML file with folders = [...]"
    )
    parser.add_argument(
        "--confidence-threshold",
        type=float,
        default=0.7,
        metavar="X",
        help="send decisions below this confidence to _Review (default: %(default)s)",
    )
    parser.add_argument(
        "--ollama-url",
        default=os.environ.get("CLEANUP_OLLAMA_URL", "http://localhost:11434/v1"),
        help="default: %(default)s",
    )
    parser.add_argument(
        "--text-model",
        default=os.environ.get("CLEANUP_TEXT_MODEL", "gemma4:12b"),
        help="default: %(default)s",
    )
    parser.add_argument(
        "--vision-model",
        default=os.environ.get("CLEANUP_VISION_MODEL", "gemma4:12b"),
        help="default: %(default)s",
    )


def add_tier2_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--tier2-mode",
        choices=("vision", "ocr"),
        default="vision",
        help="how images and scanned PDFs are read (default: %(default)s)",
    )
    parser.add_argument(
        "--min-chars",
        type=int,
        default=50,
        metavar="N",
        help="PDF text shorter than this counts as a scan (default: %(default)s)",
    )


def load_folders(taxonomy: Path | None) -> tuple[str, ...]:
    folders = DEFAULT_FOLDERS
    if taxonomy is not None:
        with taxonomy.open("rb") as file:
            folders = tomllib.load(file).get("folders")
        if not isinstance(folders, list) or not folders:
            raise ValueError("folders must be a non-empty list")
        for folder in folders:
            if not is_relative_folder(folder):
                raise ValueError(f"not a folder inside the destination: {folder!r}")
    # Only the hash check may fill _Duplicates; the two system folders are always allowed.
    allowed = dict.fromkeys([*folders, "_Review", "_Quarantine"])
    return tuple(folder for folder in allowed if folder != "_Duplicates")


def is_relative_folder(folder: object) -> bool:
    if not isinstance(folder, str) or not folder.strip():
        return False
    path = PureWindowsPath(folder)
    return not path.anchor and ".." not in path.parts

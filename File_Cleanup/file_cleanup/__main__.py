import sqlite3
import sys
from datetime import datetime, timezone

import httpx

from file_cleanup.cache import add_missing_hashes, restore_cached, save_records
from file_cleanup.classifier import REQUEST_TIMEOUT_SECONDS, classify_records
from file_cleanup.config import parse_args
from file_cleanup.deduper import find_size_collisions, partition_duplicates
from file_cleanup.extractor import add_snippets
from file_cleanup.planner import build_plan, write_plan
from file_cleanup.scanner import scan


def main(argv: list[str] | None = None) -> int:
    config = parse_args(argv)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    manifest = config.destination / "_logs" / "manifest.sqlite"
    try:
        records = restore_cached(manifest, scan(config))
        records = add_missing_hashes(records, find_size_collisions(records))
        records = add_snippets(records, config.snippet_chars, config.min_chars)
        save_records(manifest, records)
        kept, duplicates = partition_duplicates(records)
        with httpx.Client(timeout=REQUEST_TIMEOUT_SECONDS) as client:
            kept, decisions = classify_records(manifest, kept, config, client)
        save_records(manifest, kept)
        inspected = {record.src_path: record for record in kept}
        records = tuple(inspected.get(record.src_path, record) for record in records)
        decisions |= {record.src_path: decision for record, decision in duplicates}
        plan_path = write_plan(build_plan(records, decisions), config.destination, run_id)
    except httpx.HTTPStatusError as error:
        # The body says why, for example that the model is not installed.
        print(f"error: {error}: {error.response.text.strip()}", file=sys.stderr)
        return 1
    except httpx.HTTPError as error:
        print(f"error: Ollama at {config.ollama_url}: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    except sqlite3.Error as error:
        print(f"error: manifest {manifest}: {error}", file=sys.stderr)
        return 1
    print(f"dry run: {len(records)} files listed in {plan_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

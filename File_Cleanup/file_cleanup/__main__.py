import sys
from datetime import datetime, timezone

from file_cleanup.config import parse_args
from file_cleanup.planner import build_plan, write_plan
from file_cleanup.scanner import scan


def main(argv: list[str] | None = None) -> int:
    config = parse_args(argv)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    try:
        records = scan(config)
        plan_path = write_plan(build_plan(records), config.destination, run_id)
    except OSError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"dry run: {len(records)} files listed in {plan_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

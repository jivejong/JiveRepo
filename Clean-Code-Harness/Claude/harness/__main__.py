import sys
from pathlib import Path

# Lets `python <path>/harness` find the package, as well as `python -m harness` (D-001).
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from harness import cli  # noqa: E402

sys.exit(cli.main())

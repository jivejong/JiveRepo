"""Shared KEY=VALUE env-file parser (stdlib only)."""
from pathlib import Path


def parse_env_file(path, allowed_keys, *, error_cls, forbidden=None, allow_duplicates=False,
                   include_filename=True, unknown_message=None):
    """Parse KEY=VALUE lines with # comments and optional matching quotes; messages never include values."""
    path = Path(path)
    values = {}
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        prefix = f"{path.name} line {number}" if include_filename else f"line {number}"
        if "=" not in line:
            raise error_cls(f"{prefix}: expected KEY=VALUE")
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if forbidden and key in forbidden:
            raise error_cls(f"{prefix}: {forbidden[key]}")
        if key not in allowed_keys:
            msg = unknown_message.format(key=key) if unknown_message else (
                f"{key} is not allowed; this file holds only " + ", ".join(allowed_keys))
            raise error_cls(f"{prefix}: {msg}")
        if not allow_duplicates and key in values:
            raise error_cls(f"{prefix}: {key} is set twice")
        values[key] = value
    return values

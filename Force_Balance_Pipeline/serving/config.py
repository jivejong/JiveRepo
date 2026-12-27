"""Serving configuration: the .env.serving loader, the Postgres connection and the prod tables the puller reads.

Implements doc 05 "Serving (Phase 7)". .env.serving has its own loader because agent.config.load_env rejects any key outside the
agent's list. Messages name a key, never a value. The source table names are checked at import with the agent's own pattern.
"""
import sys
from pathlib import Path

from agent.config import TABLE_NAME

ROOT = Path(__file__).resolve().parents[1]
_BRIDGE_DIR = str(ROOT / "ingest" / "bridge")
if _BRIDGE_DIR not in sys.path:
    sys.path.insert(0, _BRIDGE_DIR)

from envfile import parse_env_file  # noqa: E402
DEFAULT_ENV_FILE = ROOT / ".env.serving"                 # gitignored

SERVING_ENV_KEYS = ("DATABRICKS_HOST", "DATABRICKS_TOKEN", "DATABRICKS_WAREHOUSE_ID", "POSTGRES_PASSWORD", "SERVING_PING_S5_URL")

PG = {"host": "127.0.0.1", "port": 5433, "user": "force_serving", "dbname": "force_serving"}

SOURCES = {
    "sector_reading": "force.gold.gold_sector_reading",
    "sector_baseline": "force.gold.gold_sector_baseline",
    "disturbance": "force.gold.gold_disturbance",
    "deployment": "force.gold.deployment",
    "dim_sector": "force.gold.dim_sector",
    "dim_jedi": "force.gold.dim_jedi",
    "dim_starship": "force.gold.dim_starship",
    "probe_reading": "force.silver.silver_probe_reading",
    "rejects": "force.silver.silver_rejects",
    "source_health": "force.silver.silver_source_health",
}


class ConfigError(Exception):
    """A configuration problem. Messages name a key or a file line, never a value."""


def validate_source_name(name):
    """The name if it is catalog.schema.table in lowercase (the agent's pattern), else ConfigError."""
    if not isinstance(name, str) or not TABLE_NAME.match(name):
        raise ConfigError("a source table name is not catalog.schema.table in lowercase")
    return name


for _name in SOURCES.values():
    validate_source_name(_name)


def load_env(path=DEFAULT_ENV_FILE, required=("POSTGRES_PASSWORD",)):
    """KEY=VALUE lines; blank lines and lines starting with # are skipped. An unknown key or a missing required key raises
    ConfigError naming the key only."""
    values = parse_env_file(path, SERVING_ENV_KEYS, error_cls=ConfigError, allow_duplicates=True,
                            include_filename=False, unknown_message="{key} is not an allowed key")
    for key in required:
        if not values.get(key):
            raise ConfigError(f"{key} is missing or empty")
    return values


def connect(env, database=None):
    """A psycopg connection to the local serving Postgres; `database` overrides the database name."""
    import psycopg
    return psycopg.connect(host=PG["host"], port=PG["port"], user=PG["user"], dbname=database or PG["dbname"],
                           password=env["POSTGRES_PASSWORD"])

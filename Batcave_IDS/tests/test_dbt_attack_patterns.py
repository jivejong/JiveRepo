"""The traversal / injection matchers, checked against the payloads the
simulator actually emits.

This is the guard against the specific failure mode docs/02 flags for these two
features: a matcher that quietly matches nothing. The feature then computes zero
forever, and `assert_high_observability_techniques_leave_evidence` fails much
later for a reason nobody connects back to a regex.

The payloads are IMPORTED from services/simulator/traffic.py rather than copied,
so changing a simulator payload without updating the matcher fails here — at the
seam, immediately — instead of surfacing as an unexplained zero in a mart.
"""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import urlsplit

import duckdb
import pytest

from services.simulator.traffic import _REQUEST_SPECS

MACROS = Path(__file__).resolve().parent.parent / "transform" / "macros" / "attack_patterns.sql"

# Which catalog techniques are supposed to leave which kind of evidence.
# Mirrors the technique -> evidence mapping the dbt test uses (docs/02).
TRAVERSAL_TECHNIQUES = {"exploit_public_app"}
INJECTION_TECHNIQUES = {"exploit_remote_svc"}


def _render(macro_name: str) -> str:
    source = MACROS.read_text(encoding="utf-8")
    match = re.search(
        rf"{{%-?\s*macro\s+{macro_name}\(.*?-?%}}(.*?){{%-?\s*endmacro\s*-?%}}",
        source,
        re.DOTALL,
    )
    assert match, f"macro {macro_name} not found"
    body = re.sub(r"{#.*?#}", "", match.group(1), flags=re.DOTALL)
    # Inline the _haystack() helper the two matchers share.
    if macro_name != "_haystack":
        body = body.replace("{{ _haystack() }}", f"({_render('_haystack')})")
    return body.strip()


@pytest.fixture(scope="module")
def con():
    connection = duckdb.connect()
    connection.execute("SET TimeZone = 'UTC'")
    return connection


def _matches(con, macro: str, path: str, query: str | None, body: str | None) -> bool:
    expr = _render(macro)

    def lit(v):
        return "null" if v is None else "'" + v.replace("'", "''") + "'"

    sql = (
        f"select {expr} from (select {lit(path)}::varchar as path, "
        f"{lit(query)}::varchar as query_string, {lit(body)}::varchar as request_body)"
    )
    return con.sql(sql).fetchone()[0]


def _split(spec_path: str) -> tuple[str, str | None]:
    """Split a traffic.py spec the way the honeypot stores it: `path` and the
    RAW percent-encoded `query_string` (request.url.query)."""
    parts = urlsplit(spec_path)
    return parts.path, parts.query or None


@pytest.mark.parametrize(
    ("path", "query", "body", "expected"),
    [
        ("/cave/archives/case-0001", "file=../../etc/passwd", None, "traversal"),
        # query_string is stored raw from request.url.query, so %20 and not a space.
        ("/cave/vehicle-bay/status", "cmd=;cat%20/etc/shadow", None, "injection"),
        ("/upload", None, '{"f": "../../etc/passwd"}', "traversal"),
        ("/upload", None, '{"c": "; cat /etc/shadow"}', "injection"),
        ("/login", None, "x" * 200, None),
        # Riddler's signature adds a riddle= param to ordinary paths.
        ("/api/v1/status", "riddle=what-walks-on-four-legs", None, None),
    ],
)
def test_a_payload_matches_only_its_own_matcher(con, path, query, body, expected):
    """Traversal and injection map to two different techniques, so a payload
    that is one must not register as the other."""
    assert _matches(con, "is_traversal_pattern", path, query, body) == (expected == "traversal")
    assert _matches(con, "is_injection_pattern", path, query, body) == (expected == "injection")


def test_every_benign_catalog_path_is_clean(con):
    """Sweep the whole catalog: only the two exploit techniques should match."""
    exploits = TRAVERSAL_TECHNIQUES | INJECTION_TECHNIQUES
    assert all(_REQUEST_SPECS.get(t) for t in exploits), "a mapped technique sends nothing"
    for technique_id, specs in _REQUEST_SPECS.items():
        expected_traversal = technique_id in TRAVERSAL_TECHNIQUES
        expected_injection = technique_id in INJECTION_TECHNIQUES
        for _method, spec_path in specs:
            path, query = _split(spec_path)
            assert _matches(con, "is_traversal_pattern", path, query, None) == expected_traversal, (
                f"traversal matcher disagrees on {technique_id} ({spec_path})"
            )
            assert _matches(con, "is_injection_pattern", path, query, None) == expected_injection, (
                f"injection matcher disagrees on {technique_id} ({spec_path})"
            )

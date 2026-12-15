# Trim baseline: Batcave_IDS

Date: 2026-12-14
Commit: 88d2ffd (branch trim/2026-12-14, before any edit)
SPEC version: 1.0
Tier: T2

## Suite

The steps in `.github/workflows/batcave-ids.yml`, run on a fresh copy of the tracked files with the
committed sample partition only. The local `data/` warehouse was not used.

| Step | Result |
|---|---|
| pytest | 403 passed, 0 failed, 0 skipped, 10 warnings |
| dbt build | PASS=98, WARN=0, ERROR=0, SKIP=0 (4 seeds, 35 table models, 59 data tests) |
| ruff check, ruff format --check | clean |
| sqlfluff lint models | clean |

Runtime: about 51 s (pytest 18, sqlfluff 14, dbt compile 8, dbt build 8, the rest 3).

Coverage: not measured; no coverage tool is installed.

## Size

Line counts are `wc -l` over tracked files, counted as docs/trim/TRIM-REPORT.md counts them.

| Measure | Value |
|---|---|
| Source lines | 12520 (Python 8867, console SPA 1093, dbt models and macros 2560) |
| Test lines | 6362 (Python 5755, dbt SQL 607) |
| Test-to-implementation ratio | 50.8% |
| Files | 218 |
| Dependencies | 15 runtime, 5 dev (pyproject.toml) |

## Depth

Deepest call chain found by hand, six project functions, crossing a thread at `start_finale`:
console attempt endpoint → `SessionRegistry.start_finale` → `run_finale_pipeline` →
`triage_console_session` → `triage_session` → `llm._call` → Gemini `generate_content`.

Deepest inheritance: two levels (`AttemptEvent` → `EventEnvelope` → `BaseModel`).

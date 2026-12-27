# Trim Baseline: Force_Balance_Pipeline

Date: 2026-12-26
Branch: `trim/2026-12-26`
Git HEAD: `7fd9ec5556ba1d4e520b4c8f2daf8e9de924c1ef`
Report Repo HEAD: `7a271c8892f57d42586f4abbf3763734905b4996`
Tier: `T2` (`SPEC.md` v1.0, `existing`)

## Test suite baseline

| Suite | Command / Scope | Passed | Failed | Skipped | Runtime (s) |
| --- | --- | ---: | ---: | ---: | ---: |
| `test-agent` | `edge\.venv\Scripts\python.exe -m unittest discover -s agent/tests` | 585 | 0 | 0 | 1.99 |
| `test-edge` | `edge\.venv\Scripts\python.exe -m unittest discover -s edge/tests` | 552 | 0 | 1 | 212.72 |
| `test-ingest` | `edge\.venv\Scripts\python.exe -m unittest discover -s ingest/tests` | 401 | 0 | 0 | 21.90 |
| `test-intake` | `edge\.venv\Scripts\python.exe -m unittest discover -s intake/tests` | 384 | 0 | 0 | 7.18 |
| `test-scripts` | `edge\.venv\Scripts\python.exe -m unittest discover -s scripts/tests` | 23 | 0 | 0 | 1.68 |
| `test-serving` | `serving\.venv\Scripts\python.exe -m unittest discover -s serving/tests` (local Postgres `127.0.0.1:5433`) | 234 | 0 | 0 | 76.74 (77.25 wall) |
| `test-node` | `node --test intake/web/tests/*.test.js` | 205 | 0 | 0 | 0.25 |
| `test-dashboard` | `dashboard`: `npm test` (`node --test tests/*.test.js`) | 49 | 0 | 0 | 0.16 (1.34 combined JS wall) |
| `pester` | `Invoke-Pester infra/desktop/register-{agent,bridge,serve}-task.Tests.ps1` (Pester 3.4.0) | 72 | 0 | 0 | 3.76 (4.67 wall) |
| `check-dbt` | `dbt parse` + `scripts/check_dbt_manifest.py` (`12 models, 5 seeds, 121 tests, 81 unit_tests, 2 sources`) | pass | 0 | 0 | 18.61 |
| **Total** | **2,505 unit/Pester tests + `check-dbt` manifest check** | **2,505** | **0** | **1** | **349.53s** (5m 49.5s sequential wall-clock) |

- Single skipped test: `edge/tests/test_no_sensitive_addresses.py:MachineIdGuardTests` (external `sensitive-strings.txt` not present).

## Coverage

- **Not measured:** `coverage.py` is not installed in `edge/.venv` or `serving/.venv`, and no JS coverage tool is configured in `dashboard/package.json` or `intake/web/package.json`.

## Codebase size and test ratio

| Measure | Baseline |
| --- | ---: |
| Source lines | 21,775 (`163` source files) |
| Test lines | 30,137 (`140` test files) |
| Test-to-implementation ratio | 138.4% (`30,137 / 21,775`) |
| Tracked files (`Force_Balance_Pipeline/` at `7fd9ec55`) | 424 (`163` source, `140` test, `121` other: docs, configs, seeds, fixtures, workflows) |

**Measurement rule** (reuse identically for Phase 3 and close-out):

- Enumerate `git ls-files .` inside `Force_Balance_Pipeline/`, excluding `docs/`.
- Count files with extensions `.py`, `.js`, `.jsx`, `.sql`, `.ps1`, `.sh`, plus `warehouse/dbt/models/**` files matching `*unit_tests*.yml`.
- Classify as test if the path contains a `tests` or `fixtures` directory segment, ends with `.tests.ps1` or `.test.js`, has a basename starting with `test_`, or has a basename containing `unit_tests`.

## Direct dependencies

**Total declared direct dependencies:** `9` (`7` runtime, `2` dev)

| Manifest | Runtime | Dev | Packages |
| --- | ---: | ---: | --- |
| `edge/requirements.txt` | 1 | 0 | `paho-mqtt==2.1.0` |
| `serving/requirements.txt` | 1 | 0 | `psycopg[binary]==3.3.6` |
| `warehouse/dbt/requirements.txt` | 2 | 0 | `dbt-databricks==1.9.*`, `dbt-core==1.10.13` |
| `dashboard/package.json` | 3 | 2 | runtime: `react`, `react-dom`, `recharts`; dev: `@vitejs/plugin-react`, `vite` |
| `intake/web/package.json` | 0 | 0 | — |

## Deepest inheritance and call chains (production Python)

- **Deepest inheritance chain:** depth `3`
  - `serving/statements.py`: `StatementCap -> StatementError -> Exception`
  - `serving/statements.py`: `SchemaMismatch -> StatementError -> Exception`
  - `serving/statements.py`: `NotReadOnly -> StatementError -> Exception`
  - `agent/gemini.py`: `GeminiTransient -> GeminiUnavailable -> Exception`
  - `agent/gemini.py`: `GeminiPermanent -> GeminiUnavailable -> Exception`
- **Deepest intra-module call chain:** depth `6`
  - `scripts/enrich_planets.py`: `main -> promote -> evaluate -> enforce_sigma_rows -> passthrough -> numeric_or_blank`
  - `scripts/check_platform.py`: `cmd_q3 -> run_dbt_task -> collect_dbt_lines -> cli_json -> cli -> cli_path`
  - `intake/e2e_report.py`: `main -> run_all -> scenario_negative -> set_acl -> wait_port -> _can_connect`

# Close-out: Quadrant Subspace Ledger

Date: 2026-12-05
SPEC version: 0.3
Tier: T1

## Baseline vs final

| Measure | Baseline (`1009e6f`) | Final (`83e3433`) |
| --- | --- | --- |
| Tests passed | 692 (`11` `--check-infra` + `681` `--all-factions --borg`) | 664 (`11` `--check-infra` + `653` `--all-factions --borg`) |
| Tests failed | 0 | 0 |
| Tests skipped | 0 | 0 |
| Suite runtime | 204.07s (`7.35s` + `196.72s`) | 189.33s (`16.86s` + `172.47s`) |
| Coverage | N/A (black-box polyglot HTTP harness; no coverage tool configured) | N/A (black-box polyglot HTTP harness; no coverage tool configured) |
| Source lines | 6898 (56 files) | 6658 (55 files; `-240`) |
| Test lines | 1081 (5 files) | 1050 (5 files; `-31`) |
| Test-to-implementation ratio | 15.7% | 15.8% |
| File count | 101 tracked files | 100 tracked files (`+1` `BASELINE.md`, `-2` `spike/`) |
| Dependency count | 32 direct entries (29 runtime, 3 dev; 30 unique) | 31 direct entries (28 runtime, 3 dev; 30 unique) |
| Deepest inheritance chain | 3 (`ferengi/models.py`) | 3 (`ferengi/models.py`) |
| Deepest call chain | 5 (`ferengi/`, `vulcan/`) | 5 (`ferengi/`, `vulcan/`) |

## Requirement coverage

| R-ID | Priority | Verified by | Result |
| --- | --- | --- | --- |
| R-001 | must | `harness/verify.py:check_postgres`, `harness/faction_suite.py:r001_create` (all 6 factions) | pass |
| R-002 | must | `harness/faction_suite.py:r002_read`, `r014_health` (all 6 factions) | pass |
| R-003 | must | `harness/faction_suite.py:r003_update` (all 6 factions) | pass |
| R-004 | must | `harness/faction_suite.py:r004_delete` (all 6 factions) | pass |
| R-005 | must | `harness/verify.py:check_postgres`, `harness/faction_suite.py:r005_idempotency` (all 6 factions) | pass |
| R-006 | must | `harness/verify.py:check_postgres`, `harness/faction_suite.py:r006_audit` (all 6 factions) | pass |
| R-007 | must | `harness/faction_suite.py:r007_simulated_create` (all 6 factions) | pass |
| R-008 | must | `harness/faction_suite.py:r008_simulated_escalation` (all 6 factions) | pass |
| R-009 | must | `harness/faction_suite.py:r009_trace` (all 6 factions) | pass |
| R-010 | must | `harness/faction_suite.py:r010_tokens` (all 6 factions) | pass |
| R-011 | must | `harness/verify.py:check_postgres`, `check_bigquery`, `harness/borg_suite.py:check_first_assimilation`, `check_incremental_update`, `check_delete_propagation`, `check_recreated_identifier` | pass |
| R-012 | must | `harness/verify.py:check_bigquery`, `harness/borg_suite.py:check_empty_dashboard`, `check_aggregates` | pass |
| R-013 | must | `harness/borg_suite.py:check_console`, `check_readable_problems` | pass |
| R-014 | must | `harness/verify.py:check_postgres`, `harness/faction_suite.py:r014_health` (all 6 factions) | pass |
| R-015 | should | Not required in automated suite at Tier T1 (`TT-001` dropped `r015_diagnostics`); verified during build in `L-021`, `L-028`, `L-035`, `L-039`, `L-043`, `L-048`, `L-060` | n/a at T1 (verified at build) |

## Trim results

| ID | Result | Commit / Reason |
| --- | --- | --- |
| T-001 | applied | `f31ec69` (`L-063`) |
| T-002 | applied | `bd6984a` (`L-067`) |
| T-003 | applied | `a509e1e` (`L-068`) |
| T-004 | applied | `2516ade` (`L-064`) |
| T-005 | applied | `8f8bca0` (`L-065`) |
| T-006 | applied | `3232783` (`L-066`) |
| TT-001 | applied | `0a0ec4d` (`L-069`) |
| TT-002 | applied | `5007618` (`L-070`) |

## Not touched, and why

- **Unapplied findings:** None (all 8 findings in `docs/trim/TRIM-REPORT.md` were applied).
- **UNKNOWN items:** None.
- **Untraced / skipped code not flagged:** Generated `sqlc` package `klingon/db/*.go` (308 lines, skipped per review `<input>` as generated code); `federation/Database.cs` and `ferengi/main.py:64-70` (evidenced by user-approved `L-057`, listed as a promotion candidate rather than deleted).

## Open items

- **Open `PROPOSAL` entries:** `L-027` (covered in practice by `L-057`, status still `open`), `L-042` (high-precision fractions in Romulan telemetry), `L-046` (NUL/surrogate text handling in the four earlier services), `L-053` (cross-faction JSON nesting limit), `L-071` (`harness/faction_suite.py:1` docstring still says 12 groups), `L-072` (unused loop variable `profile` at `harness/borg_suite.py:155`).
- **Promotion candidates (4):** Postgres restart recovery on non-health routes (`L-057`), Klingon caller-supplied `KLG-{uuid}` IDs and `409` duplicate conflict (`D-009`), uniform NUL/surrogate text rejection (`D-011`), and canonical severity mapping / four-key dashboard contract (`D-012`).
- **Remaining doc drift (5; `README.md` resolved at close-out):** `docs/KICKOFF/PLAN.md:82` (3 vs 4 dashboard keys), `docs/KICKOFF/PLAN.md:14, 92` (containerized done-check env vars and `--wait`), `docs/KICKOFF/DESIGN.md:1` and `PLAN.md:1` headers (`SPEC version: 0.1` vs `0.3`), `SPEC.md:178` resolved open question, and `SPEC.md:137` (`DC-01` "three mutable domain attributes" vs Ferengi's four).
- **Unanswered questions:** None.

## Gate report

<gate_report stage="close_out" date="2026-12-05">
  <check n="1" result="pass">Full suite is green at HEAD 83e3433: --check-infra 11 ok and --all-factions --borg 653 ok (664 passed, 0 failed, 0 skipped).</check>
  <check n="2" result="pass">All 14 Must requirements (R-001–R-014) pass automated black-box verification at T1 depth; should requirement R-015 is not required at T1 and was verified at build time.</check>
  <check n="3" result="pass">Baseline (1009e6f) and final (83e3433) measures were computed with the identical file classification and line-counting script.</check>
  <check n="4" result="pass">All 8 findings (T-001–T-006, TT-001–TT-002) are applied and each has a corresponding CHANGE entry (L-063–L-070).</check>
  <check n="5" result="pass">Zero unapplied code findings remain; Not touched, and why records that none were skipped and explains generated/evidenced exclusions.</check>
  <check n="6" result="pass">No past entry in docs/ENGINEERING_LOG.md was edited or deleted; all trim and close entries were appended.</check>
  <check n="7" result="pass">README.md was updated from the verified codebase at HEAD with all T1 sections and documents no non_goals, later items, or speculative features.</check>
  <summary>Closed out Quadrant Subspace Ledger (SPEC v0.3, Tier T1) with 8 of 8 trim findings applied (240 source lines, 1 manifest line, and 31 test lines removed; 6,658 source lines, 1,050 test lines, 15.8% ratio) and 664 of 664 automated checks passing at HEAD 83e3433. Updated README.md for the verified system and left 6 open proposals, 4 promotion candidates, and 5 minor internal doc-drift notes recorded in docs/CLOSE-OUT.md.</summary>
</gate_report>

Repo HEAD: a08e485481669df225678f435c795257407aeb06
Scope: full
Tier: T1 (SPEC.md and AGENTS.md)
SPEC version: 0.3
Log: present
Lines: source 6898, tests 1081, ratio 15.7%

## 1. Summary

- **Tier used:** T1 (`SPEC.md` v0.3, `AGENTS.md`), with declared `SPEC.md` deviation covering `R-010` token accounting/ceiling and `R-015` as `should`.
- **Static analysis tools (TR2):** `vulture`, `knip`, `ts-prune`, and `depcheck` are not installed; none were installed. Evidence uses `Select-String` reference searches and Python AST inspection.
- **Line counts:** 6,898 source lines across 56 handwritten source/SQL/console/spike files (excluding 308 generated lines in `klingon/db/*.go`, lockfiles, manifests, Dockerfiles, Compose, Gradle wrapper, and docs); 1,081 test lines across 5 files in `harness/` (15.7% ratio, under the 35% B12 cap).
- **Code classifications:** REQUIRED: 67 units/files; EVIDENCED: 2 units (`federation/Database.cs`, `ferengi/main.py:64-70` per `L-057`); SUSPECT: 6 findings (`T-001`–`T-006`); UNKNOWN: 0.
- **Test classifications:** ACCEPTANCE: 19 checks/groups; EVIDENCED: 1 (`harness/faction_suite.py:605-609` per `L-057`); Tier-depth findings (`REDUNDANT` / T1): 2 (`TT-001`–`TT-002`); ORPHAN: 0; COUPLED: 0; UNCLEAR: 0.
- **Clarity findings (CL1–CL6):** 0.
- **Estimated lines removable:** 263 lines total (236 source/spike lines across `T-001`–`T-006`; 27 test lines across `TT-001`–`TT-002`).

## 2. Code findings

### T-001 Completed pre-build spike left in repository

Location: spike/preflight.py:1-186, spike/requirements.txt:1
What: The standalone SP-00 pre-flight script and its 1-line `requirements.txt` (identical to root `requirements.txt`) remain in the repository after the spike concluded.
Rule: B1, B7
Why suspect: `SPEC.md` has no active requirement for a shipped pre-flight CLI (`SP-00` is a completed pre-build working constraint whose findings are recorded in `DESIGN.md` `SP-001` and `L-008`). `Select-String` across all tracked non-doc files found zero references to `spike/preflight.py` or `spike/requirements.txt` in any service, Dockerfile, `docker-compose.yml`, or `harness/`.
Created by: L-008 (`cba7c18`)
Blast radius: None; zero callers, tests, Dockerfiles, or Compose entries reference `spike/`.
Risk: Low: No active requirement, service, or harness command depends on `spike/`.
Action: delete
If wrongly removed: None (`SP-00` is closed; `R-007`, `R-010`, and `R-011` are implemented and verified by the six services and `harness/verify.py`).
Orphan tests: none
Lines: 187

### T-002 Unrequested string-to-integer coercion for JSON version in Vulcan

Location: vulcan/src/models.rs:122-142
What: Custom `Version` newtype and `TryFrom<Value>` accept JSON strings like `"7"` solely to mimic Pydantic's default coercion in Ferengi.
Rule: B1
Why suspect: `Select-String` across `SPEC.md`, `docs/KICKOFF/DESIGN.md`, `docs/KICKOFF/PLAN.md`, `docs/ENGINEERING_LOG.md`, and `harness/` found no requirement, decision (`D-006`, `D-011`), or test expecting string-encoded integers for `version` (only `latinum_net`, `subspace_drift`, and `sensor_variance` are specified as string-or-number). The comment at line 122 infers the behavior from the reference service.
Created by: L-048 (`9bfc77f`)
Blast radius: `vulcan/src/models.rs` (`parse_patch`, `parse_versioned`) and `vulcan/src/incoming.rs:67` (`delete_version`, which can parse the `?version=` query string directly with `str::parse::<i32>()`).
Risk: Low: Neither `harness/` nor `console/index.html:198` (`Number(...)`) sends `"version"` as a JSON string; `?version=` remains string-parsed.
Action: simplify
If wrongly removed: R-003, R-004, R-008 (only if an undocumented caller sends `"version"` as a JSON string).
Orphan tests: none
Lines: 16

### T-003 Unrequested string-to-integer coercion for JSON numbers in Klingon

Location: klingon/wire.go:29-43
What: Custom `wholeNumber` type and `UnmarshalJSON` unquote string integers (`"7"`) for `version`, `threat_rating`, and `battle_epoch` solely to mimic Ferengi's Pydantic coercion.
Rule: B1
Why suspect: `Select-String` across `SPEC.md`, `docs/KICKOFF/DESIGN.md`, `docs/KICKOFF/PLAN.md`, `docs/ENGINEERING_LOG.md`, and `harness/` found no requirement, decision (`D-009`), or test expecting string-encoded integers in Klingon; Go `encoding/json/v2` already rejects decimals (`7.5`) when unmarshaling into `int64`.
Created by: L-039 (`380fd5f`)
Blast radius: `klingon/wire.go` (`changeFields`, `parsePatch`, `parseVersioned`, `positiveVersion`), replacing `*wholeNumber` with `*int64` and removing the `(*int64)` cast at line 88.
Risk: Low: Neither `harness/` nor `console/index.html` sends string-encoded integers to Klingon.
Action: simplify
If wrongly removed: R-001, R-003, R-008 (only if an undocumented caller sends Klingon integer fields as JSON strings).
Orphan tests: none
Lines: 15

### T-004 Latin-1 non-UTF-8 HTTP header transcoding in Klingon

Location: klingon/main.go:109-117
What: `headerText` manually re-encodes raw HTTP header bytes as Latin-1 runes into UTF-8 so non-UTF-8 `obs-text` header bytes do not fail Postgres UTF-8 checks.
Rule: B1, T1
Why suspect: `Select-String` across `SPEC.md`, `docs/KICKOFF/DESIGN.md`, `docs/KICKOFF/PLAN.md`, `docs/ENGINEERING_LOG.md`, and `harness/` found zero mentions of Latin-1 or non-UTF-8 header bytes; `D-006` allows any caller trace string (not UUID-only), and no test sends non-UTF-8 header bytes.
Created by: L-039 (`380fd5f`)
Blast radius: 7 call sites across `klingon/handlers.go`, `klingon/idempotency.go`, `klingon/problem.go`, and `klingon/simulate.go`, each replaceable with `r.Header.Get(...)`.
Risk: Low: All `X-Trace-Id` and `Idempotency-Key` values sent by the harness and console are ASCII/UTF-8 strings.
Action: delete
If wrongly removed: R-009 (only if a caller sends non-UTF-8 `obs-text` bytes in `X-Trace-Id`).
Orphan tests: none
Lines: 9

### T-005 Latin-1 Kestrel header encoding override in Federation

Location: federation/Program.cs:1, 29-34
What: `ConfigureKestrel` overrides request and response header encoding from UTF-8 to Latin-1.
Rule: B1, T1
Why suspect: `Select-String` across `SPEC.md`, `docs/KICKOFF/DESIGN.md`, `docs/KICKOFF/PLAN.md`, `docs/ENGINEERING_LOG.md`, and `harness/` found zero mentions of Latin-1 or non-UTF-8 header bytes, and no harness test or console action sends non-UTF-8 header bytes.
Created by: L-028 (`6eb48de`)
Blast radius: `federation/Program.cs` only (also removes the now-unused `using System.Text;` on line 1).
Risk: Low: ASCII and UTF-8 headers work unchanged under Kestrel's default encoding.
Action: delete
If wrongly removed: R-009 (only if a caller sends non-UTF-8 `obs-text` bytes in `X-Trace-Id`).
Orphan tests: none
Lines: 7

### T-006 Unrequested string-to-number coercion in Federation

Location: federation/Models.cs:22-23
What: `Wire.Json` sets `JsonNumberHandling.AllowReadingFromString` solely to accept `"version": "1"` like Ferengi's Pydantic default.
Rule: B1
Why suspect: `Select-String` across `SPEC.md`, `docs/KICKOFF/DESIGN.md`, `docs/KICKOFF/PLAN.md`, `docs/ENGINEERING_LOG.md`, and `harness/` found no requirement, decision (`D-007`), or test expecting string-encoded numbers for Federation's `version`.
Created by: L-028 (`6eb48de`)
Blast radius: `federation/Models.cs` (`Wire.Json`, used by `Endpoints.cs` and `Synthesis.cs`).
Risk: Low: No Federation field is specified as string-or-number, and neither `harness/` nor `console/index.html` sends `"version"` as a JSON string.
Action: delete
If wrongly removed: R-003, R-008 (only if an undocumented caller sends `"version"` as a JSON string).
Orphan tests: none
Lines: 2

## 3. Promotion candidates

- **Unobserved Postgres restart recovery on non-health routes (`ferengi/main.py:64-70`, `federation/Database.cs:6-25`, `harness/faction_suite.py:605-609`, `L-057`):** `SPEC.md` `R-014` covers only `/health` readiness, not first-request `GET /logs` recovery after an unobserved database restart. Evidenced by user-approved `L-057`; promote into `SPEC.md` rather than deleting.
- **Caller-supplied `KLG-{uuid}` IDs and `409` duplicate-ID conflict (`klingon/wire.go:105-111`, `klingon/store.go:53-56`, `D-009`, `L-036`):** `SPEC.md` `R-001` only describes service-assigned identifiers and `DC-06` defines `409` only for version conflicts. Promote into `SPEC.md` `R-001` and `DC-06`.
- **NUL-byte and unpaired-surrogate text rejection (`romulan/src/models.ts:85-89`, `vulcan/src/models.rs:63`, `D-011`, `L-044`):** Currently enforced only in Romulan and Vulcan (with open proposal `L-046` noting the other four services return `500` or substitute `?`). Promote a uniform text-validation rule into `SPEC.md` `R-001`.
- **Canonical severity mapping and four-key dashboard contract (`ferengi/bigquery_store.py:20-41`, `D-012`, `L-049`, `L-051`):** The per-faction `canonical_severity` mapping table and the `assimilation_overview` dashboard response key live only in `DESIGN.md` `D-012`, not `SPEC.md` `DC-04` / `R-012`. Promote into `SPEC.md`.

## 4. Doc drift

- `README.md:3-7` still says `**Coming soon.**` and uses future tense ("will trigger", "will combine", "planned data stack"), omitting prerequisites, setup, run commands, env vars, and verification commands for the completed system.
- `docs/KICKOFF/PLAN.md:82` (`S-07a`) lists three keys for `GET /borg/dashboard` (`{unified_logs, counts_by_faction_severity, watermarks}`), omitting `assimilation_overview` returned by `ferengi/bigquery_store.py:59-72` and `ferengi/borg.py:78-85` (`D-012`, `L-051`).
- `docs/KICKOFF/PLAN.md:14, 92` (`S-07b` done check) states `docker compose up --build -d; python harness/verify.py --all-factions --borg` without the required `--wait` flag or env vars (`GEMINI_API_BASE_URL=http://host.docker.internal:8099`, `GEMINI_API_KEY`, `BQ_DATASET_SILVER`, `BQ_DATASET_GOLD`) documented in `L-059`.
- `docs/KICKOFF/DESIGN.md:1` and `docs/KICKOFF/PLAN.md:1` headers still cite `SPEC version: 0.1`, while `SPEC.md` is at version `0.3` (`L-013`, `L-056`).
- `SPEC.md:178` `<open_questions>` still leaves the BigQuery delete-propagation question open, although `D-002` resolved it with tombstone staging and `MERGE DELETE`.
- `SPEC.md:137` (`DC-01`) states "three mutable domain attributes" per faction, while `assets/postgres_ddl.sql` and `D-004` give Ferengi four mutable attributes (`latinum_net`, `contract_state`, `cargo_manifest`, `summary`).

## 5. Test findings

### TT-001 Test group for `should` requirement `R-015` at Tier T1

Location: harness/faction_suite.py:568-585, 624
Class: REDUNDANT
Rule: T1 tier rule
Tied to: none
Action: drop (T1 limits automated tests to Must acceptance criteria; note `PLAN.md` S-01–S-06 done checks explicitly ask for `?explain=true` verification, so waive if keeping `R-015` coverage)
Lines: 19

### TT-002 Failure-mode test for 150-deep nested JSON attributes beyond `R-012` Must criteria

Location: harness/borg_suite.py:195-201, 228
Class: REDUNDANT
Rule: T1 tier rule
Tied to: none
Action: drop (tests an unstated 150-level nesting failure mode outside `R-012` Must criteria with no active decision—only open speculative proposal `L-053`; note `harness/borg_suite.py:155` also binds unused loop variable `profile`)
Lines: 8

## 6. Clarity findings

None. Across all REQUIRED and EVIDENCED modules, functions stay within ~40 lines and nesting <= 3 levels with clear problem-domain naming and non-obvious why-only comments (CL1–CL6 clean).

## 7. Log entries that failed TR4 and SPECULATIVE decisions

- **SPECULATIVE decisions in `DESIGN.md`:** None (`D-001`–`D-013` all have `Basis: ACTUAL`, `Status: active`, and active R-ID traces).
- **`L-007`, `L-011`, `L-020`, `L-026`, `L-032`, `L-047` (`PROPOSAL`, `Status: accepted`, `Basis: SPECULATIVE`):** Failed `L9` / Pass 1 TR4 proposal check because their `Evidence` lines were not updated to cite the user's acceptance instruction and date. Code produced: none unjustified on its own — each has an active `Basis: ACTUAL` companion entry (`L-010`, `L-049`, `L-022`, `L-029`, `L-033`, `L-057`) that does cite the user's instruction and date.
- **`L-027` (`PROPOSAL`, `Status: open`, `Basis: SPECULATIVE`):** Still marked `Status: open` even though `L-057` (`CHANGE`, `Status: active`, `Basis: ACTUAL`) implemented the Federation database-restart fix and states it covers `L-027`. Code produced: `federation/Database.cs` (justified by `L-057`, not `L-027`).
- **`L-042`, `L-046`, `L-053` (`PROPOSAL`, `Status: open`, `Basis: SPECULATIVE`):** Open speculative proposals; justify no code. `L-042` and `L-046` produced no code. `L-053` produced no nesting limit in source, but `harness/borg_suite.py:195-201` (`TT-002`) tests 150-deep nesting without an active requirement or decision.

## 8. UNKNOWN items

None.

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-05">
  <check n="1" result="pass">All 6 code findings (T-001–T-006) and 2 test findings (TT-001–TT-002) include every required field and cite B1, B7, or T1 tier rules.</check>
  <check n="2" result="pass">Every SUSPECT finding cites the exact Select-String search output showing no requirement, decision, or reference; missing analysis tools are reported per TR2.</check>
  <check n="3" result="pass">No unit was classified REQUIRED based on test presence or code existence; all REQUIRED units trace to SPEC R-001–R-015, DC-01–DC-06, constraints, and active ACTUAL design decisions.</check>
  <check n="4" result="pass">Zero ORPHAN tests exist; every code finding states Orphan tests: none.</check>
  <check n="5" result="pass">Test ratio is 15.7% (1,081 / 6,898, below 35% B12 cap); T1 test depth flagged TT-001 (should item R-015) and TT-002 (150-deep failure mode); no Must ACCEPTANCE test is a finding.</check>
  <check n="6" result="pass">git status confirms only docs/trim/TRIM-REPORT.md was created in the repository.</check>
  <summary>Reviewed Quadrant Subspace Ledger at HEAD a08e485 (SPEC v0.3, Tier T1, 6,898 source lines, 1,081 test lines, 15.7% ratio). Found 6 low-risk SUSPECT code findings totaling 236 removable lines (completed SP-00 spike script and duplicate requirements file, unrequested string-to-integer coercion in Vulcan/Klingon/Federation, and unrequested Latin-1 header handling in Klingon/Federation), 2 T1 test-depth findings totaling 27 lines (R-015 should-item suite and 150-deep nesting test), 0 clarity findings, 4 promotion candidates, 6 doc-drift items, 7 log-hygiene findings under TR4/L9, and 0 UNKNOWN items.</summary>
</gate_report>

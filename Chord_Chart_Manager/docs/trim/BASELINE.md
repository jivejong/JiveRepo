# Trim baseline: Chord_Chart_Manager

Date: 2026-12-15
Repo HEAD at measurement: b016870, plus the one-line harness fix in app/test/t11-runner.cjs (migration list now includes 0005)
Tier: T1; SPEC version 1.0

| Measure | Baseline |
| --- | --- |
| Tests passed (Vitest unit) | 159 (21 files) |
| Tests passed (API integration, ccm_test) | 9 |
| Tests passed (Playwright E2E, system Chrome, serial) | 52 |
| Tests passed (pytest, pipeline image) | 177 |
| Failed / skipped | 0 / 0 |
| Runtime, `npm run test:t11` end to end | about 225 s (unit 1.2 s, API 8.0 s, E2E 3.5 min) |
| Runtime, pytest | 2.5 s |
| Coverage | no coverage tool installed |
| Source lines (app, pipeline, scripts; .js .jsx .cjs .py .ps1 .sh .sql .css .html) | 12,736 (11,448 without app/src/index.css) |
| Test lines | 13,477 |
| Test-to-source ratio | 106% (B12 cap: 35%) |
| Tracked files in Chord_Chart_Manager/ | 142 |
| Dependencies | app: 2 runtime, 6 dev; server: 2 runtime; pipeline: 1 runtime (psycopg), 1 test (pytest) |
| Deepest call chain found | about 6 levels in the client sync path: syncWithServer, pushPendingSongs, acknowledgeSongUpdate, transact, openDb (plus the calling view) |
| Main database after the runs | 122 songs, 86 tags, 0 setlists (unchanged) |

Measured the same way as the review: line counts from `git ls-files` with the extensions above, tests being app/test, pipeline/tests and the two runner configs. Close-out must use the same method.

Setup note: the first T11 run failed at t11-runner.cjs:124, which expected migrations 0001 to 0004 and did not know 0005. That assertion was the only change made before this baseline.

# Baseline: SpringfieldTalentPipeline

Date: 2026-12-13
Commit measured: 5ae5271
Branch: trim/2026-12-13-2
Tier: T1

## Suite

| Check | Result | Runtime |
| --- | --- | --- |
| `gradlew test --rerun-tasks` | 116 passed, 0 failed, 0 skipped | 17 s |
| `npm run build` | passed | under 1 s for the Vite build |
| `npm run verify` | passed | 3 s |
| `npm run verify:error` | passed | 2 s |
| `npm run verify:flow` (live Gemini) | passed | 11 s |
| `npm run verify:offer` (live Gemini) | passed | 21 s |

Coverage: not measured; no coverage tool is configured.

## Size

| Measure | Value |
| --- | --- |
| Source lines | 6054 (main Java 4878, frontend JS/JSX and Vite config 1073, `application.yml` and `data.sql` 103) |
| Test lines | 2751 (`src/test` 2152, `frontend/scripts` 599) |
| Test-to-implementation ratio | 45% |
| Source files counted | 79 (63 Java, 13 frontend, 3 resources) |
| Test files | 21 (17 under `src/test`, 4 scripts) |
| Tracked files in the project | 131 |
| Dependencies | 13 (8 Gradle, 5 npm) |
| Deepest call chain | 6: `JobApplicationController` → `AiCandidateProfileService.generateOrGet` → `CandidateProfileGenerator.generate` → `GeminiClient.completeStructured` → `sendWithRateLimitRetry` → `retryAfter` |
| Deepest inheritance chain | 1 project class above a library type (`StageTransitionRecorder`, the exceptions) |

Line counts are `wc -l` over tracked files. Seed SQL (851 lines), CSS and HTML are excluded, as in
TRIM-REPORT.md.

## How the suite is run

- PostgreSQL on `localhost:5432`, with the candidate pool already synced.
- Port 8080 is taken by another app on this machine, so the backend runs on 8081:
  `SERVER_PORT=8081 ./gradlew bootRun`, and `VITE_API_TARGET=http://localhost:8081 npm run dev`.
  No code or config file changes.

## What runs when

Approved by the user on 2026-12-13.

| When | What runs |
| --- | --- |
| Every commit | `gradlew test` |
| Every frontend commit | also `npm run build`, `verify`, `verify:error` |
| Baseline, after T-005, T-010, T-011 and TT-006, and at the end | also `verify:flow`, `verify:offer` |

## Test edits

Approved by the user on 2026-12-13: the existing-test edits listed under the Blast radius of T-013,
T-015 and T-017, including removal of the three `confidence` assertions in `OccupationMatcherTest`.

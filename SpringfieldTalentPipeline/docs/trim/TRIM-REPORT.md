# Trim report: SpringfieldTalentPipeline

```
Repo HEAD: 320cc82
Scope: full
Tier: T1 (docs/KICKOFF/SPEC.md)
SPEC version: 1.6
Log: present (docs/EngineeringLog.md; 52 active entries meet TR4, narrative preamble and 7 accepted PROPOSAL entries fail TR4)
Lines: source 6556, tests 3568, ratio 54%
```

Inputs used: `docs/KICKOFF/{SPEC.md, SPEC.audit.md, PLAN.audit-decisions.md}`, `docs/EngineeringLog.md`, `docs/trim/{BASELINE.md, TRIM-REPORT-36f8bd6.md}`, `docs/CLOSE-OUT.md`, `README.md`, `frontend/README.md`, `build.gradle`, `settings.gradle`, `gradle.properties`, `frontend/package.json`, `config/local.yml.example`, historical `docs/*.md` (context only), tests, and `git log`. Not found: `DESIGN.md`, `PLAN.md`, `AGENTS.md`, `docs/ENGINEERING_LOG.md`, ADRs, CHANGELOG, issue/TODO files. `config/local.yml` was not read. Tests and build were not run (TR1). `vulture`, `knip`, `ts-prune`, and `depcheck` are not installed (TR2); `git grep` and read-only PowerShell scans were used.

Lines counted (matching `BASELINE.md` and `TRIM-REPORT-36f8bd6.md`): main Java (4,857 across 62 files), frontend JS/JSX and Vite config (1,592 across 18 files), `application.yml` and `data.sql` (107 across 2 files); tests are `src/test` (2,728 across 22 files) and `frontend/scripts` (840 across 5 files). Seed SQL (`db/occupation_wage_seed.sql`), CSS, and HTML are excluded.

Finding IDs continue from `docs/trim/TRIM-REPORT-36f8bd6.md` (`T-018`, `TT-015`, `TC-018`). The 15 findings declined by user decision on 2026-12-13 (`T-003`, `T-008`, `T-014`, `TT-001`, `TT-002`, `TT-004`, `TT-005`, `TT-007`, `TT-010`, `TT-011`, `TT-012`, `TT-014`, `TC-008`, `TC-009`, `TC-010`) and the 2 speculative items kept by `DEC-34` are not re-flagged, except that `App.jsx` grew from 185 to 278 lines since `TC-008` was declined and is noted as `TC-023`.

Paths: `J/` = `src/main/java/com/jivejong/springfieldtalentpipeline`, `JT/` = `src/test/java/com/jivejong/springfieldtalentpipeline`, `FE/` = `frontend`.

## 1. Summary

| Source files (82 counted + seed SQL) | Count |
| --- | --- |
| REQUIRED (whole file) | 82 |
| EVIDENCED (whole file) | 0 |
| SUSPECT (whole file) | 0 |
| UNKNOWN | 0 |

Below file level: **3 new SUSPECT code findings** (4 lines removable), **4 new test findings** (52 lines removable), **6 new clarity findings** (~257 lines touched; `TC-018`–`TC-020` net-remove ~71 lines of duplicated boilerplate), **0 promotion candidates**, **5 doc drift items**, **0 UNKNOWN**.

| Tests (143 backend executions, 5 scripts) | Backend | Scripts |
| --- | --- | --- |
| ACCEPTANCE | 111 | 3 |
| Previously declined (2026-12-13: T1 depth / coupled) | 27 | 2 |
| REDUNDANT (new: `TT-015`, `TT-016`, `TT-017`) | 5 | 0 |
| COUPLED (new) | 0 | 0 |
| ORPHAN (new: `TT-018` is 1 line inside `verify-offer.mjs`) | 0 | 0 |

No test names an R-ID (B11); requirements were matched by content.

Estimated removable: **4 lines of code** (3 in counted source, 1 in CSS), **52 lines of tests**.

Test ratio (B12): **54%** overall (3,568 / 6,556), exceeding the 35% cap. After removing the 52 lines in `TT-015`–`TT-018`, the ratio is 54% (3,516 / 6,556); even excluding all 9 previously declined `TT` findings (~450 lines), the remaining ACCEPTANCE tests (~3,066 lines, 47%) still exceed 35%. Per `<test_budget>`, ACCEPTANCE tests are not flagged on the ratio alone; the ratio is reported and stops here.

Dependencies: all 8 Gradle and 5 npm dependencies are used. Zero unused imports and zero unused private methods/fields (other than JPA `@Id`/`@Version`) across 62 Java files; zero unused CSS classes. Every Java method in `src/main/java` is <= 36 lines and nested <= 3 levels. SPEC `to_delete` is empty.

## 2. Code findings

Ordered by lines removed divided by risk.

### T-018 Duplicate callback prop on OpeningPage

Location: FE/src/components/OpeningPage.jsx:56,69,96; FE/src/App.jsx:216-217
What: `OpeningPage` accepts both `onCreated` and `onFill`, and its only caller passes `setRequisition` to both.
Rule: B5
Why suspect: `git grep -n "OpeningPage" -- frontend/src` returns only `App.jsx:215`, which passes `onCreated={setRequisition}` and `onFill={setRequisition}`. No SPEC requirement distinguishes the two callbacks once a requisition object is selected.
Created by: 180d04e (L-046)
Blast radius: `OpeningPage.jsx` and `App.jsx` only.
Risk: Low: mechanical collapse to a single `onSelect` (or `onOpen`) prop.
Action: simplify
If wrongly removed: R-033
Orphan tests: none
Lines: 2

### T-019 Redundant null fallback on non-null characterStatus

Location: FE/src/components/CandidateProfile.jsx:63
What: `candidate.characterStatus ?? 'Not on record'` guards against a null status that the database schema and enum parser rule out.
Rule: B4
Why suspect: `git grep -n "characterStatus" -- src/main/java frontend/src` shows `Candidate.java:58-59` declares `character_status` `nullable = false` defaulting to `CharacterStatus.UNKNOWN`, and `CharacterStatus.fromApiValue` maps null/blank/unknown inputs to `UNKNOWN`.
Created by: 180d04e (L-046)
Blast radius: `CandidateProfile.jsx` only.
Risk: Low: backend invariant guarantees a non-null status string.
Action: simplify
If wrongly removed: R-034
Orphan tests: none
Lines: 1

### T-020 Unused CSS counter-reset and unstyled class name

Location: FE/src/index.css:139; FE/src/App.jsx:225
What: `ol.matches` declares `counter-reset: rank;` with no `counter(rank)` anywhere in CSS, and `App.jsx` attaches class `requisition-summary` with no matching CSS rule or class selector.
Rule: B7
Why suspect: `git grep -n "counter(" -- frontend/src` returns nothing; `git grep -n "requisition-summary" -- frontend/` matches only `App.jsx:225` and the `data-testid` selector in `verify-stage-b.mjs:89`.
Created by: 6ba17f1
Blast radius: none (`data-testid="requisition-summary"` stays).
Risk: Low: no visual or test effect.
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 1

## 3. Promotion candidates

None. All features shipped after SPEC 1.1 (`R-030`–`R-038`, port `8081`, Vite `127.0.0.1` binding) are already recorded in `docs/KICKOFF/SPEC.md` v1.6.

## 4. Doc drift

| # | Claim | Actual |
| --- | --- | --- |
| D-12 | `README.md:453` lists 4 live-Postgres test classes (`SpringfieldTalentPipelineApplicationTests`, `DatabaseBehaviourTest`, and the two `StartupWithout…` tests) | `README.md:451` correctly counts 5 classes; `ApplicantListingDatabaseTest` is omitted from line 453 |
| D-13 | `docs/KICKOFF/SPEC.md:554-596` (`<invariants_to_preserve>`) lists `R-001`–`R-029` and `DC-01`–`DC-12` | Omits active requirements `R-030`–`R-038` and `DC-13` added in SPEC 1.3–1.6 |
| D-14 | `docs/KICKOFF/SPEC.md:477,482` component summaries list only `/api/candidates`, `/sync`, and basic requisition lifecycle | Omit `GET /api/candidates/{id}` (`R-030`), `GET /api/requisitions?status=` (`R-031`), and `GET /api/requisitions/{id}/applications` (`R-037`) |
| D-15 | `docs/CLOSE-OUT.md` reports SPEC 1.5 (138 tests, 26 test files), lists `L-043` and `L-047` as open proposals (lines 201–202), and leaves NULL `version` rows unchecked (line 225) | Codebase is at SPEC 1.6 (143 tests, 27 test files); `L-043`, `L-047`, and NULL `version` rows were resolved in `1e7890a`, `677e9d9`, and `c42f4b1` |
| D-16 | `frontend/README.md:38-42` omits `npm run verify:error` from the verification command block and describes `verify:recruiting` as "Opening page, profiles and reject" | `package.json` exposes `verify:error`, and `verify-recruiting.mjs` also verifies hideable lists (`R-036`) and resuming applications (`R-037`, as line 63 notes) |

## 5. Test findings

### TT-015 Duplicate initial-transition test in PipelineServiceTest

Location: JT/pipeline/PipelineServiceTest.java:231-239
Class: REDUNDANT
Rule: B11
Tied to: none
Action: drop (fold the `fromStage == null` and `toStage == SOURCED` assertions into `createsApplicationOnOpenRequisitionAndSeedsInitialTransition` at lines 88–96, which invokes the same call and verifies the same `transitions.save`)
Lines: 9

### TT-016 Separate clamping and blank-field tests instead of table-driven tests in AiCandidateProfileServiceTest

Location: JT/ai/AiCandidateProfileServiceTest.java:175-229
Class: REDUNDANT
Rule: B11
Tied to: none
Action: rewrite to test behavior (combine `aScoreOutsideTheDocumentedRangeIsClamped` and `aNegativeScoreIsClampedToZero` into one `@ParameterizedTest` for R-028, and combine `blankBioFromModelIsRejectedBeforePersistence` and `blankFitRationaleFromModelIsRejectedBeforePersistence` into one `@ParameterizedTest` for R-014)
Lines: 24

### TT-017 Three separate rating-clamping tests (and mock argument capture) in MockInterviewServiceTest

Location: JT/ai/MockInterviewServiceTest.java:176-186,206-220
Class: REDUNDANT
Rule: B11, B10
Tied to: none
Action: rewrite to test behavior (combine `anOutOfRangeRatingIsClamped`, `aRatingBelowTheRangeIsRaisedToOne`, and `aMissingRatingStaysEmpty` into one `@ParameterizedTest` for R-028 asserting `session().getOverallRating()` directly instead of capturing `store.saveGenerated`)
Lines: 18

### TT-018 Stale 409 console-error exemption in verify-offer.mjs

Location: FE/scripts/verify-offer.mjs:37
Class: ORPHAN
Rule: B7, B11
Tied to: none
Action: drop (remove `&& !/status of 409/.test(m.text())`; `verify-offer.mjs` triggers no deliberate 409, so the leftover filter from the removed 409 probe hides unexpected 409 failures)
Lines: 1

## 6. Clarity findings

### TC-018 Requisition find-or-404 lookup repeated five times

Location: J/requisition/RequisitionService.java:50-52; J/requisition/RequisitionMatchingService.java:25-27; J/pipeline/PipelineService.java:57-59,199-201; J/ai/AiCandidateProfileService.java:76-79; J/ai/MockInterviewService.java:98-101
Rule: CL5
What: The same find-or-`"No requisition " + id` lookup repeats across five services (plus an `existsById` variant in `PipelineService.applicants`), duplicating the pattern `JobApplicationRepository.requireById`/`requireExists` already centralized.
Serves: R-006, R-008, R-009, R-014, R-016, R-037
Action: deduplicate
Risk: Low: identical exception type and message.
Lines: 22

### TC-019 Candidate-with-phrases lookup repeated three times

Location: J/candidate/CandidateSearchService.java:28-30; J/ai/AiCandidateProfileService.java:104-107; J/ai/MockInterviewService.java:91-94
Rule: CL5
What: `candidates.findWithPhrasesById(id).orElseThrow(() -> new NoSuchElementException("No candidate " + id))` reached a third copy when R-030 added `CandidateSearchService.get`.
Serves: R-014, R-016, R-030
Action: deduplicate
Risk: Low: identical exception type and message.
Lines: 14

### TC-020 ApplicantListingDatabaseTest duplicates DatabaseBehaviourTest setup for one test

Location: JT/ApplicantListingDatabaseTest.java:1-53
Rule: CL4, CL5
What: A separate `@SpringBootTest @Transactional` class repeats the annotations and three autowired fields (`RequisitionRepository`, `JobApplicationRepository`, `PipelineService`) already present in `DatabaseBehaviourTest` just to host one 15-line SQL ordering test.
Serves: R-037
Action: deduplicate
Risk: Low: test-only; same Spring context and rollback semantics (also resolves `D-12`).
Lines: 35

### TC-021 requisitionEndpointsMapCreatedPatchMatchesAnd404 tests four endpoints in 46 lines

Location: JT/web/WebControllersTest.java:130-175
Rule: CL2, CL3
What: One 46-line test exercises POST create, PATCH update, GET matches, and GET 404 together, so a failure does not name which endpoint broke (same pattern `TC-011` fixed).
Serves: R-006, R-007, R-008
Action: split
Risk: Low: test-only.
Lines: 46

### TC-022 New opening-page components exceed 40 lines

Location: FE/src/components/OpeningPage.jsx:56-120; FE/src/components/RequisitionList.jsx:7-65
Rule: CL3
What: `OpeningPage` (65 lines) and `RequisitionList` (59 lines) exceed 40 lines, mostly JSX markup (lowest priority; leaving them as-is matches declining `TC-010`).
Serves: R-033, R-036
Action: split
Risk: Low: markup-only; minor churn.
Lines: 40

### TC-023 App component grew from 185 to 278 lines since TC-008 was declined

Location: FE/src/App.jsx:29-306
Rule: CL2, CL3
What: Since `TC-008` was declined at 185 lines, `App` gained ~93 lines for opening-page collapse state, search-add, assessment-page reject, and application resume (12 `useState`, 1 `useRef`, 11 nested functions).
Serves: R-023, R-033, R-034, R-035, R-036, R-037
Action: split
Risk: Medium: keep-mounted pages and the `restartCount` stale-reply guard are easy to break.
Lines: 100

## 7. Log entries that failed TR4, and speculative decisions

- `docs/EngineeringLog.md:1-337` (narrative preamble): no ID, Status, Basis, or Evidence — fails TR4 (context only; unchanged from `TRIM-REPORT-36f8bd6.md`).
- Accepted PROPOSAL entries `L-034`, `L-035`, `L-036`, `L-037`, `L-043`, `L-047`, and `L-048` fail L9 / TR4 because their own `Evidence` lines do not cite the user's acceptance instruction and date. None of the resulting code is SUSPECT: `L-035`/`L-036` were deletions (`cc727cb`), `L-037` was deduplication (`cc727cb`), `L-034` serves `R-023` (`acece41`), `L-043` is cited as user-accepted in `L-060` (`c42f4b1`), `L-047` is now `R-037` (`DEC-42`, `L-059`), and `L-048` is now `R-032` (`DEC-40`, `L-049`).
- Note on `L-042`, `L-050`, `L-052`, `L-053`, `L-056`, `L-058`, `L-059`, `L-060`: their `Evidence` lines cite quoted commit subjects rather than hashes; every quoted subject was verified in `git log` (`52f887c`, `4e6cddf`, `7721585`, `490d29a`, `644996f`, `1e7890a`, `677e9d9`, `c42f4b1`), so they pass TR4.
- `DEC-34` keeps two speculative items by user decision (`GeminiProperties` separate `profile`/`interview` model keys, `OccupationWage` `pct25`/`median`/`pct75` columns and getters); unchanged and not flagged.

## 8. UNKNOWN

None.

## User decisions (2026-12-14)

**Approved (11 findings + 5 doc drift fixes):**

- Code: T-018, T-019, T-020
- Tests: TT-015, TT-016, TT-017, TT-018
- Clarity: TC-018, TC-019, TC-020, TC-021
- Doc drift: D-12, D-13, D-14, D-15, D-16

**Declined:** TC-022 (markup-only churn), TC-023 (Medium risk). Carried-over 2026-12-13 declines remain untouched.

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-14">
  <check n="1" result="pass">All T, TT, and TC findings carry every required field and name a baseline, tier, or readability rule.</check>
  <check n="2" result="pass">Every SUSPECT finding (T-018, T-019, T-020) cites exact git grep output and SPEC/schema evidence.</check>
  <check n="3" result="pass">REQUIRED rests on SPEC.md v1.6 R-001 through R-038, not on test existence or code existence.</check>
  <check n="4" result="pass">No code finding has orphan tests; TT-018 is an orphan 409 filter whose probe UI was already deleted.</check>
  <check n="5" result="pass">Test ratio is 54% (3,568 / 6,556); tier depth checked against T1; no ACCEPTANCE test is flagged on ratio alone.</check>
  <check n="6" result="pass">git status shows only springfieldtalentpipeline/docs/trim/ files changed (previous report archived to TRIM-REPORT-36f8bd6.md, new TRIM-REPORT.md written).</check>
  <summary>Re-review at HEAD 320cc82 (SPEC 1.6, T1) after the first trim and features R-030–R-038. Codebase is very clean: 0 whole-file SUSPECT units, 3 minor code findings (4 lines), 4 test findings (52 lines), 6 clarity findings (~257 lines touched, ~71 net lines deduplicated in TC-018–TC-020), 0 promotion candidates, 5 doc drift items, and 0 UNKNOWN. Test ratio is 54%, driven by ACCEPTANCE tests for 29 MUST requirements plus 9 previously declined TT findings. No tests or build were run.</summary>
</gate_report>

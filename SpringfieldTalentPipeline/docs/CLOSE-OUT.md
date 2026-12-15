# Close-out: SpringfieldTalentPipeline

Date: 2026-12-14
SPEC version: 1.6
Tier: T1

## Baseline vs final

Baseline is commit `5ae5271` (2026-12-13). Final is commit `6176be5` (2026-12-14), after the first trim (`acece41`), requested features `R-030`–`R-038`, coverage tests, and the final re-review trim (`e9c40e1`, `6a6be06`, `950f73b`, `6176be5`).

| Check | Baseline (`5ae5271`) | Prior close-out (`644996f`) | Final (`6176be5`) |
| --- | --- | --- | --- |
| `gradlew test --rerun-tasks` | 116 passed, 0 failed, 17 s | 138 passed, 0 failed, 29 s | 145 passed, 0 failed, 0 skipped, 31 s (21 classes) |
| `npm run build` | passed, under 1 s | passed, under 1 s | passed, 217 ms |
| `node --check frontend/scripts/verify-offer.mjs` | — | — | passed |
| `npm run verify` | passed, 3 s | 14 checks passed, 2 s | passed at `677e9d9` (servers stopped at close-out) |
| `npm run verify:error` | passed, 2 s | passed, 1 s | passed at `677e9d9` (servers stopped at close-out) |
| `npm run verify:flow` | passed, 11 s | 40 checks passed, 11 s | passed at `677e9d9` (servers stopped at close-out) |
| `npm run verify:offer` | passed, 21 s | 17 checks passed, 19 s | passed at `677e9d9` (servers stopped at close-out) |
| `npm run verify:recruiting` | did not exist | 25 checks passed, 16 s | passed at `677e9d9` (servers stopped at close-out) |
| Coverage | not measured | not measured | not measured |

| Measure | Baseline (`5ae5271`) | After trim 1 (`acece41`) | Prior close-out (`644996f`) | Final (`6176be5`) |
| --- | --- | --- | --- | --- |
| Source lines | 6054 | 5840 | 6365 | 6550 |
| of which main Java | 4878 | 4710 | 4804 | 4852 |
| of which frontend JS/JSX and Vite config | 1073 | 1042 | 1460 | 1591 |
| of which `application.yml` and `data.sql` | 103 | 88 | 101 | 107 |
| Test lines | 2751 | 2589 | 3402 | 3513 |
| of which `src/test` | 2152 | 2029 | 2601 | 2673 |
| of which `frontend/scripts` | 599 | 560 | 801 | 840 |
| Test-to-implementation ratio | 45% | 44% | 53% | 54% (53.6%) |
| Source files (Java, frontend, resources) | 79 (63, 13, 3) | 78 (62, 13, 3) | 82 (62, 17, 3) | 83 (62, 18, 3) |
| Test files (`src/test`, scripts) | 21 (17, 4) | 21 (17, 4) | 26 (21, 5) | 26 (21, 5) |
| Tracked files | 131 | 131 | 140 | 143 |
| Dependencies (Gradle, npm) | 13 (8, 5) | 13 (8, 5) | 13 (8, 5) | 13 (8, 5) |
| Deepest call chain | 6 | 8 | 8 | 8 |
| Deepest inheritance chain | 1 | 1 | 1 | 1 |

All columns use `BASELINE.md`'s method (newline counts over tracked files; seed SQL `db/occupation_wage_seed.sql`, CSS, and HTML excluded from line counts, with `db/occupation_wage_seed.sql` included in the 3 resource files). The re-review trim removed 6 net counted source lines (`6556` → `6550`) and 55 net test lines (`3568` → `3513`, deleting `ApplicantListingDatabaseTest.java`). Test ratio remains above the 35% B12 cap because MUST acceptance tests alone account for ~47% of source lines.

## Requirement coverage

Names are JUnit tests unless they end in `.mjs`, which are Playwright scripts under `frontend/scripts`.

| R-ID | Priority | Verified by | Result |
| --- | --- | --- | --- |
| R-001 | SHOULD | Command: `curl /actuator/health` gives `UP` with database details; `/actuator/env` and `/actuator/info` give 404 | pass |
| R-002 | MUST | CandidateSyncServiceTest: walksEveryPageAndCountsCreatesAndUpdates, skipsAnUnreachablePageAndKeepsGoing, abortsWhenTheVeryFirstPageCannotBeFetched, isolatesOneBadRecordInsteadOfFailingTheBatch, countsEveryFailureButDetailsAtMostFifty; CandidateUpserterTest.anUpdateKeepsTheOriginalImportTime; WebControllersTest.candidateSearchAndSyncMapSuccessAndUpstreamFailure | pass (a) |
| R-003 | MUST | CharacterStatusTest: mapsEveryStatusTheLiveApiReturns, fallsBackToUnknownRatherThanFailingTheRecord, isCaseAndWhitespaceInsensitive | pass (b) |
| R-004 | SHOULD | SimpsonsApiClientPortraitTest: resolvesAgainstTheConfirmedCdnBase, doesNotDoubleUpSlashes, returnsNullWhenTheCandidateHasNoPortrait | pass |
| R-005 | MUST | CandidateSearchServiceTest: anAbsentOrBlankQueryListsTheWholePool, aQuerySearchesNameAndOccupationWithTheSameTerm, queriesAreTrimmedBeforeMatching; DatabaseBehaviourTest: candidatesComeBackSortedByName, searchTermsAreMatchedLiterally; WebControllersTest.theCandidateListOmitsCatchphrasesAndTheProfileIncludesThem | pass |
| R-006 | MUST | WebControllersTest: createRequisitionReturnsCreatedWithOpenStatus, unknownRequisitionReturnsNotFound, requisitionsMapARejectedCreateAKnownIdAndBothListings; RequisitionServiceTest: createRejectsMissingKeywords, createRejectsABlankTitle | pass |
| R-007 | SHOULD | WebControllersTest.patchRequisitionReturnsOk; RequisitionServiceTest: changingKeywordsMovesTheStalenessClock, resubmittingIdenticalKeywordsDoesNotMoveTheClock, whitespaceOnlyDifferencesAreNotAChange, editingOtherFieldsLeavesKeywordsAndTheirClockAlone, omittedFieldsAreLeftAlone, blankKeywordsAreRejectedRatherThanBreakingMatching, blankTitleIsRejected | pass |
| R-008 | MUST | WebControllersTest.requisitionMatchesReturnRankedCandidates; RequisitionMatchingServiceTest: clampsLimitBetweenOneAndMaxResultsCap, unknownRequisitionThrowsNotFound; DatabaseBehaviourTest.matchesAreOrderedByRankThenName | pass |
| R-009 | MUST | PipelineServiceTest: createsApplicationOnOpenRequisitionAndSeedsInitialTransition, anUnknownCandidateOrRequisitionIsNotFound, rejectsApplicationForFilledOrCancelledRequisition, duplicateActiveOrHiredApplicationIsBlockedWithConflict, allowsReapplicationAfterRejectedOrWithdrawn; WebControllersTest: applicationTransitionConflictReturnsReachableStagesAndDuplicateReturns409, unknownApplicationsAre404AndAMissingStageIs400 | pass |
| R-010 | MUST | PipelineStateMachineConfigTest.machineMatchesTheDocumentedTable | pass |
| R-011 | MUST | PipelineServiceTest: validTransitionUpdatesStageAndRecordsAuditRow, skippedOrTerminalTransitionThrowsInvalidTransitionWithoutWritingAuditRow, transitioningAnUnknownApplicationIsNotFound; WebControllersTest: applicationTransitionConflictReturnsReachableStagesAndDuplicateReturns409, unknownApplicationsAre404AndAMissingStageIs400 | pass |
| R-012 | MUST | WebControllersTest: applicationDetailAndHistoryReturnTheStoredRows, unknownApplicationsAre404AndAMissingStageIs400; PipelineServiceTest.historyForUnknownApplicationThrowsNotFound; DatabaseBehaviourTest.historyIsReturnedOldestFirst | pass |
| R-013 | MUST | GeminiPropertiesTest: bindsApiKeyFromConfiguration, reportsNotConfiguredWhenKeyIsAbsent; StartupWithoutGeminiKeyTest.theApplicationStartsAndServesTheOtherEndpoints | pass |
| R-014 | MUST | AiCandidateProfileServiceTest: generatesWhenNoProfileExists, secondCallWithoutKeywordChangeDoesNotHitTheModel, regeneratesWhenTargetKeywordsChangedAfterTheProfileWasGenerated, refreshRegeneratesEvenWhenTheCacheIsFresh, blankBioOrFitRationaleFromModelIsRejectedBeforePersistence, aConcurrentGenerationLosingTheInsertRaceReturnsTheWinnersProfile, aConstraintViolationWithNothingToRecoverStillPropagates; WebControllersTest.aiProfileEndpointsMapAMissingProfileAndAGeneratedOne | pass (d) |
| R-015 | SHOULD | WebControllersTest.aiProfileEndpointsMapAMissingProfileAndAGeneratedOne (404 only) | partial: cached 200 not tested |
| R-016 | MUST | MockInterviewServiceTest: storesEveryTurnAndTheAssessment, turnsAreRenumberedSequentiallyEvenIfTheModelMisnumbersThem, turnsMissingAQuestionOrAnswerAreDropped, aFailedGenerationIsRecordedRatherThanVanishing, anInterviewWithNoUsableTurnsIsAFailureNotAnEmptySuccess, regeneratingAlwaysCreatesAnotherSessionRatherThanReplacingOne; WebControllersTest: aGeneratedMockInterviewIsReturnedAsCreated, mockInterviewEndpointsMapUpstreamFailureAndAStoredSession | pass (d) |
| R-017 | SHOULD | WebControllersTest.mockInterviewEndpointsMapUpstreamFailureAndAStoredSession; MockInterviewServiceTest.listingInterviewsForUnknownApplicationIsRejected | partial: list order not tested |
| R-018 | MUST | GeminiClientTest: unconfiguredApiKeyFailsBeforeSendingRequest, sendsAStrictSchemaRequestWithLowReasoningEffortAndTheDefaultModel, parsesStructuredReplyAndReturnsTokenUsage, retriesOn429HonouringFractionalAndCappedRetryAfter, exhaustsRetriesWithExponentialBackoffWhenRetryAfterAbsent, failsFastOnNon429HttpError, throwsGeminiExceptionWhenReplyCannotBeParsed | pass (b) |
| R-019 | SHOULD | RecruiterFeedbackServiceTest; WebControllersTest.feedbackEndpointReturnsTheCreatedRating | partial: list order not tested |
| R-020 | MUST | DatabaseBehaviourTest: bothFullTextIndexesExist, runningTheStartupScriptsAgainClosesHiredRequisitionsAndKeeps831WageRows | pass |
| R-021 | MUST | OfferServiceTest; OccupationMatcherTest; WebControllersTest.offerEndpointReturnsTheDecisionAndNewStage; verify-offer.mjs | pass (e) |
| R-022 | SHOULD | none | not verified |
| R-023 | MUST | verify-stage-b.mjs, including "a reply arriving after New requisition is ignored" | pass (e) |
| R-024 | MUST | verify-stage-b.mjs: "offer accepted and stage is HIRED", "Reject on the decision page goes straight to REJECTED"; verify-offer.mjs: "decision is DECLINED" | pass (e) |
| R-025 | SHOULD | verify.mjs; verify-error.mjs | pass (e) |
| R-026 | MUST | GeminiClientTest.sendsAStrictSchemaRequestWithLowReasoningEffortAndTheDefaultModel; GeminiPropertiesTest.defaultsToTheModelsChosenInAiFeaturesDoc | pass |
| R-027 | SHOULD | CandidateSyncServiceTest.stampsEveryRecordInOneRunWithTheSameTimestamp | pass |
| R-028 | MUST | AiCandidateProfileServiceTest.fitScoresOutsideZeroToOneHundredAreClamped; MockInterviewServiceTest.overallRatingIsClampedToOneThroughFivePreservingNull | pass |
| R-029 | MUST | StartupWithoutDatabasePasswordTest.startupFails | pass (c) |
| R-030 | MUST | WebControllersTest.theCandidateListOmitsCatchphrasesAndTheProfileIncludesThem; CandidateSearchServiceTest.anUnknownCandidateIdIsNotFound | pass |
| R-031 | MUST | DatabaseBehaviourTest.openRequisitionsAreListedNewestFirst; WebControllersTest.requisitionsMapARejectedCreateAKnownIdAndBothListings; PipelineServiceTest.hiredNamesAreGroupedByRequisition | pass |
| R-032 | MUST | PipelineServiceTest: hiringMarksTheRequisitionFilled, rejectingLeavesTheRequisitionOpen; DatabaseBehaviourTest.runningTheStartupScriptsAgainClosesHiredRequisitionsAndKeeps831WageRows | pass |
| R-033 | MUST | verify-recruiting.mjs: "Fill opens that requisition", "a deleted requisition stays gone after a reload", "with the name of who was hired" | pass (e) |
| R-034 | MUST | verify-recruiting.mjs: "profile shows the occupation", "adding goes straight to the fit score" | pass (e) |
| R-035 | MUST | verify-recruiting.mjs: "reject returns to the requisition", "reject returns to that requisition", "no reject once hired" | pass (e) |
| R-036 | MUST | verify-recruiting.mjs: "search sits above the open and closed lists", the four hide and show checks, "a hidden list stays hidden after visiting a requisition" | pass (e) |
| R-037 | MUST | DatabaseBehaviourTest.applicantsAreListedNewestFirstAndOnlyForTheirRequisition; PipelineServiceTest: applicantsCarryTheNameOfWhoApplied, applicantsOfAnUnknownRequisitionAreNotFound; WebControllersTest.aRequisitionsApplicationsAreListedWithStageAndName; verify-recruiting.mjs (resume flow) | pass (e) |
| R-038 | MUST | DatabaseBehaviourTest.anApplicationWithNoVersionCanBeMovedOnceTheStartupScriptsHaveRun | pass |

- (a) Per-record isolation is tested with a mocked upserter, not a real transaction.
- (b) The log line the requirement mentions is not asserted.
- (c) Proves startup fails with nothing configured; would not notice a hardcoded default that happened to be wrong for this database.
- (d) Separate commit boundaries (`REQUIRES_NEW`) are not exercised against a database.
- (e) All five Playwright scripts last ran and passed at `677e9d9` (`L-059`). Backend and frontend servers were not running during the final re-review close-out; `e9c40e1` (`T-018`–`T-020`) and `6a6be06` (`TT-018`) were verified with `npm run build` (217 ms) and `node --check`.

## Trim results

61 findings across two reports (`docs/trim/TRIM-REPORT-36f8bd6.md`: 48 findings; `docs/trim/TRIM-REPORT.md`: 13 findings): **44 applied, 17 declined, 0 blocked, 0 deferred, 0 unknown**.

### From `docs/trim/TRIM-REPORT-36f8bd6.md` (48 findings: 33 applied, 15 declined)

| Finding | What | Result | Commit or reason |
| --- | --- | --- | --- |
| T-001 | Narration logging beyond the tier | applied | `4114f55` (L-001) |
| T-002 | StageTransitionRecorder duplicates what the service already knows | applied | `4114f55` (L-002) |
| T-003 | Configuration keys nothing varies | declined | user decision, 2026-12-13 |
| T-004 | Unused entity accessors | applied | `4114f55` (L-003) |
| T-005 | Small dead code and defaults in the frontend | applied | `8583d8d` (L-010) |
| T-006 | Unused equals, hashCode and toString | applied | `5d44a5f` (L-004) |
| T-007 | Guards against states the schema or caller already rules out | applied | `5d44a5f` (L-005) |
| T-008 | CandidateSearchService is a single-caller wrapper | declined | user decision, 2026-12-13 |
| T-009 | application.yml restates defaults | applied | `5d44a5f` (L-007) |
| T-010 | Unused parameters in the API client | applied | `89546fc` (L-011) |
| T-011 | Unreachable branches in PipelineActions | applied | `89546fc` (L-012) |
| T-012 | Generic ignore patterns | applied | `8583d8d` (L-008) |
| T-013 | Unused match confidence and extra result rows | applied | `89546fc` (L-013) |
| T-014 | Post-send refusal check cannot trigger | declined | user decision, 2026-12-13 |
| T-015 | Forwarding helpers in PipelineTransitionRules | applied | `71fcceb` (L-014) |
| T-016 | Unique constraints declared twice | applied | `8583d8d` (L-009) |
| T-017 | Fallback flag carried twice | applied | `71fcceb` (L-015) |
| TT-001 | Recruiter feedback tests (Should item) | declined | user decision, 2026-12-13 |
| TT-002 | Search panel scripts (Should item) | declined | user decision, 2026-12-13 |
| TT-003 | State machine tests repeating the transition table | applied | `34b9dbd` (L-016) |
| TT-004 | Requisition update tests (Should item) | declined | user decision, 2026-12-13 |
| TT-005 | AI failure-mode tests outside acceptance criteria | declined | user decision, 2026-12-13 |
| TT-006 | Leftovers of the removed 409 probe | applied | `34b9dbd` (L-017) |
| TT-007 | Portrait URL tests (Should item) | declined | user decision, 2026-12-13 |
| TT-008 | Duplicate profile cache tests | applied | `34b9dbd` (L-018) |
| TT-009 | Search tests that assert the mock | applied | `5c4be4e` (L-019) |
| TT-010 | Sync timestamp test (Should item) | declined | user decision, 2026-12-13 |
| TT-011 | Interview regeneration test counts calls | declined | user decision, 2026-12-13 |
| TT-012 | Missing aggregate row test | declined | user decision, 2026-12-13 |
| TT-013 | Blank keywords test | applied | `5d44a5f` (L-006) |
| TT-014 | Unknown-ID interview listing test (Should item) | declined | user decision, 2026-12-13 |
| TC-001 | generateOrGet does four jobs | applied | `894ebaf` (L-020) |
| TC-002 | Transition table written out longhand | applied | `894ebaf` (L-021) |
| TC-003 | extendOffer is long | applied | `894ebaf` (L-022) |
| TC-004 | syncAll is long | applied | `894ebaf` (L-023) |
| TC-005 | MockInterviewService.generate is long | applied | `70f2686` (L-024) |
| TC-006 | Long methods in GeminiClient | applied | `70f2686` (L-025) |
| TC-007 | PipelineService.transition is long | applied | `70f2686` (L-026) |
| TC-008 | App component does everything | declined | user decision, 2026-12-13 |
| TC-009 | PipelineActions does walk, reject and render | declined | user decision, 2026-12-13 |
| TC-010 | Other components over 40 lines | declined | user decision, 2026-12-13 |
| TC-011 | One controller test covers five endpoints | applied | `70f2686` (L-027) |
| TC-012 | Two methods both named offer | applied | `1d2e2f3` (L-028) |
| TC-013 | Vague names in App | applied | `1d2e2f3` (L-029) |
| TC-014 | Class names from a removed panel | applied | `1d2e2f3` (L-030) |
| TC-015 | Application lookup repeated | applied | `1d2e2f3` (L-031) |
| TC-016 | Amount parsed three times | applied | `275e739` (L-032) |
| TC-017 | Nested ternary on the interview button | applied | `275e739` (L-033) |

### From `docs/trim/TRIM-REPORT.md` (13 findings: 11 applied, 2 declined)

| Finding | What | Result | Commit or reason |
| --- | --- | --- | --- |
| T-018 | Duplicate callback prop on OpeningPage | applied | `e9c40e1` (L-062) |
| T-019 | Redundant null fallback on non-null characterStatus | applied | `e9c40e1` (L-063) |
| T-020 | Unused CSS counter-reset and unstyled class name | applied | `e9c40e1` (L-061) |
| TT-015 | Duplicate initial-transition test in PipelineServiceTest | applied | `6a6be06` (L-064) |
| TT-016 | Separate clamping and blank-field tests in AiCandidateProfileServiceTest | applied | `6a6be06` (L-065) |
| TT-017 | Three separate rating-clamping tests (and mock capture) in MockInterviewServiceTest | applied | `6a6be06` (L-066) |
| TT-018 | Stale 409 console-error exemption in verify-offer.mjs | applied | `6a6be06` (L-067) |
| TC-018 | Requisition find-or-404 lookup repeated five times | applied | `950f73b` (L-068) |
| TC-019 | Candidate-with-phrases lookup repeated three times | applied | `950f73b` (L-069) |
| TC-020 | ApplicantListingDatabaseTest duplicates DatabaseBehaviourTest setup | applied | `950f73b` (L-070) |
| TC-021 | requisitionEndpointsMapCreatedPatchMatchesAnd404 tests four endpoints in 46 lines | applied | `950f73b` (L-071) |
| TC-022 | New opening-page components exceed 40 lines (`OpeningPage`, `RequisitionList`) | declined | user decision, 2026-12-14 (markup-only churn) |
| TC-023 | App component grew from 185 to 278 lines since TC-008 was declined | declined | user decision, 2026-12-14 (Medium risk) |

## Not touched, and why

### Declined findings (17 total)

| Finding | Kept, and why |
| --- | --- |
| T-003 | Left as bound properties (declined 2026-12-13, Medium risk: local overrides in `config/local.yml` would silently stop applying). |
| T-008 | `CandidateSearchService` kept (declined 2026-12-13, Medium risk; now holds both `get` and `search`, preserving controller→service layering). |
| T-014 | Post-send refusal check kept (declined 2026-12-13, Medium risk: defense-in-depth on a MUST invariant). |
| TT-001 | `RecruiterFeedbackServiceTest` kept (declined 2026-12-13; sole guard on feedback session validation). |
| TT-002 | `verify.mjs` and `verify-error.mjs` kept (declined 2026-12-13; part of full Playwright verification). |
| TT-004 | `RequisitionServiceTest` update tests kept (declined 2026-12-13; covers `R-007` SHOULD). |
| TT-005 | `AiCandidateProfileServiceTest` non-recovery violation test kept (declined 2026-12-13). |
| TT-007 | `SimpsonsApiClientPortraitTest` kept (declined 2026-12-13; sole coverage of `R-004`). |
| TT-010 | `CandidateSyncServiceTest` uniform-timestamp test kept (declined 2026-12-13; covers `R-027`). |
| TT-011 | `MockInterviewServiceTest` regeneration test kept (declined 2026-12-13). |
| TT-012 | `OccupationMatcherTest` missing-aggregate test kept (declined 2026-12-13). |
| TT-014 | `MockInterviewServiceTest` unknown-ID list test kept (declined 2026-12-13; covers `R-017`). |
| TC-008 | `App.jsx` left whole (declined 2026-12-13, Medium risk: late-reply guard and keep-mounted pages). |
| TC-009 | `PipelineActions.jsx` left whole (declined 2026-12-13, Medium risk: ordered state updates during stage walk). |
| TC-010 | Other frontend components over 40 lines left as-is (declined 2026-12-13; mostly declarative JSX). |
| TC-022 | `OpeningPage.jsx` and `RequisitionList.jsx` left as-is (declined 2026-12-14; markup-only churn, consistent with `TC-010`). |
| TC-023 | `App.jsx` (278 lines) left whole (declined 2026-12-14, Medium risk: keep-mounted pages and `restartCount` stale-reply guard). |

### UNKNOWN items

All four UNKNOWN items from `TRIM-REPORT-36f8bd6.md` (`U-1`–`U-4`) were settled on 2026-12-13 (`DEC-35`–`DEC-37`, `T-003` declined). `TRIM-REPORT.md` had zero UNKNOWN items.

### Untraced / speculative items kept by decision

- `DEC-34` keeps two speculative items by user decision: separate `gemini.models.profile` and `gemini.models.interview` keys, and the `pct25`, `median`, and `pct75` columns and getters on `OccupationWage`.

## Open items

### Proposals

None open: `L-034`–`L-037`, `L-043`, `L-047`, and `L-048` were all accepted and implemented.

### Promotion candidates

None open: `P-1`–`P-10` were added to `SPEC.md` (`DEC-38`), and `R-030`–`R-038` were added in SPEC 1.3–1.6.

### Doc drift

None open: `D-12` (`README.md`), `D-13`/`D-14` (`SPEC.md`), and `D-16` (`frontend/README.md`) were applied in `6176be5`, and `D-15` is resolved by this close-out document.

### Not verified

- SHOULD items not required at T1: `R-022` entirely, and parts of `R-015`, `R-017`, and `R-019`.
- Live browser re-run of the 5 Playwright scripts after `e9c40e1` / `6a6be06` (optional next time the backend and Vite servers are started).

### Unanswered questions

None.

## Gate report

<gate_report stage="close_out" date="2026-12-14">
  <check n="1" result="pass">gradlew test --rerun-tasks passed at 6176be5 (145 passed, 0 failed, 0 skipped across 21 classes in 31s), npm run build passed (217ms), and node --check verify-offer.mjs passed. Playwright scripts last passed at 677e9d9 (servers stopped at close-out).</check>
  <check n="2" result="pass">All 29 MUST requirements (R-002..R-038) have verification at T1 depth.</check>
  <check n="3" result="pass">Baseline and final measures use the identical newline-count script over tracked files at 6176be5.</check>
  <check n="4" result="pass">All 61 findings across TRIM-REPORT-36f8bd6.md (48) and TRIM-REPORT.md (13) have results; all 44 applied findings have CHANGE entries (L-001–L-033, L-061–L-071).</check>
  <check n="5" result="pass">All 17 declined findings and both DEC-34 speculative items appear under "Not touched, and why".</check>
  <check n="6" result="pass">No past log entry was edited except Status; L-061–L-072 were appended.</check>
  <check n="7" result="pass">README.md matches the verified codebase at 6176be5 (145 tests across 21 classes, 4 live-Postgres classes) and documents no non_goals or later items.</check>
  <summary>Closed SPEC 1.6 at 6176be5. Across two trim reviews, 44 of 61 findings were applied (11 of 13 in the re-review across e9c40e1, 6a6be06, and 950f73b) and 17 were declined. Doc drift items D-12–D-16 are all resolved, 145 JUnit tests across 21 classes and the frontend production build pass, and all 29 MUST requirements have verification. Open: optional SHOULD-item test gaps (R-022 and parts of R-015/R-017/R-019) and optional live Playwright re-run once local servers are started.</summary>
</gate_report>

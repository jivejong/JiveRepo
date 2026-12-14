# Close-out: SpringfieldTalentPipeline

Date: 2026-12-14
SPEC version: 1.5
Tier: T1

## Baseline vs final

Baseline is commit `5ae5271` (2026-12-13). Final is commit `9d62399` plus the two startup tests, commit
"test: cover startup without a password or Gemini key".

| Check | Baseline | Final |
| --- | --- | --- |
| `gradlew test --rerun-tasks` | 116 passed, 0 failed, 17 s | 138 passed, 0 failed, 29 s |
| `npm run build` | passed, under 1 s | passed, under 1 s |
| `npm run verify` | passed, 3 s | 14 checks passed, 2 s |
| `npm run verify:error` | passed, 2 s | passed, 1 s |
| `npm run verify:flow` | passed, 11 s | 40 checks passed, 11 s |
| `npm run verify:offer` | passed, 21 s | 17 checks passed, 19 s |
| `npm run verify:recruiting` | did not exist | 25 checks passed, 16 s |
| Coverage | not measured | not measured |

The middle column below is `acece41`, the last trim change. What came after it is requested work: the
features R-030 to R-036, the port change, and the tests for the coverage gaps.

| Measure | Baseline | After trim | Final |
| --- | --- | --- | --- |
| Source lines | 6054 | 5840 | 6365 |
| of which main Java | 4878 | 4710 | 4804 |
| of which frontend JS/JSX and Vite config | 1073 | 1042 | 1460 |
| of which `application.yml` and `data.sql` | 103 | 88 | 101 |
| Test lines | 2751 | 2589 | 3402 |
| of which `src/test` | 2152 | 2029 | 2601 |
| of which `frontend/scripts` | 599 | 560 | 801 |
| Test-to-implementation ratio | 45% | 44% | 53% |
| Source files (Java, frontend, resources) | 79 (63, 13, 3) | 78 (62, 13, 3) | 82 (62, 17, 3) |
| Test files (`src/test`, scripts) | 21 (17, 4) | 21 (17, 4) | 26 (21, 5) |
| Tracked files | 131 | 131 | 140 |
| Dependencies (Gradle, npm) | 13 (8, 5) | 13 (8, 5) | 13 (8, 5) |
| Deepest call chain | 6 | 8 | 8 |
| Deepest inheritance chain | 1 | 1 | 1 |

All three columns use the baseline's method (newline counts over tracked files; seed SQL, CSS and HTML
excluded). The counting script reproduces the baseline figures exactly. The call chain grew by two
because TC-001 and TC-006 split long methods. The test run is slower at the end mostly because one test
starts the application in a second JVM. The browser scripts ran at `9d62399`; no application code has
changed since.

## Requirement coverage

Names are JUnit tests unless they end in `.mjs`, which are Playwright scripts under `frontend/scripts`.

| R-ID | Priority | Verified by | Result |
| --- | --- | --- | --- |
| R-001 | SHOULD | Command: `curl /actuator/health` gives `UP` with database details; `/actuator/env` and `/actuator/info` give 404 | pass |
| R-002 | MUST | CandidateSyncServiceTest: walksEveryPageAndCountsCreatesAndUpdates, skipsAnUnreachablePageAndKeepsGoing, abortsWhenTheVeryFirstPageCannotBeFetched, isolatesOneBadRecordInsteadOfFailingTheBatch, countsEveryFailureButDetailsAtMostFifty; CandidateUpserterTest.anUpdateKeepsTheOriginalImportTime; WebControllersTest.candidateSearchAndSyncMapSuccessAndUpstreamFailure | pass (a) |
| R-003 | MUST | CharacterStatusTest: mapsEveryStatusTheLiveApiReturns, fallsBackToUnknownRatherThanFailingTheRecord, isCaseAndWhitespaceInsensitive | pass (b) |
| R-004 | SHOULD | SimpsonsApiClientPortraitTest: resolvesAgainstTheConfirmedCdnBase, doesNotDoubleUpSlashes, returnsNullWhenTheCandidateHasNoPortrait | pass |
| R-005 | MUST | CandidateSearchServiceTest: anAbsentOrBlankQueryListsTheWholePool, aQuerySearchesNameAndOccupationWithTheSameTerm, queriesAreTrimmedBeforeMatching; DatabaseBehaviourTest: candidatesComeBackSortedByName, searchTermsAreMatchedLiterally; WebControllersTest.theCandidateListOmitsCatchphrasesAndTheProfileIncludesThem | pass |
| R-006 | MUST | WebControllersTest: requisitionEndpointsMapCreatedPatchMatchesAnd404, requisitionsMapARejectedCreateAKnownIdAndBothListings; RequisitionServiceTest: createRejectsMissingKeywords, createRejectsABlankTitle | pass |
| R-007 | SHOULD | RequisitionServiceTest: changingKeywordsMovesTheStalenessClock, resubmittingIdenticalKeywordsDoesNotMoveTheClock, whitespaceOnlyDifferencesAreNotAChange, editingOtherFieldsLeavesKeywordsAndTheirClockAlone, omittedFieldsAreLeftAlone, blankKeywordsAreRejectedRatherThanBreakingMatching, blankTitleIsRejected | pass |
| R-008 | MUST | RequisitionMatchingServiceTest: clampsLimitBetweenOneAndMaxResultsCap, unknownRequisitionThrowsNotFound; DatabaseBehaviourTest.matchesAreOrderedByRankThenName | pass |
| R-009 | MUST | PipelineServiceTest: createsApplicationOnOpenRequisitionAndSeedsInitialTransition, theFirstAuditRowHasNoFromStage, anUnknownCandidateOrRequisitionIsNotFound, rejectsApplicationForFilledOrCancelledRequisition, duplicateActiveOrHiredApplicationIsBlockedWithConflict, allowsReapplicationAfterRejectedOrWithdrawn; WebControllersTest: applicationTransitionConflictReturnsReachableStagesAndDuplicateReturns409, unknownApplicationsAre404AndAMissingStageIs400 | pass |
| R-010 | MUST | PipelineStateMachineConfigTest.machineMatchesTheDocumentedTable | pass |
| R-011 | MUST | PipelineServiceTest: validTransitionUpdatesStageAndRecordsAuditRow, skippedOrTerminalTransitionThrowsInvalidTransitionWithoutWritingAuditRow, transitioningAnUnknownApplicationIsNotFound; WebControllersTest: applicationTransitionConflictReturnsReachableStagesAndDuplicateReturns409, unknownApplicationsAre404AndAMissingStageIs400 | pass |
| R-012 | MUST | WebControllersTest: applicationDetailAndHistoryReturnTheStoredRows, unknownApplicationsAre404AndAMissingStageIs400; PipelineServiceTest.historyForUnknownApplicationThrowsNotFound; DatabaseBehaviourTest.historyIsReturnedOldestFirst | pass |
| R-013 | MUST | GeminiPropertiesTest: bindsApiKeyFromConfiguration, reportsNotConfiguredWhenKeyIsAbsent; StartupWithoutGeminiKeyTest.theApplicationStartsAndServesTheOtherEndpoints | pass |
| R-014 | MUST | AiCandidateProfileServiceTest: generatesWhenNoProfileExists, secondCallWithoutKeywordChangeDoesNotHitTheModel, regeneratesWhenTargetKeywordsChangedAfterTheProfileWasGenerated, refreshRegeneratesEvenWhenTheCacheIsFresh, blankBioFromModelIsRejectedBeforePersistence, blankFitRationaleFromModelIsRejectedBeforePersistence, aConcurrentGenerationLosingTheInsertRaceReturnsTheWinnersProfile, aConstraintViolationWithNothingToRecoverStillPropagates; WebControllersTest.aiProfileEndpointsMapAMissingProfileAndAGeneratedOne | pass (d) |
| R-015 | SHOULD | WebControllersTest.aiProfileEndpointsMapAMissingProfileAndAGeneratedOne (the 404 only) | partial: the cached 200 is not tested |
| R-016 | MUST | MockInterviewServiceTest: storesEveryTurnAndTheAssessment, turnsAreRenumberedSequentiallyEvenIfTheModelMisnumbersThem, turnsMissingAQuestionOrAnswerAreDropped, aFailedGenerationIsRecordedRatherThanVanishing, anInterviewWithNoUsableTurnsIsAFailureNotAnEmptySuccess, regeneratingAlwaysCreatesAnotherSessionRatherThanReplacingOne; WebControllersTest: aGeneratedMockInterviewIsReturnedAsCreated, mockInterviewEndpointsMapUpstreamFailureAndAStoredSession | pass (d) |
| R-017 | SHOULD | WebControllersTest.mockInterviewEndpointsMapUpstreamFailureAndAStoredSession; MockInterviewServiceTest.listingInterviewsForUnknownApplicationIsRejected | partial: list order is not tested |
| R-018 | MUST | GeminiClientTest: unconfiguredApiKeyFailsBeforeSendingRequest, sendsAStrictSchemaRequestWithLowReasoningEffortAndTheDefaultModel, parsesStructuredReplyAndReturnsTokenUsage, retriesOn429HonouringFractionalAndCappedRetryAfter, exhaustsRetriesWithExponentialBackoffWhenRetryAfterAbsent, failsFastOnNon429HttpError, throwsGeminiExceptionWhenReplyCannotBeParsed | pass (b) |
| R-019 | SHOULD | RecruiterFeedbackServiceTest; WebControllersTest.feedbackEndpointReturnsTheCreatedRating | partial: list order is not tested |
| R-020 | MUST | DatabaseBehaviourTest: bothFullTextIndexesExist, runningTheStartupScriptsAgainClosesHiredRequisitionsAndKeeps831WageRows | pass |
| R-021 | MUST | OfferServiceTest; OccupationMatcherTest; WebControllersTest.offerEndpointReturnsTheDecisionAndNewStage; verify-offer.mjs | pass |
| R-022 | SHOULD | none | not verified |
| R-023 | MUST | verify-stage-b.mjs, including "a reply arriving after New requisition is ignored" | pass |
| R-024 | MUST | verify-stage-b.mjs: "offer accepted and stage is HIRED", "Reject on the decision page goes straight to REJECTED"; verify-offer.mjs: "decision is DECLINED" | pass |
| R-025 | SHOULD | verify.mjs; verify-error.mjs | pass |
| R-026 | MUST | GeminiClientTest.sendsAStrictSchemaRequestWithLowReasoningEffortAndTheDefaultModel; GeminiPropertiesTest.defaultsToTheModelsChosenInAiFeaturesDoc | pass |
| R-027 | SHOULD | CandidateSyncServiceTest.stampsEveryRecordInOneRunWithTheSameTimestamp | pass |
| R-028 | MUST | AiCandidateProfileServiceTest: aScoreOutsideTheDocumentedRangeIsClamped, aNegativeScoreIsClampedToZero; MockInterviewServiceTest: anOutOfRangeRatingIsClamped, aRatingBelowTheRangeIsRaisedToOne, aMissingRatingStaysEmpty | pass |
| R-029 | MUST | StartupWithoutDatabasePasswordTest.startupFails | pass (c) |
| R-030 | MUST | WebControllersTest.theCandidateListOmitsCatchphrasesAndTheProfileIncludesThem; CandidateSearchServiceTest.anUnknownCandidateIdIsNotFound | pass |
| R-031 | MUST | DatabaseBehaviourTest.openRequisitionsAreListedNewestFirst; WebControllersTest.requisitionsMapARejectedCreateAKnownIdAndBothListings; PipelineServiceTest.hiredNamesAreGroupedByRequisition | pass |
| R-032 | MUST | PipelineServiceTest: hiringMarksTheRequisitionFilled, rejectingLeavesTheRequisitionOpen; DatabaseBehaviourTest.runningTheStartupScriptsAgainClosesHiredRequisitionsAndKeeps831WageRows | pass |
| R-033 | MUST | verify-recruiting.mjs: "Fill opens that requisition", "a deleted requisition stays gone after a reload", "with the name of who was hired" | pass |
| R-034 | MUST | verify-recruiting.mjs: "profile shows the occupation", "adding goes straight to the fit score" | pass |
| R-035 | MUST | verify-recruiting.mjs: "reject returns to the requisition", "reject returns to that requisition", "no reject once hired" | pass |
| R-036 | MUST | verify-recruiting.mjs: "search sits above the open and closed lists", the four hide and show checks, "a hidden list stays hidden after visiting a requisition" | pass |

- (a) Per-record isolation is tested with a mocked upserter, not a real transaction.
- (b) The log line the requirement mentions is not asserted.
- (c) The test proves startup fails with nothing configured. It would not notice a hardcoded default that
  happened to be wrong for this database.
- (d) The separate commit boundaries (`REQUIRES_NEW`) are not exercised against a database.

## Trim results

`docs/trim/TRIM-REPORT.md` is the only trim report. 48 findings: 33 applied, 15 declined, none blocked,
deferred or unknown.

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

## Not touched, and why

### Declined findings

All 15 were declined by the user on 2026-12-13. No separate reason was recorded, so the second column
is what the report said about each.

| Finding | Kept, and the report's note |
| --- | --- |
| T-003 | Left as bound properties. The report rated removal Medium risk: a local override would silently stop applying. |
| T-008 | Service kept. The report rated inlining Medium risk, to save about 34 lines. |
| T-014 | Check kept. The report rated removal Medium risk: defence in depth on a MUST invariant. |
| TT-001 | Tests kept. They are the only guard on the feedback session check (P-2). |
| TT-002 | Scripts kept. Dropping them would leave fewer suites than the decided full Playwright run. |
| TT-004 | Tests kept. They cover a SHOULD item (R-007). |
| TT-005 | Test kept. It covers a failure mode outside R-014's acceptance criteria. |
| TT-007 | Tests kept. They are the only coverage of R-004. |
| TT-010 | Test kept. It covers a SHOULD item (R-027). |
| TT-011 | Test kept. The report classed it as asserting calls to a mock. |
| TT-012 | Test kept. It covers a failure mode outside R-021's acceptance criteria. |
| TT-014 | Test kept. It covers a SHOULD item (R-017). |
| TC-008 | Component left whole. The report rated a split Medium risk: the late-reply guard and keep-mounted pages are easy to break. |
| TC-009 | Component left whole. The report rated a split Medium risk: order of state updates during the stage walk. |
| TC-010 | Components left as they are. The report called this lowest priority and leaving them reasonable. |

### UNKNOWN items from the report

All four were settled by user decisions on 2026-12-13.

| Item | Outcome |
| --- | --- |
| U-1 HIRED re-application | HIRED blocks it (DEC-35); no code change. |
| U-2 Unknown application ID | 404 (DEC-36); no code change. |
| U-3 `usedFallbackOccupation()` | Kept (DEC-37). |
| U-4 Local config overrides | Closed: it mattered only to T-003, which was declined. |

### Untraced code

- DEC-34 keeps two speculative items by user decision: the separate profile and interview model keys,
  and the `pct25`, `median` and `pct75` wage columns.
- Code added after the trim traces to R-030 to R-036 in the log. No second untraced-code review was
  run over it.

## Open items

### Reported, not reproduced

- On step 2, opening a candidate's profile was reported to change their status to applied. In a browser,
  View profile sent only reads and no button label changed. Waiting on the steps to reproduce it.

### Proposals

- L-043: a comment in `verify-error.mjs` case A misnames what it simulates.
- L-047: an application in progress cannot be resumed from the UI.

### Promotion candidates

None open: P-1 to P-10 were added to SPEC.md (DEC-38).

### Doc drift

- SPEC.md component evidence has old test counts: CandidateSyncServiceTest (says 5, is 6),
  RequisitionServiceTest (8, is 9), PipelineStateMachineConfigTest (12, is 7),
  AiCandidateProfileServiceTest (11, is 10), MockInterviewServiceTest (8, is 10).
- SPEC.md still lists the deleted `StageTransitionRecorder.java` as a component.
- SPEC.md evidence line numbers are stale, and do not name the newest tests.
- README.md says a sync takes "roughly 20 seconds" in one place and "~20–30s" in two others; the log
  records 28.0 s and 30.7 s. The number is unchanged pending a decision (D-9).
- README.md "Data model" has missing spaces around backticks in three places. This predates the trim.

### Not verified

- SHOULD items, which T1 does not require: R-022 entirely, and parts of R-015, R-017 and R-019.

### Unanswered questions

- Do any `job_application` rows from before `8b80429` have a NULL `version`, which could make their next
  transition fail? Not checked: `SELECT count(*) FROM job_application WHERE version IS NULL;`
- Which sync duration should the README state?

## Gate report

<gate_report stage="close_out" date="2026-12-14">
  <check n="1" result="pass">138 Java tests passed with the two startup tests added. The build and all five Playwright scripts passed at 9d62399, and no application code has changed since.</check>
  <check n="2" result="fixed">All 27 MUST requirements now have verification; tests were added for the clauses that had none (L-052, L-056).</check>
  <check n="3" result="pass">One script measured all three columns and reproduced the baseline. Call chains were traced by hand, as at baseline.</check>
  <check n="4" result="pass">All 48 findings have a result; the 33 applied ones are L-001 to L-033.</check>
  <check n="5" result="pass">All 15 declined findings are listed under "Not touched, and why".</check>
  <check n="6" result="pass">The log's history since baseline removes only Status lines.</check>
  <check n="7" result="fixed">README.md gained the Node.js prerequisite. Endpoints, configuration, commands, entity and test counts and the health example match the code. One earlier sentence naming two non-goals as unbuilt is kept. Measured upstream and model figures were not re-measured.</check>
  <summary>Closed: 33 of 48 findings applied, each with a CHANGE entry, and 15 declined. The suite is green, and all 27 MUST requirements have verification. The close-out added tests for the clauses that had none, and the README gained the Node.js prerequisite. Open: an unreproduced profile bug report; two proposals (L-043, L-047); stale test counts and references in SPEC.md; the sync duration in the README; and the unchecked question of NULL version rows.</summary>
</gate_report>

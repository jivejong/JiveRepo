# Close-out: chuck-norris-vs-the-world

Date: 2026-12-05
SPEC version: 0.2
Tier: T1

## Baseline vs final

Baseline: `docs/trim/BASELINE.md` (commit `84346f3`). Final: HEAD `56b9732` plus the close-out files, measured the same way.

| Measure | Baseline | Final |
|---|---|---|
| Tests passed / failed / skipped | 57 / 0 / 0 | 52 / 0 / 0 |
| Test run time (runner duration) | 400 ms | 350 to 391 ms (3 runs) |
| Command wall time | 6.6 s (included the first build) | 3.4 s (incremental build); not comparable |
| Coverage | not measured | not measured (no tool referenced) |
| Source lines (.cs, .razor) | 1,854 | 1,719 |
| CSS lines | 271 | 271 |
| Test lines | 897 | 886 |
| Test-to-source ratio | 48.4% | 51.5% (cap 35%, deviation L-049) |
| Source files / test files | 29 / 11 | 27 / 12 |
| Project files (excluding docs/trim) | 59 | 58, or 59 with this file |
| Package references | 5 (2 production, 3 test) | 5 |
| Deepest call chain | 8 | 9 (split of the record builder, TC-003) |
| Own base classes | none | 1 (`DashboardComponent`, TC-002) |

The ratio rose: source shrank by 135 lines and tests by 11, because the tests for Should requirements were kept on the user's decision (U-002).

## Requirement coverage

Result is the suite at HEAD: 52 passed, 0 failed. Test names are in `tests/ChuckNorrisVsTheWorld.Tests`.

| R-ID | Priority | Verified by | Result |
|---|---|---|---|
| R-001 | must | `IngestAndChartTests.R001_IngestLoadsEverySeedRowAndChartTotalsN` | pass |
| R-002 | must | `IngestAndChartTests.R002_SecondIngestStopsWithAlreadySeededMessageAndUnchangedCount` | pass |
| R-003 | must | `IngestAndChartTests.R003_SeededRecordsStartWithZeroChallengeCount` | pass |
| R-004 | must | `SubmissionTests.R004_EmptyOrWhitespaceNameReturnsErrorWithoutDbChange`, `SubmissionTests.R004_R005_ExactNormalizedMatchReturnsExistingOutcomeWithoutInsert` | pass |
| R-005 | must | `SubmissionTests.R004_R005_ExactNormalizedMatchReturnsExistingOutcomeWithoutInsert`, `EmbeddingAndMatcherTests.R005_R006_SemanticCosineMatchesAtOrAboveThresholdAndMissesBelow` | pass |
| R-006 | must | `SubmissionTests.R006_MatchIncrementsChallengeCountAndPersistsAcrossRestart`, `EmbeddingAndMatcherTests.R005_R006_SemanticCosine...` | pass |
| R-007 | must | `MissGenerationTests.R007_R010_R011_R028_MissGeneratesValidRecordPersistsAndNotifiesDashboard` | pass; a typed description on a new opponent is untested (L-052) |
| R-008 | must | `RecordValidatorTests.R008_InvalidSchemaFieldFailsWithFieldName`, `MissGenerationTests.R008_R009_InvalidOrForbiddenGeneratedRecordIsRejectedWithoutWriteOrRetry` | pass; scope narrowed to model-generated fields (L-048) |
| R-009 | must | `RecordValidatorTests.R009_ForbiddenWordFailsDominanceCheck`, `MissGenerationTests.R008_R009_InvalidOrForbidden...` | pass |
| R-010 | must | `MissGenerationTests.R007_R010_R011_R028_...` (record stored, found after reopening the database) | pass |
| R-011 | must | `MissGenerationTests.R007_R010_R011_R028_...` (change notification fires, stored counts rise) | pass at the notification and data level; component re-render has no committed test (accepted gap) |
| R-012 | must | `ProfileTests.R012_R013_R014_GetProfileStatsReturnsTotalsFastestAndMostFrequentWithTieBreakers` | pass |
| R-013 | must | same test (lowest time, earlier date on a tie) | pass |
| R-014 | must | same test (most frequent method, alphabetical on a tie) | pass |
| R-015 | must | `ProfileTests.R015_R016_R017_R018_R019_ProfileAssetsEnforceFixedInvariantsAndStartingSet` | pass |
| R-016 | must | same test, `RebuildTests.R029_R030_R016_R017_ValidRebuildReplacesLoreAndDynamicProfilePreservingFixedInvariants` | pass |
| R-017 | must | same two tests | pass |
| R-018 | must | `ProfileTests.R015_R016_R017_R018_R019_...` (starting entries present) | pass; "cannot be edited in the app" is true by construction, with no edit control, and not tested |
| R-019 | must | `ProfileTests.R015_R016_R017_R018_R019_...` | pass |
| R-020 | must | `LoreTests.R020_StripReferenceTagsRemovesAllTagFormsAndPreservesLineBreaks`, `LoreTests.R020_GetDisplayLoreReturnsRepoLoreWithoutReferenceTags` | pass |
| R-021 | must | `IngestAndChartTests.R021_CategoryChartCountsAllSevenCategoriesIncludingZeros` | pass |
| R-022 | should | `JokeSourceTests.R022_R028_UsableJokeEnrichesAndPersistsAsApiCanon`, `JokeSourceTests.R022_R023_R025_ExcludedOrFailedJokeSourceFallsBackSilentlyToGeneration` | pass |
| R-023 | should | `JokeSourceTests.R022_R023_R025_...` (explicit mode) | pass |
| R-024 | should | `JokeSourceTests.R024_JokeBasedRecordFailingDominanceCheckIsRejectedWithoutWrite` | pass |
| R-025 | should | `JokeSourceTests.R022_R023_R025_...` (blocked mode) | pass |
| R-026 | should | `AnalyticsChartTests.R026_GetDefeatsByYearGroupsAndOrdersAscending` | pass |
| R-027 | should | `AnalyticsChartTests.R027_GetTimeToDefeatBucketsEnforcesHalfOpenAndUpperClosedBoundaries` | pass |
| R-028 | should | `IngestAndChartTests.R028_SeededRecordsCarryCanonicalSeedSourceTag`, `JokeSourceTests.R022_R028_...`, `MissGenerationTests.R007_R010_R011_R028_...` | pass |
| R-029 | should | `RebuildTests.R029_R030_R016_R017_ValidRebuildReplacesLoreAndDynamicProfilePreservingFixedInvariants` | pass |
| R-030 | should | same test | pass |
| R-031 | should | `RebuildTests.R031_RebuildAbortsWithoutWritingOnMissingReferenceIdOrDominanceFailure` | pass |
| R-032 | must | no automated test. Live runs: L-007 (5 trials, 1,513 to 1,913 ms), L-014 (1,495 ms), L-017 (1,690 ms). HTTP timeouts: 3 s joke source, 25 s per Gemini call | accepted gap (user decision 2026-12-05) |

## Trim results

No earlier `TRIM-REPORT-*.md` exists. Hashes are in the `trim:` commit messages on `main`.

| Finding | Result | Commit or reason |
|---|---|---|
| T-001 interfaces inlined | applied | `a5a5012` |
| T-002 file-exists checks | applied (null-JSON check kept, user decision) | `3275b87` |
| T-003 cancellation tokens | applied | `bbdeaf2` |
| T-004 test-only store surface | applied (Medium, user approved) | `838922f` |
| T-005 IContentStore | applied | `a84985c` |
| T-006 chart total badges | applied | `a52773c` |
| T-007 ValidationResult fields | applied | `c2cdebe` |
| T-008 unused imports | applied | `74ab94b` |
| T-009 unreachable guards | applied | `260b29a` |
| T-010 unused ingest count | applied | `4ac4544` |
| T-011 data protection provider | declined | Medium risk; the user approved T-004 and T-013 only |
| T-012 schema checks on set fields | applied | `7b79eb9` |
| T-013 launch folder | applied, changed from the report: project folder instead of repo root (user decision) | `633d31b` |
| TT-001 call-count test | applied | `dea52ac` |
| TT-002 validator internals | applied | `7f7e250` |
| TT-003 reflection check | applied | `e397880` |
| TT-004 call-count assertion | applied | `62fcac8` |
| TT-005 duplicate submission test | applied | `a56b14a` |
| TT-006 empty-dataset assertions | applied | `6c584d1` |
| TT-007 orphan validator rows | applied with T-012 | `7b79eb9` |
| TC-001 shared SVG helpers | applied | `bd8d169` |
| TC-002 shared refresh base component | applied | `46eb82b` |
| TC-003 candidate builder split | applied | `b3b74d2` |
| TC-004 column list constant | applied | `b82c462` |
| TC-005 Program.cs split | applied | `2716e45` |

Changes outside the findings, made on the user's instruction: U-001 tracked the `Data/` folder (`0a99e4d`, L-020), and the intermittent test failure fix (`b828cf9`, L-021). The log commit is `56b9732`.

24 of 25 findings applied; none blocked.

## Not touched, and why

- T-011, `EphemeralDataProtectionProvider` in `Program.cs`: not approved. No document gives a reason for it, and it may silence a key-ring failure on the author's machine, so removing it is untested risk.
- UNKNOWN items U-001 to U-004: all answered. U-001 and U-002 as above, U-003 applied as T-012, U-004 resolved by T-013.
- Code with no R-ID that the review did not flag: the behaviors listed as promotion candidates P-1 to P-5 under Open items.
- The `chucknorris.db` in the repo root is ignored by git and no longer read since T-013. It was not touched.

## Open items

- Open proposals: L-050 (update the vulnerable `SQLitePCLRaw.lib.e_sqlite3`, GHSA-2m69-gcr7-jv3q; the warning appears on every build), L-051 (make the `Embedding` column required), L-052 (test a typed description on a new opponent).
- Accepted gaps: R-032 has no automated test; R-011 has no committed re-render test. A throwaway renderer test passed before and after TC-002 but is not in the repo.
- Deviation L-049: tests are 51.5% of source lines against the 35% cap.
- Promotion candidates, behavior without a requirement: P-1 an exact-name match makes no API call (its only test was removed by TT-001); P-2 the "—" shown for an empty dataset; P-3 the 25 s Gemini timeout; P-4 rebuild aborts on an empty narrative and removes "Roundhouse Kick" from the other signature moves; P-5 the batch size of 100 for embeddings.
- Doc drift: the untracked `Data/` folder (report D-1) is resolved by `0a99e4d`. PLAN S-005 says the cosine threshold comes from config and the code uses a constant; the DESIGN SP-001 note about `batchEmbedContents` is stale because ingest works with it; PLAN S-004 to S-010 name interfaces and fields that no longer exist (deviations L-045 to L-048). PLAN and DESIGN were not edited. The README no longer says "Coming soon".
- Unanswered SPEC questions: the relevance test beyond a challenge count above 3 (C12); who reviews written-back records before training use; keeping Reference in the author's own words with the facts site credited; limiting free-text opponent names; the portrait. The SPEC assumption that the author adds the fixed height, weight, origin and description to Reference as J entries is still open.
- README: the commands, startup address and error paths were checked in a scratch copy; the successful Gemini calls were not run in this review and rest on the live runs logged in L-012, L-014, L-017 and L-019.

## Gate report

<gate_report stage="close_out" date="2026-12-05">
<check n="1" result="pass">Suite green at HEAD: 52 passed, 0 failed, 0 skipped.</check>
<check n="2" result="pass">R-001 to R-031 have named tests; R-032 and the R-011 re-render are accepted gaps by user decision on 2026-12-05.</check>
<check n="3" result="pass">Baseline and final used the same commands and file sets; the wall-clock time is marked not comparable.</check>
<check n="4" result="pass">All 25 findings have a result; each of the 24 applied has a CHANGE entry (L-022 to L-044), and the two non-finding changes have L-020 and L-021.</check>
<check n="5" result="pass">T-011, the only unapplied code finding, is under "Not touched, and why".</check>
<check n="6" result="pass">`git diff 84346f3 HEAD` on the log shows one removed line, L-011 Status open to accepted.</check>
<check n="7" result="pass">README.md matches the code at HEAD and documents no non-goals or later items.</check>
<summary>SPEC 0.2 closed out at T1. 24 of 25 trim findings applied, none blocked; T-011 left because it was not approved. Source fell from 1,854 to 1,719 lines and files from 29 to 27, with the suite green at 52 tests. Test lines are 51.5% of source against a 35% cap, because the user kept the Should-requirement tests (deviation L-049). R-032 and the R-011 re-render have no automated test; both were accepted. Open: three proposals (SQLite package vulnerability, nullable Embedding column, typed-description test), five promotion candidates, and PLAN and DESIGN text that no longer matches the code.</summary>
</gate_report>

## Follow-up addendum (2026-12-06)

Written after the follow-up session. The sections above are unchanged and describe SPEC 0.2 at `74cbd6f`. SPEC is now 0.3 and the suite has 57 tests (52 before).

- Proposals closed: L-050 accepted (`SQLitePCLRaw.lib.e_sqlite3` 3.53.3 pinned, `34b3639`, L-062); L-051 rejected (L-063); L-052 accepted (test added, `61c1fb2`, L-054).
- Promotion candidates: P-1, P-2 and P-4 became R-033, R-034 and R-035 (`7a308b6`, L-056); P-3 and P-5 became DESIGN D-007 and D-008 (L-057, L-058).
- Tests added: R-033 `SubmissionTests.R033_ExactMatchWorksWhileHostedModelIsUnreachable`; R-034 `ProfileTests.R034_EmptyDatasetProfileStatsHaveZeroTotalAndNoFastestOrMethod` (the "—" display is not rendered in a test); R-035 `RebuildTests.R035_RebuildAbortsWithoutWritingOnEmptyNarrative`; R-007's typed description `MissGenerationTests.R004_R007_MissKeepsTypedDescriptionInsteadOfGeneratedOne`.
- Renamed: `RebuildTests.R029_R030_R016_R017_ValidRebuild...` is now `R029_R030_R035_R016_R017_ValidRebuild...`, so the two rows in the coverage table above carry the old name.
- Doc notes: PLAN S-004 to S-010 and S-005 and DESIGN SP-001 carry dated implementation notes (`6e43037`); deviation L-055.
- Test ratio: 960 test lines against 1,719 source lines (55.8%), up from the 51.5% in deviation L-049; the cap is 35%.
- Smoke check, scratch copy of tracked files, dummy API key: build succeeded, `ingest` without an argument exits 1 with usage, `/` and `/lore` return 200, `/reference` and `/Reference.md` return 404, and `chucknorris.db` was created. No live Gemini call was made.
- Still open: R-011 re-render and R-032 have no automated test; the SPEC J-entries assumption and the "blocks nothing" questions are unanswered.

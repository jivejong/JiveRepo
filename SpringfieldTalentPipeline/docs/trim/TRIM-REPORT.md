# Trim report: SpringfieldTalentPipeline

```
Repo HEAD: 36f8bd6 (project files identical to 5c78d2c; 36f8bd6 touches only SuperHeroOps/)
Scope: full
Tier: T1 (docs/KICKOFF/SPEC.md)
SPEC version: 1.0
Log: present (docs/EngineeringLog.md, narrative; no entry meets TR4)
Lines: source 6054, tests 2751, ratio 45% (30% excluding mandated tests)
```

Inputs used: docs/KICKOFF/{SPEC.md, SPEC.audit.md, PLAN.audit-decisions.md}, docs/EngineeringLog.md, README.md, frontend/README.md, docs/*.md (historical), tests, git log, existing test results in build/. Not found: DESIGN.md, PLAN.md, AGENTS.md, ADRs, CHANGELOG, TODO. `config/local.yml` was not read. Tests and build were not run. vulture/knip/ts-prune/depcheck are not installed; grep and two read-only scripts were used.

Lines counted: main Java (4878), frontend JS/JSX and vite config (1073), application.yml and data.sql (103); tests are src/test (2152) and frontend/scripts (599). Seed SQL, CSS and HTML are excluded.

Evidence rule applied: a commit plus the dated `<decisions>` block in SPEC.audit.md (2026-12-13) counts as evidence. The narrative log alone does not.

Paths: `J/` = src/main/java/com/jivejong/springfieldtalentpipeline, `JT/` = src/test/java/com/jivejong/springfieldtalentpipeline, `FE/` = frontend.

## 1. Summary

Read first: **SPEC.md contradicts the recorded decisions and the code in two places** (U-1 HIRED re-application, U-2 404 vs `200 []`). Settle these before any trim that touches PipelineService, PipelineStage or the history/list services.

| Source files (79) | Count |
| --- | --- |
| REQUIRED (whole file) | 77 |
| SUSPECT (whole file) | 2 (T-002, T-008) |

Below file level: 17 SUSPECT findings, 10 EVIDENCED behaviors missing from SPEC, 4 UNKNOWN.

| Tests (116 backend executions, 4 scripts) | Backend | Scripts |
| --- | --- | --- |
| ACCEPTANCE | 76 | 2 |
| Beyond tier (Should item or non-acceptance failure mode) | 27 | 2 |
| REDUNDANT | 7 | 0 |
| COUPLED | 2 | 0 |
| ORPHAN | 1 | 0 |
| Covers EVIDENCED behavior only | 1 | 0 |
| Asserts behavior SPEC contradicts (U-2) | 2 | 0 |

No test names an R-ID (B11); requirements were matched by content.

Estimated removable: **397 lines of source and config** (386 of them in the counted source set), **622 lines of tests**.

Test ratio (B12): 45% overall, 30% excluding the tests mandated by decision FR-001 (offer/, PipelineService, GeminiClient, controllers, contextLoads: 942 lines). No ratio finding. After all TT findings: 38% overall, 21% excluding mandated.

Dependencies: every Gradle and npm dependency is used. No unused imports in 80 Java files. All 10 SPEC `to_delete` items are gone or now in use (U-3).

## 2. Code findings

Ordered by lines removed divided by risk. Apply T-002 before T-014.

### T-001 Narration logging beyond the tier

Location: J/ai/AiCandidateProfileService.java:92,114-118,149-152; J/ai/MockInterviewService.java:77-80,103-107; J/offer/OfferService.java:118-127; J/offer/OccupationMatcher.java:81-86,97; J/pipeline/PipelineService.java:131; J/requisition/RequisitionService.java:89-96; J/candidate/CandidateSyncService.java:42,82-91
What: Info and debug statements narrate successful operations.
Rule: tier (T1 logging beyond requirement)
Why suspect: `log.(info|debug)` sites checked against SPEC; only R-003 (warn) and R-018 (token usage) require logging. Both, and all warn/error logs, are excluded here.
Created by: ec657ed
Blast radius: no callers or tests. Unused `log` fields and imports go too (AiCandidateProfileService, MockInterviewService, OfferService, OccupationMatcher, RequisitionService). Also drops the `changed` local in RequisitionService.
Risk: Low: less console visibility while demoing; no behavior change.
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 65

### T-002 StageTransitionRecorder duplicates what the service already knows

Location: J/pipeline/StageTransitionRecorder.java (whole file, 36 lines); J/pipeline/PipelineService.java:91-92,125-129,179-182
What: A listener buffers (from, to), which always equals the fallback `(current, landed)` after the check at line 109.
Rule: B1, B2
Why suspect: `git grep StageTransitionRecorder` finds only PipelineService. R-011 and DEC-2 require only that PipelineService writes the row. SPEC components marks it "incidental".
Created by: ec657ed
Blast radius: PipelineService.machineAt loses its second parameter; both callers change. README.md:175 and :321 ("written from a state machine listener") need rewording.
Risk: Low: external transitions have one source and target; the fallback already produces them.
Action: delete
If wrongly removed: R-011
Orphan tests: none
Lines: 45

### T-003 Configuration keys nothing varies

Location: J/config/GeminiProperties.java (reasoningEffort, temperature.*, maxCompletionTokens, connectTimeout, readTimeout: 24-40,46-80,102-134); J/config/SimpsonsApiProperties.java (baseUrl, connectTimeout, readTimeout: 10-11,25-35,53-67); src/main/resources/application.yml:52,58-59,69-80
What: Eight fixed values are exposed as bound properties.
Rule: B5; T1 (no config system)
Why suspect: no SPEC requirement asks for these to be configurable. R-026 fixes reasoning_effort at low. The keys that R-002, R-004 and R-013 name (pageDelay, cdnBaseUrl, apiKey, Gemini baseUrl) and DEC-34's models are excluded.
Created by: ec657ed
Blast radius: GeminiClient:59-60,107,109; CandidateProfileGenerator:83; MockInterviewGenerator:96; SimpsonsApiClient:18-21; CandidateSyncService:42. No test sets these keys. SPEC evidence line references into application.yml and both classes go stale.
Risk: Medium: a local override in config/local.yml would silently stop applying (U-4).
Action: simplify (constants at the top of the class that uses each)
If wrongly removed: R-026
Orphan tests: none
Lines: 70

### T-004 Unused entity accessors

Location: J/candidate/Candidate.java:157-159,165-167; J/pipeline/JobApplication.java:99-101; J/pipeline/StageTransition.java:61; J/ai/AiCandidateProfile.java:60; J/ai/MockInterviewTurn.java:50,54-56; J/offer/OfferDecision.java:96
What: Eight getters have no caller.
Rule: B7
Why suspect: member-reference scan and `git grep` for calls and method references on these types return nothing in src/. Entities are mapped to response records, not serialized, and JPA uses field access.
Created by: ec657ed; 8b80429 (getVersion)
Blast radius: none. Fields and columns stay. OccupationWage's percentile getters are excluded (DEC-34).
Risk: Low: a compile error would show any miss.
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 24

### T-005 Small dead code and defaults in the frontend

Location: FE/src/components/FitScore.jsx:29,46-48,55,79; FE/src/components/OfferForm.jsx:38; FE/src/components/PageNav.jsx:17; FE/vite.config.js:18,22; FE/src/components/RequisitionForm.jsx:28; FE/src/components/CandidateSearch.jsx:19-34; FE/src/index.css:138-142
What: Guards, an unset prop, restated defaults, a single-caller useCallback and an unused style rule.
Rule: B1, B2, B4, B5, B7
Why suspect: `forward.disabled` is never set (`git grep "disabled:" FE/src` is empty); no `className="link"` exists; `requisitionTitle` is always set (App.jsx:51); `onBeforeSubmit` is always passed (PipelineActions.jsx:89); 5173 is Vite's default; the vite comment says changeOrigin is not required; the server defaults openedDate.
Created by: 6ba17f1, de89748
Blast radius: none. Removing openedDate also fixes a latent date slip: the client sends the UTC date, which is tomorrow during US evenings.
Risk: Low: scripts use port 5173, which stays the default.
Action: simplify
If wrongly removed: R-023
Orphan tests: none
Lines: 22

### T-006 Unused equals, hashCode and toString

Location: J/candidate/Candidate.java:173-192
What: Candidate overrides identity methods nothing relies on.
Rule: B1
Why suspect: `git grep` for `Set<Candidate>`, `Map<..Candidate..>`, `distinct()`, candidate equals or toString returns nothing.
Created by: ec657ed
Blast radius: none found.
Risk: Low: no collection of candidates is compared by value.
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 20

### T-007 Guards against states the schema or caller already rules out

Location: J/candidate/Candidate.java:85-86,152; J/candidate/CandidateSyncService.java:131-133; J/ai/GeminiClient.java:193-195,218; J/requisition/RequisitionMatchingService.java:29-31; J/web/RequisitionController.java:126; J/ai/AiCandidateProfile.java:107-108; J/ai/CandidateProfileGenerator.java:98; J/ai/MockInterviewGenerator.java:108; J/offer/OfferService.java:83; J/pipeline/JobApplication.java:65; J/requisition/Requisition.java:66; J/ai/GeminiChat.java:49
What: Null, blank and copy checks that cannot change the outcome.
Rule: B4
Why suspect: CandidateUpserter:33-38 validates before constructing and :64 never passes null phrases; the columns behind keywords, keywordsUpdatedAt and generatedAt are non-null and RequisitionService rejects blank keywords; the retry loop only exits with lastRateLimit set; `allowedNextStages` already returns a copy; two constructors repeat a field initializer; @JsonInclude does nothing on a deserialize-only record.
Created by: ec657ed, 8b80429
Blast radius: one test (below).
Risk: Low: each invariant is enforced one layer up.
Action: delete
If wrongly removed: R-008
Orphan tests: blankKeywordsReturnEmptyWithoutQueryingDatabase
Lines: 20

### T-008 CandidateSearchService is a single-caller wrapper

Location: J/candidate/CandidateSearchService.java (whole file, 40 lines)
What: One method choosing between two repository queries.
Rule: B2
Why suspect: only CandidateController injects it; no DESIGN.md names it; SPEC components marks it "incidental". Its read-only transaction is not needed because phrases are never touched.
Created by: ec657ed
Blast radius: CandidateController takes the repository; WebControllersTest:69-70,104 mocks the repository instead. SPEC evidence references go stale.
Risk: Medium: rewires a controller and two test classes to save about 34 lines.
Action: inline
If wrongly removed: R-005
Orphan tests: all of CandidateSearchServiceTest (rewrite the blank and trimmed query cases against the controller)
Lines: 34

### T-009 application.yml restates defaults

Location: src/main/resources/application.yml:17,26,53-57,64-68,82-84
What: Keys repeat framework or Java defaults.
Rule: B1, B5
Why suspect: the driver is inferred from the URL, show-sql false and INFO are Spring defaults, and base-url, cdn-base-url, page-delay and models equal the Java initializers. Keys also covered by T-003 are not counted here.
Created by: ec657ed
Blast radius: README references to these keys; SPEC evidence line references. Keep `gemini.api-key`, management exposure and the sql/jpa settings.
Risk: Low: bound values are unchanged.
Action: delete
If wrongly removed: R-013
Orphan tests: none
Lines: 15

### T-010 Unused parameters in the API client

Location: FE/src/lib/api.js:7-9,15,20,63-67,78-91,97,109
What: Six `signal` parameters are never passed, `limit` and `refresh` only ever take the default, and `ApiError.body` is never read.
Rule: B5, B7
Why suspect: only searchCandidates and matches receive a signal; MatchList passes 20 (the server default); FitScore passes refresh:false (the server default); `ApiError` and `.body` are not referenced outside api.js.
Created by: 6ba17f1
Blast radius: MatchList.jsx:23, FitScore.jsx:35.
Risk: Low: server defaults match what is sent today.
Action: simplify
If wrongly removed: R-023
Orphan tests: none
Lines: 15

### T-011 Unreachable branches in PipelineActions

Location: FE/src/components/PipelineActions.jsx:11,25-32,40,56-62,94
What: A not-on-path error branch, a WALK_TARGET constant with one value, and `?? []` on an array the API always sends.
Rule: B4, B5
Why suspect: advanceToOffer is only reachable while the form shows, which requires a non-terminal stage, and every non-terminal stage is on the path.
Created by: 6ba17f1
Blast radius: none. ADVANCE_PATH can end at OFFER.
Risk: Low: the backend still refuses illegal moves.
Action: simplify
If wrongly removed: R-024
Orphan tests: none
Lines: 14

### T-012 Generic ignore patterns

Location: .gitignore:4,16-18,26-27,29-32; gradle.properties (org.gradle.parallel)
What: Eclipse, old IntelliJ and duplicate patterns, plus parallel builds for a single project.
Rule: B1, B5
Why suspect: no matching tooling files are in the repo; line 4 repeats line 20; settings.gradle declares one project. Secret patterns are deliberately excluded.
Created by: ec657ed
Blast radius: matching untracked files would appear in git status.
Risk: Low: no build effect.
Action: delete
If wrongly removed: none
Orphan tests: none
Lines: 11

### T-013 Unused match confidence and extra result rows

Location: J/offer/OccupationMatcher.java:49-51,56-88,90-99; J/offer/OccupationWageRepository.java:38
What: `Match.confidence` is never read in main code, and five rows are fetched to use one.
Rule: B7, B1
Why suspect: `git grep confidence` shows reads only in OccupationMatcherTest; only `candidates.get(0)` is used.
Created by: ec657ed
Blast radius: OccupationMatcherTest:37,62,89 drop an assertion each; OfferServiceTest:58,126 change the constructor call. Keep the threshold check in Java so R-021 stays testable offline.
Risk: Low: compile errors show every site.
Action: simplify
If wrongly removed: R-021
Orphan tests: none
Lines: 10

### T-014 Post-send refusal check cannot trigger

Location: J/pipeline/PipelineService.java:107-119,187-196
What: After choosing an event from the machine's own transition table, the service re-checks that the machine accepted it and landed where the table said.
Rule: B4
Why suspect: from one source stage each event has one target (PipelineStateMachineConfig:48-107), and line 98 already refuses anything else. No test reaches lines 110-118 or 193.
Created by: ec657ed
Blast radius: PipelineService only.
Risk: Medium: defense in depth on a MUST invariant; if the machine ever refused silently, a same-stage audit row would be written.
Action: simplify
If wrongly removed: R-010
Orphan tests: none
Lines: 17

### T-015 Forwarding helpers in PipelineTransitionRules

Location: J/pipeline/PipelineTransitionRules.java:40-47
What: `allowedStagesFrom` is `allowedFrom(...).keySet()` and `eventOf` has one caller.
Rule: B3, B2
Why suspect: `git grep allowedStagesFrom` finds PipelineService:148 and PipelineStateMachineConfigTest only.
Created by: ec657ed
Blast radius: PipelineService:147-148; test lines 61,70,79,81.
Risk: Low: mechanical.
Action: inline
If wrongly removed: R-010
Orphan tests: none
Lines: 7

### T-016 Unique constraints declared twice

Location: J/candidate/Candidate.java:40; J/ai/AiCandidateProfile.java:33; J/offer/OfferDecision.java:30,41
What: `unique = true` beside a named unique constraint, and an index duplicating a unique constraint.
Rule: B1
Why suspect: each column has a named `uniqueConstraints` entry, which already creates an index.
Created by: ec657ed, 6ba17f1
Blast radius: fresh databases only; `ddl-auto: update` does not drop existing duplicates.
Risk: Low: the named constraints stay.
Action: delete
If wrongly removed: R-014
Orphan tests: none
Lines: 4

### T-017 Fallback flag carried twice

Location: J/offer/OfferService.java:63,128; J/web/JobApplicationController.java:319-320,355
What: `OfferResult.fellBack` duplicates `decision.usedFallbackOccupation()`.
Rule: B1
Why suspect: the GET path (JobApplicationController:366) already derives it from the decision.
Created by: 6ba17f1
Blast radius: OfferServiceTest:89,130; WebControllersTest:263.
Risk: Low: both derive from the same SOC code.
Action: simplify
If wrongly removed: R-022
Orphan tests: none
Lines: 4

## 3. Promotion candidates

Deliberate behavior SPEC.md lacks. Recommend adding it through the requirements stage, not deleting. All are from 8b80429.

| # | Behavior | Decision | SPEC today |
| --- | --- | --- | --- |
| P-1 | /matches limit capped at 100 | FR-020 | R-008 states only the lower bound |
| P-2 | Feedback sessionId must exist and belong to the application | FR-020 | R-019 silent |
| P-3 | Applications refused (400) on non-OPEN requisitions | FR-020 | R-009 silent |
| P-4 | Blank bio or fitRationale fails with 502 | commit only | R-014 silent; SPEC lists it as debt |
| P-5 | @Version locking on JobApplication | FR-022 | DC-08 has no version column. No handler maps the conflict, so it surfaces as 500 |
| P-6 | Unique offer_decision.application_id | FR-022 | DC-12 says there is none |
| P-7 | Retry-After wait capped at 30s | FR-022 | R-018 silent |
| P-8 | Frontend request timeouts (15s, 130s) | FR-022 | silent |
| P-9 | VITE_API_TARGET proxy override | commit only | constraint says hardcoded |
| P-10 | Clearer 409 message for an offer off-stage | commit only | R-021 silent |

## 4. Doc drift

| # | Claim | Actual |
| --- | --- | --- |
| D-1 | SPEC R-009, DEC-1: HIRED must not block re-application | Code blocks it (U-1). README.md:158 mentions only "active" applications |
| D-2 | SPEC R-012, R-017, R-019, DEC-4: `200 []` for unknown ID | Code returns 404 (U-2) |
| D-3 | SPEC DC-12: no unique constraint on offer_decision.application_id | uk_offer_decision_application exists |
| D-4 | SPEC to_build R-029 and the to_delete list are pending | Done in 8b80429 |
| D-5 | SPEC assumptions_and_debt describes open debt | Fixed in 8b80429 (duplicate creation can still race): password fallback, static NumberFormat, stage locking and offer uniqueness, Retry-After and fetch timeouts, input validation, bio null check, machine stop, verify-error exit code, PipelineActions terminal set, test count |
| D-6 | SPEC constraint: proxy hardcoded to localhost:8080 | FE/vite.config.js:21 reads VITE_API_TARGET |
| D-7 | README.md:376: interview is 5-6 turns | Schema allows 5 to 8 (MockInterviewGenerator:148-149) |
| D-8 | README.md:165: eight entities | 10 `@Entity` classes |
| D-9 | README.md:24,107: sync takes ~20s | docs/EngineeringLog.md records 28.0s and 30.7s. Number left alone pending your say |
| D-10 | FE/README.md:66-68: a deliberate 409 is asserted exactly once | verify-stage-b.mjs:258-264 asserts zero |
| D-11 | README.md:175,321: audit rows written from a state machine listener | True of the from/to values today; false once T-002 is applied |

## 5. Test findings

Most of these rest on the T1 rule that Should items and non-acceptance failure modes are not tested. TT-001, TT-002, TT-005 and TT-007 remove the only coverage of deliberate behavior; declining them is reasonable.

### TT-001 Recruiter feedback tests (Should item)

Location: JT/pipeline/RecruiterFeedbackServiceTest.java (whole file)
Class: UNCLEAR (names no R-ID); requirement is R-019, a SHOULD
Rule: tier rule
Tied to: none
Action: drop. Only guard on P-2; SPEC R-019 cites this file as evidence
Lines: 120

### TT-002 Search panel scripts (Should item)

Location: FE/scripts/verify.mjs, FE/scripts/verify-error.mjs
Class: UNCLEAR (names no R-ID); requirement is R-025, a SHOULD
Rule: tier rule
Tied to: none
Action: drop, with the `verify` and `verify:error` entries in FE/package.json and the FE/README.md references. Conflicts with the decided success criterion "full Playwright suite green": fewer suites would count
Lines: 167

### TT-003 State machine tests repeating the transition table

Location: JT/pipeline/PipelineStateMachineConfigTest.java:65-135
Class: REDUNDANT
Rule: B11
Tied to: T-015, U-1 (rejectingFromAnyActiveStageIsAccepted is the only caller of `isActive`)
Action: drop the five methods and their two helpers; the parameterized table test and PipelineServiceTest cover R-010
Lines: 71

### TT-004 Requisition update tests (Should item)

Location: JT/requisition/RequisitionServiceTest.java:41-101
Class: UNCLEAR (names no R-ID); requirement is R-007, a SHOULD
Rule: tier rule
Tied to: none
Action: drop seven tests; keep createRejectsMissingKeywords (R-006)
Lines: 62

### TT-005 AI failure-mode tests outside acceptance criteria

Location: JT/ai/AiCandidateProfileServiceTest.java:193-202
Class: UNCLEAR (names no R-ID); failure mode not in R-014's verification
Rule: tier rule
Tied to: none
Action: drop. The blank bio and fitRationale tests became ACCEPTANCE with SPEC 1.1
Lines: 10

### TT-006 Leftovers of the removed 409 probe

Location: FE/scripts/verify-stage-b.mjs:29,32-38,224,233-255,258-264
Class: ORPHAN
Rule: B7, B11
Tied to: none
Action: delete the commented-out step and the assertions about UI that no longer exists
Lines: 40

### TT-007 Portrait URL tests (Should item)

Location: JT/candidate/SimpsonsApiClientPortraitTest.java (whole file)
Class: UNCLEAR (names no R-ID); requirement is R-004, a SHOULD
Rule: tier rule
Tied to: none
Action: drop
Lines: 37

### TT-008 Duplicate profile cache tests

Location: JT/ai/AiCandidateProfileServiceTest.java:134-145,161-172
Class: REDUNDANT
Rule: B11, B10
Tied to: none
Action: drop; covered by secondCallWithoutKeywordChangeDoesNotHitTheModel and refreshRegeneratesEvenWhenTheCacheIsFresh
Lines: 28

### TT-009 Search tests that assert the mock

Location: JT/candidate/CandidateSearchServiceTest.java:37-40,62-64,67-74
Class: COUPLED
Rule: B10
Tied to: T-008
Action: drop. Lines 38-40 can never fail (they match the literal "any"); noMatches asserts the stubbed empty list
Lines: 15

### TT-010 Sync timestamp test (Should item)

Location: JT/candidate/CandidateSyncServiceTest.java:109-120
Class: COUPLED (captures arguments to a mock of our own upserter)
Rule: B10; tier rule (R-027 is a SHOULD)
Tied to: none
Action: drop
Lines: 12

### TT-011 Interview regeneration test counts calls

Location: JT/ai/MockInterviewServiceTest.java:188-198
Class: COUPLED
Rule: B10
Tied to: none
Action: drop; two calls to a mocked store cannot show that nothing is overwritten
Lines: 12

### TT-012 Missing aggregate row test

Location: JT/offer/OccupationMatcherTest.java:92-99
Class: UNCLEAR (names no R-ID); failure mode not in R-021's verification
Rule: tier rule
Tied to: none
Action: drop
Lines: 9

### TT-013 Blank keywords test

Location: JT/requisition/RequisitionMatchingServiceTest.java:59-66
Class: ORPHAN
Rule: B11
Tied to: T-007
Action: delete with its code
Lines: 9

### TT-014 Unknown-ID interview listing test (Should item)

Location: JT/ai/MockInterviewServiceTest.java:200-203
Class: UNCLEAR (names no R-ID); requirement is R-017, a SHOULD
Rule: tier rule
Tied to: none
Action: drop
Lines: 4

## 6. Clarity findings

### TC-001 generateOrGet does four jobs

Location: J/ai/AiCandidateProfileService.java:78-157
Rule: CL2, CL3
What: About 80 lines mixing the cache decision, generation, validation and race recovery.
Serves: R-014
Action: split
Risk: Medium: the transaction boundaries must not move.
Lines: 80

### TC-002 Transition table written out longhand

Location: J/pipeline/PipelineStateMachineConfig.java:44-108
Rule: CL3
What: Eight near-identical REJECT and WITHDRAW blocks bury the four forward steps.
Serves: R-010
Action: rewrite plainly (loop over the active stages)
Risk: Low: the table test covers every stage.
Lines: 40

### TC-003 extendOffer is long

Location: J/offer/OfferService.java:65-129
Rule: CL3
What: 65 lines of checks, lookup, decision, persistence and transition. T-001 removes 10.
Serves: R-021
Action: split
Risk: Low: covered by OfferServiceTest.
Lines: 40

### TC-004 syncAll is long

Location: J/candidate/CandidateSyncService.java:39-93
Rule: CL3
What: 55 lines; T-001 brings it to about 44.
Serves: R-002
Action: split (page walk, summary), after T-001
Risk: Low: covered by CandidateSyncServiceTest.
Lines: 20

### TC-005 MockInterviewService.generate is long

Location: J/ai/MockInterviewService.java:60-109
Rule: CL3
What: 50 lines; T-001 brings it to about 41.
Serves: R-016
Action: split (load inputs), after T-001
Risk: Low: covered by MockInterviewServiceTest.
Lines: 15

### TC-006 Long methods in GeminiClient

Location: J/ai/GeminiClient.java:88-139,150-197
Rule: CL3
What: Request building, parsing and retry error formatting run past 40 lines.
Serves: R-018
Action: split
Risk: Low: covered by GeminiClientTest.
Lines: 30

### TC-007 PipelineService.transition is long

Location: J/pipeline/PipelineService.java:84-136
Rule: CL3
What: 53 lines; T-002 and T-014 bring it under 30.
Serves: R-011
Action: flatten (no separate work if both are applied)
Risk: Low: covered by PipelineServiceTest.
Lines: 0

### TC-008 App component does everything

Location: FE/src/App.jsx:22-205
Rule: CL2, CL3
What: About 185 lines holding application creation, interview generation, navigation config and markup.
Serves: R-023
Action: split
Risk: Medium: the stale-response guard and keep-mounted behavior are easy to break.
Lines: 90

### TC-009 PipelineActions does walk, reject and render

Location: FE/src/components/PipelineActions.jsx:9-125
Rule: CL3
What: About 115 lines.
Serves: R-024
Action: split (the stage walk)
Risk: Medium: ordering of state updates during the walk.
Lines: 40

### TC-010 Other components over 40 lines

Location: FE/src/components/{FitScore.jsx:11-89, Interview.jsx:11-61, MatchList.jsx, RequisitionForm.jsx:10-78, CandidateSearch.jsx:12-89, OfferForm.jsx:19-85}
Rule: CL3
What: 50 to 80 lines each, mostly markup. Lowest priority; leaving them is reasonable.
Serves: R-023
Action: split
Risk: Medium: churn for little gain.
Lines: 120

### TC-011 One controller test covers five endpoints

Location: JT/web/WebControllersTest.java:211-275
Rule: CL2, CL3
What: A failure does not say which endpoint broke.
Serves: R-014, R-016, R-019, R-021
Action: split
Risk: Low: test-only.
Lines: 65

### TC-012 Two methods both named offer

Location: J/web/JobApplicationController.java:348,361
Rule: CL1
What: One creates an offer, the other reads it.
Serves: R-021, R-022
Action: rename (extendOffer, getOffer)
Risk: Low: routes are set by annotations.
Lines: 2

### TC-013 Vague names in App

Location: FE/src/App.jsx:38,40,68,73,77,90
Rule: CL1
What: `session` is a restart counter; `mine` and `go` do not say what they are.
Serves: R-023
Action: rename
Risk: Low: local names.
Lines: 8

### TC-014 Class names from a removed panel

Location: FE/src/components/OfferForm.jsx:50,92,95; FE/src/index.css:168-179
Rule: CL1
What: `probe` styles the offer form; `rejected` and `rejected-code` style accepted outcomes too.
Serves: R-024
Action: rename
Risk: Low: no script selects by these classes.
Lines: 14

### TC-015 Application lookup repeated

Location: J/pipeline/PipelineService.java:86-88,141-143,156-158; J/ai/AiCandidateProfileService.java:79-81; J/ai/MockInterviewService.java:61-63; J/offer/OfferService.java:71-73
Rule: CL5
What: The same find-or-"No application" chain appears six times.
Serves: R-012
Action: deduplicate
Risk: Low: same exception and message.
Lines: 18

### TC-016 Amount parsed three times

Location: FE/src/components/OfferForm.jsx:26,78,79
Rule: CL5
What: `Number.parseInt(amount, 10)` repeats.
Serves: R-024
Action: deduplicate
Risk: Low: pure expression.
Lines: 4

### TC-017 Nested ternary on the interview button

Location: FE/src/components/Interview.jsx:21
Rule: CL6
What: Three labels in one nested conditional.
Serves: R-016
Action: rewrite plainly
Risk: Low: label only.
Lines: 4

## 7. Log entries that failed TR4, and speculative decisions

- docs/EngineeringLog.md: no entry has an ID, Status, Basis and Evidence, so none meets TR4. It was used for context only.
- DEC-34 keeps two speculative items by user decision, so they are not findings: separate `gemini.models.profile`/`interview` keys (same default), and seeded `pct25`, `median`, `pct75` columns with getters (nothing reads them).

## 8. UNKNOWN

**U-1. HIRED re-application.** Decision FR-010 and the code block it (409); SPEC R-009 and DEC-1, reconciled later from the pre-fix audit, say it must not block while saying "KEEP CODE". Which is correct: block when HIRED, or allow? If block: fix SPEC, and `PipelineStage.isActive()` (lines 21-24, only caller is a test) is deletable. If allow: that is a code fix, and `blocksReapplication()` goes.

**U-2. Unknown application ID on /history, /mock-interviews, /feedback.** Decision FR-020 and the code return 404; SPEC R-012, R-017, R-019 and DEC-4 require `200 []`. Which is correct? If `200 []`: the existence checks (PipelineService:163-165, MockInterviewService:112-114, RecruiterFeedbackService:56-58) and three tests go.

**U-3. `OfferDecision.usedFallbackOccupation()`** is on SPEC's to_delete list but JobApplicationController:366 now calls it. Keep it and drop the list entry?

**U-4. Local overrides.** Does your config/local.yml set any of `gemini.reasoning-effort`, `gemini.temperature.*`, `gemini.max-completion-tokens`, `gemini.*-timeout`, `simpsons.base-url` or `simpsons.*-timeout`? If so, T-003 changes behavior for you.

## 10. User decisions (2026-12-13)

SPEC.md is now version 1.1. The sections above describe the review against 1.0.

- U-1: HIRED blocks re-application (DEC-35). `PipelineStage.isActive()` stays; TC-002 gives it a caller in main code.
- U-2: 404 for unknown application IDs (DEC-36). The existence checks stay.
- U-3: keep `usedFallbackOccupation()` (DEC-37).
- U-4: open. The tracked template and README set only the DB password and Gemini key; the log notes an unused `groq:` block. `config/local.yml` was not read.
- P-1 to P-10 added to SPEC (DEC-38). D-1 to D-11 corrected.
- Test counts after SPEC 1.1: 80 ACCEPTANCE, 26 beyond tier, 7 REDUNDANT, 2 COUPLED, 1 ORPHAN (of 116). Removable test lines: 596.

**Approved (all Low risk):** T-001, T-002, T-004, T-005, T-006, T-007, T-009, T-010, T-011, T-012, T-013, T-015, T-016, T-017, TC-002, TC-003, TC-004, TC-005, TC-006, TC-007, TC-011, TC-012, TC-013, TC-014, TC-015, TC-016, TC-017, and TT-013 (removed with T-007).

**Awaiting decision:**

| ID | Recommendation | Reason |
| --- | --- | --- |
| T-003 | decline | Externalized settings are normal Spring practice in a public app; the saving is mostly accessors; risks a silent local override |
| T-008 | decline | About 34 lines for rewiring a controller and two test classes, and it breaks the controller, service, repository shape |
| T-014 | decline | Protects the audit trail on a MUST invariant for 17 lines. TC-007 then needs a small extraction |
| TC-001 | approve | The one method that is hard to follow; private helpers leave the store's transaction boundaries alone |
| TC-008 | decline | No frontend unit tests; checking needs live Gemini and a database |
| TC-009 | decline | T-011 shrinks it first; look again afterwards |
| TC-010 | decline | Mostly markup |
| TT-003, TT-006, TT-008, TT-009 | approve | No coverage lost (TT findings carried no risk rating; these rate Low) |
| TT-001, TT-002, TT-004, TT-005, TT-007, TT-010, TT-011, TT-012, TT-014 | decline | Each is the only check on behavior being kept |

## 9. Gate report

<gate_report stage="trim_review" date="2026-12-13">
  <check n="1" result="pass">All T, TT and TC findings carry every field and name a rule.</check>
  <check n="2" result="pass">Each SUSPECT cites a search result or a code location showing no requirement and no reference.</check>
  <check n="3" result="pass">REQUIRED rests on SPEC R-IDs and components, not on tests or existence.</check>
  <check n="4" result="pass">Orphan tests are listed under T-007 and T-008 and as TT-013; TT-006 has no code finding because its UI is already gone.</check>
  <check n="5" result="pass">Ratio 45% overall, 30% excluding mandated tests; tier depth applied; no ACCEPTANCE test is a finding.</check>
  <check n="6" result="pass">git status shows only SpringfieldTalentPipeline/docs/trim/.</check>
  <summary>Seventeen code findings (about 397 lines), thirteen test findings (about 622 lines), seventeen clarity findings, ten promotion candidates, eleven drift items. Largest code items: narration logging, a redundant state machine listener, config keys nothing varies, a single-caller search service. Left unknown: whether HIRED blocks re-application and whether unknown IDs return 404 or an empty list (SPEC and recorded decisions disagree), a stale to_delete entry, and whether local overrides use the config keys. No tests or build were run.</summary>
</gate_report>

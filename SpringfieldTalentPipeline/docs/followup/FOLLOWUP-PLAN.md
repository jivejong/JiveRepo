# Follow-up plan: SpringfieldTalentPipeline

Repo HEAD: 7d4ca696b9d8453e725197b50601daee32bad2c1
Tier: T1
SPEC version: 1.6
Open items: 5
Dispositions: hygiene 4, spec 0, doc 0, cleanup 1, small_fix 0, route_to_2a 0

Date: 2026-12-26. Line numbers are at the HEAD above.

Paths: `{main}` is `src/main/java/com/jivejong/springfieldtalentpipeline`, `{test}` is `src/test/java/com/jivejong/springfieldtalentpipeline`.

## 1. Summary

| Type | hygiene | cleanup | Total |
| --- | --- | --- | --- |
| QUESTION | 4 | 1 | 5 |
| PROPOSAL, PROMOTE, DOC_DRIFT | 0 | 0 | 0 |

- All five come from the "Not verified" section of `docs/CLOSE-OUT.md` (lines 214-217). Its first bullet names four requirements, so it is split into four items. They are typed QUESTION because the format has no type for a verification gap.
- The other four sections say "None open", and that holds at HEAD:
  - Proposals: `L-034`-`L-037`, `L-043`, `L-047` and `L-048` are all `accepted` in the log, and no PROPOSAL is `open`.
  - Promotion candidates: `DEC-38` is at `SPEC.md:544`; `R-030`-`R-038` are in the SPEC.
  - Doc drift: the `D-12`, `D-13`, `D-14` and `D-16` fixes are in place. The README rewrite in `980d871c` kept the corrected test counts and the `verify:error` command.
  - Unanswered questions: `<open_questions/>` is empty (`SPEC.md:465`).
- No missing or wrong behavior was found by reading the code for `R-015`, `R-017`, `R-019` and `R-022`. The gaps are in tests only.
- Estimated lines changed: about 25, all in one test file. No SPEC version bump.

## 2. Follow-up items

### FU-001 Cached AI profile read has no test for the 200 case

Source: CLOSE-OUT.md:216 (R-015); coverage row CLOSE-OUT.md:62
Type: QUESTION
Disposition: hygiene
What: `GET /api/applications/{id}/ai-profile` is tested for 404 but not for returning a stored profile.
Current state: Gap still present: `{test}/web/WebControllersTest.java:235-254` covers the GET 404 and the POST only. The code matches R-015: `{main}/web/JobApplicationController.java:166-174` returns origin CACHED with null tokens and never calls the generator.
Recommended action: close (accept the gap). R-015 is a SHOULD, T1 requires tests for MUST items only, the frontend does not call this GET, and the test ratio is already 54% against the 35% cap (B12).
Proposed SPEC change: none
Target files: docs/CLOSE-OUT.md
Risk: Low: a regression would affect direct API callers only
Lines: 0

### FU-002 Feedback list order has no test

Source: CLOSE-OUT.md:216 (R-019); coverage row CLOSE-OUT.md:66
Type: QUESTION
Disposition: hygiene
What: Nothing checks that `GET /api/applications/{id}/feedback` returns entries newest first.
Current state: Gap still present: `{test}/pipeline/RecruiterFeedbackServiceTest.java:112-119` returns one entry from a mocked repository, so it cannot show order. The order comes from `findByApplicationIdOrderByCreatedAtDesc` in `{main}/pipeline/RecruiterFeedbackRepository.java`, called through `JobApplicationController.java:280-285`.
Recommended action: close (accept the gap). R-019 is a SHOULD, and the frontend does not call the feedback endpoints.
Proposed SPEC change: none
Target files: docs/CLOSE-OUT.md
Risk: Low: the method name states the order, and no feature depends on it
Lines: 0

### FU-003 Stored offer read has no test

Source: CLOSE-OUT.md:216 (R-022); coverage row CLOSE-OUT.md:69
Type: QUESTION
Disposition: hygiene
What: `GET /api/applications/{id}/offer` has no test for either its 200 or its 404 case.
Current state: Gap still present: `{test}/web/WebControllersTest.java:296-316` and the Playwright scripts exercise only the POST. The GET is at the end of `{main}/web/JobApplicationController.java` (`getOffer`) and matches R-022. It builds its body with the same `OfferResponse.of` as the tested POST.
Recommended action: close (accept the gap). R-022 is a SHOULD, the response mapping is partly covered by the POST test, and the frontend does not call this GET.
Proposed SPEC change: none
Target files: docs/CLOSE-OUT.md
Risk: Low: a regression would affect direct API callers only
Lines: 0

### FU-004 Playwright scripts not re-run since the last frontend changes

Source: CLOSE-OUT.md:217
Type: QUESTION
Disposition: hygiene
What: The five browser scripts last passed at `677e9d9`, before `e9c40e1` and `6a6be06` changed the frontend and one script.
Current state: Still outstanding: no later run is recorded in the log. Since `677e9d9`, `frontend/src` changed in `App.jsx`, `OpeningPage.jsx`, `CandidateProfile.jsx` and `index.css`. The main change merges `onCreated` and `onFill` into `onSelect`, which drives Fill (R-033, MUST). `verify-offer.mjs:37` also became stricter: it no longer ignores 409 console errors. Backend refactors `950f73b` came later too. Only the build, JUnit and `node --check` covered these.
Recommended action: answer (question Q1). Run all five scripts, because the only checks for R-023, R-024 and R-033-R-036 are in them. If one fails, stop and report it; a fix would need its own approval.
Proposed SPEC change: none
Target files: docs/CLOSE-OUT.md
Risk: Low: no code change; the run adds rows to the local database and makes live Gemini calls
Lines: 0

### FU-005 Interview list order and turn count have no test

Source: CLOSE-OUT.md:216 (R-017); coverage row CLOSE-OUT.md:64
Type: QUESTION
Disposition: cleanup
What: Nothing checks that an application's interviews are listed newest first with their turns loaded.
Current state: Gap still present: `{test}/ai/MockInterviewServiceTest.java:203` covers only the unknown-ID case. Unlike FU-001 to FU-003, a MUST feature uses this: resume (R-037) takes the first GENERATED session as the latest (`frontend/src/App.jsx:105-107`). If the order broke, resume could show an older interview when an application has several. The order and eager turn loading are in `{main}/ai/MockInterviewSessionRepository.java`.
Recommended action: cleanup. Add one test to `DatabaseBehaviourTest`, in the style of `historyIsReturnedOldestFirst` (lines 187-202): save a newer session with one turn, then an older one with two; flush and clear the entity manager; assert that `MockInterviewService.listForApplication` returns newer then older with those turn counts. If you prefer to hold strictly to "MUST items only", reject this and it closes like FU-001.
Proposed SPEC change: none (R-017 already states the order and `turnCount`)
Target files: src/test/java/com/jivejong/springfieldtalentpipeline/DatabaseBehaviourTest.java, docs/CLOSE-OUT.md
Risk: Low: test only, and it rolls back like the rest of the class; it adds to a test ratio already over the B12 cap
Lines: 25

## 3. Out of scope

Trim items were excluded; run /clean-code-trim-review and /clean-code-trim-execute for trimming.

## 4. Questions for the user

- **Q1 (FU-004):** Should the five Playwright scripts be re-run during execute? This needs Postgres, the backend on 8081 and Vite on 5173 running, and `verify:flow`, `verify:offer` and `verify:recruiting` make live Gemini calls. If not, should FU-004 stay deferred or be closed?

Note for execute: this project's log is `docs/EngineeringLog.md`, not `docs/ENGINEERING_LOG.md`. The next entry is `L-073`.

## 5. Gate report

<gate_report stage="followup_review" date="2026-12-26">
  <check n="1" result="pass">Both open bullets are covered: four requirements as FU-001, FU-002, FU-003 and FU-005, and the browser re-run as FU-004. No trim finding was included.</check>
  <check n="2" result="pass">All fields are present, and each Current state was read at 7d4ca69.</check>
  <check n="3" result="na">There are no PROMOTE or small_fix items.</check>
  <check n="4" result="na">There are no small_fix or route_to_2a items.</check>
  <check n="5" result="pass">FU-004 needs an answer and is listed as Q1.</check>
  <check n="6" result="pass">Within the project, git status shows only docs/followup/. Two files under Force_Balance_Pipeline are also modified, but not by this review.</check>
  <summary>Five open items, all verification gaps; the other sections of the close-out are empty and hold at HEAD. Three untested SHOULD reads (FU-001 to FU-003) are recommended for closing, because T1 does not require their tests and the frontend does not call them. FU-005 is the one worth a test, about 25 lines, because resume (R-037, a MUST) relies on the interview order. FU-004 needs a decision on re-running the browser scripts. Nothing fits small_fix or route_to_2a, and no SPEC change is needed.</summary>
</gate_report>

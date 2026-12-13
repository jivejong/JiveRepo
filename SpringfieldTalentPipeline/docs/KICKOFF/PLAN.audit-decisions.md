# Plan: Implementing `SPEC.audit.md` Decisions

Decided 2026-12-13. Source: open questions and `<decisions>` in `docs/KICKOFF/SPEC.audit.md`.
Each step below is intended as one self-contained commit. Execute in order so tests and docs
reflect the final behavior.

## Ground rules

- **No live Gemini calls or persistent dev-DB mutations without the user's go-ahead.** Steps 1–5
  and Step 6a (offline JUnit / `@WebMvcTest`) run completely offline without PostgreSQL or Gemini.
  Step 6b (live `contextLoads` + Playwright E2E) runs against a disposable PostgreSQL container
  only after user confirmation.
- **Never read or commit `config/local.yml`.** Operator cleanup (Step 7) is performed by the user.
- **Keep git history clean:** no unrelated files touched; verify with `./gradlew test --tests '*Test'`
  (offline unit/controller tests) after each backend step and `npm run build` in `frontend/` after
  Step 4.

---

## Step 1 — Fix `HIRED` re-application rule (`FR-010`)

**Goal:** A candidate already `HIRED` for a requisition cannot create a duplicate application
(`409`), while re-application after `REJECTED` or `WITHDRAWN` remains allowed.

1. `src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineStage.java`
   - Keep `isActive()` as-is (represents stages with outgoing transitions in the state machine).
   - Add `public boolean blocksReapplication()` returning `this != REJECTED && this != WITHDRAWN`.
2. `src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineService.java`
   - In `createApplication`: replace `existing.getCurrentStage().isActive()` with
     `existing.getCurrentStage().blocksReapplication()`.
   - In `machineAt` / `transition` / `allowedNextStages`: call `machine.stopReactively().block()`
     in a `finally` block so per-request state machines are cleaned up after use.
3. Verification: covered by new `PipelineServiceTest` in Step 6a (existing `HIRED` returns
   `DuplicateApplicationException`; existing `REJECTED` or `WITHDRAWN` succeeds).

---

## Step 2 — Fix correctness, concurrency, and timeout debt (`FR-022`, `FR-019`)

**Goal:** Eliminate high-severity concurrency hazards, unbounded waits, and default DB password
fallback without introducing auth or Flyway setup friction.

1. `src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferService.java`
   - Remove the shared `private static final NumberFormat MONEY` field (not thread-safe).
   - Add a `private static String formatCurrency(int amount)` helper instantiating a per-call
     `NumberFormat.getCurrencyInstance(Locale.US)` with `setMaximumFractionDigits(0)`.
2. `src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/JobApplication.java`
   - Add `@Version @Column(nullable = false) private Long version = 0L;` for optimistic locking
     on concurrent stage transitions.
   - **Migration pitfall:** On an existing PostgreSQL database with `ddl-auto: update`, adding a
     `NOT NULL` column without a default fails if rows exist; use nullable `@Version private Long version;`
     or add an idempotent `UPDATE job_application SET version = 0 WHERE version IS NULL` / column
     default before enforcing non-null.
3. `src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferDecision.java`
   - Add `uniqueConstraints = @UniqueConstraint(name = "uk_offer_decision_application", columnNames = "application_id")`
     on `@Table` and `unique = true` on `applicationId` so concurrent offers cannot create two rows
     and break `OfferDecisionRepository.findByApplicationId`.
4. `src/main/java/com/jivejong/springfieldtalentpipeline/ai/GeminiClient.java`
   - Cap `Retry-After` sleep duration at `MAX_RETRY_AFTER = Duration.ofSeconds(30)` so an upstream
     header cannot block a Tomcat thread indefinitely.
5. `src/main/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfileService.java`
   - Null/blank-check `generated.bio()` and `generated.fitRationale()` alongside `fitScore == null`
     (throwing `GeminiException` before hitting DB NOT NULL constraints).
   - Remove the redundant `@Transactional(readOnly = true)` wrapper on `find(UUID)` (already runs
     inside `AiCandidateProfileStore.find`'s `REQUIRES_NEW` read-only transaction).
6. `src/main/resources/application.yml`
   - Remove the hardcoded `:postgres` fallback from `spring.datasource.password`
     (`${DB_PASSWORD}` with no default, overridden cleanly by `config/local.yml` or `DB_PASSWORD`).
   - Update `README.md` configuration table to note `DB_PASSWORD` has no default and must come from
     `config/local.yml` or the environment.
7. `frontend/src/lib/api.js`
   - Add default client-side request timeouts (`15_000` ms for standard calls, `130_000` ms for AI
     calls) composed with any caller `AbortSignal` via `AbortSignal.any(...)`.
8. Out of scope (accepted for local portfolio demo): authentication/authorization, API rate
   limiting, Flyway migrations, and adding DB foreign-key constraints to existing UUID columns.

---

## Step 3 — Tighten backend input & existence validations (`FR-020`, `FR-009`, `FR-013`, `FR-018`)

**Goal:** Enforce domain invariants and consistent `404` / `400` responses across the REST API.

1. `src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/RecruiterFeedbackService.java`
   - Inject `MockInterviewSessionRepository`.
   - In `record(...)`: when `sessionId != null`, verify the session exists (`NoSuchElementException`
     → `404`) and belongs to `applicationId` (`IllegalArgumentException` → `400`).
   - In `listForApplication(UUID applicationId)`: throw `NoSuchElementException` (`404`) if
     `!applications.existsById(applicationId)`.
2. `src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineService.java`
   - In `createApplication`: load `Requisition` via `findById` (instead of `existsById`) and throw
     `IllegalArgumentException` (`400`) when `requisition.getStatus() != RequisitionStatus.OPEN`.
   - In `history(UUID applicationId)`: throw `NoSuchElementException` (`404`) if
     `!applications.existsById(applicationId)`.
3. `src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewService.java`
   - In `listForApplication(UUID applicationId)`: throw `NoSuchElementException` (`404`) if
     `!applications.existsById(applicationId)`.
4. `src/main/java/com/jivejong/springfieldtalentpipeline/requisition/RequisitionMatchingService.java`
   - Add `public static final int MAX_RESULTS_CAP = 100;` and clamp `limit` to
     `Math.min(MAX_RESULTS_CAP, Math.max(1, maxResults))`.
5. `src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferService.java`
   - Keep `409` when `currentStage != PipelineStage.OFFER`, but ensure the error message clearly
     states that extending an offer requires the application to be in stage `OFFER` (avoiding
     "Cannot move from INTERVIEWING to OFFER. Allowed: [OFFER, ...]").

---

## Step 4 — Remove dead artifacts and unused code (`FR-020`, `FR-024`, `FR-025`)

**Goal:** Remove unreferenced files, commented-out UI code, and dead helpers.

1. Delete `endpoints.txt` (stale UTF-16 controller grep dump from before the Offer stage).
2. Backend dead/unused cleanup:
   - `web/JobApplicationController.java:366`: call `decision.usedFallbackOccupation()` instead of
     repeating `OccupationWage.AGGREGATE_SOC_CODE.equals(...)` inline.
   - Remove unused helpers/methods with zero callers: `SyncSummary.totalPersisted()`,
     `CharacterStatus.apiValue()`, `RequisitionMatchingService.DEFAULT_MAX_RESULTS` (or reference it
     from `RequisitionController`), `DuplicateApplicationException.getExistingApplicationId()`,
     `StageTransitionRecorder.all()`, `OccupationWage.isAggregate()`, `OfferDecision.wasAccepted()`,
     `JobApplicationRepository.findByRequisitionId`, and
     `OfferDecisionRepository.findByApplicationIdOrderByDecidedAtDesc`.
3. Frontend cleanup (`frontend/`):
   - `frontend/src/components/PipelineActions.jsx`: include `STAGE.WITHDRAWN` in `terminal`;
     remove commented-out 409 probe JSX, unreachable `probeSecondTransition`/`probing`/`rejection`,
     and unused `onStageChange` prop.
   - `frontend/src/components/FitScore.jsx`: remove unused `AbortController` instance.
   - `frontend/src/components/RequisitionForm.jsx`: remove unused `disabled` prop.
   - `frontend/src/components/Interview.jsx`: fix stale `120b model` comment.
   - `frontend/src/lib/api.js`: remove unused `api.offer` and `ApiError.isNetworkFailure`.
   - `frontend/scripts/verify-error.mjs`: exit non-zero (`process.exit(rows > 0 ? 0 : 1)`) on
     recovery failure.
   - `frontend/README.md` & `README.md`: remove references to the commented-out 409 probe section.
4. Out of scope: adding frontend UI screens for recruiter feedback or `PATCH /api/requisitions/{id}`.

---

## Step 5 — Reconcile documentation & code comments (`FR-027`, Q6)

**Goal:** Eliminate contradictory Groq/test-count claims and record explicit acceptance criteria.

1. Add a short historical-record banner at the top of:
   - `docs/README.md`
   - `docs/AI_FEATURES.md`
   - `docs/DATA_MODEL.md`
   - `docs/IMPLEMENTATION_PLAN.md`
   - `docs/PIPELINE_STATE_MACHINE.md`
   - `docs/SIMPSONS_API.md`
   noting they are historical Phase 0–4 handoff docs superseded by root `README.md` and the
   reconciled `SPEC.md` (covering Gemini migration, Offer stage, and React frontend).
2. Update stale Groq / smaller-vs-larger model javadocs in:
   - `src/main/java/com/jivejong/springfieldtalentpipeline/config/GeminiProperties.java`
   - `src/main/java/com/jivejong/springfieldtalentpipeline/ai/CandidateProfileGenerator.java`
   - `src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewGenerator.java`
   - `src/main/java/com/jivejong/springfieldtalentpipeline/web/CandidateController.java` (sync time note)
3. Update root `README.md` test count (currently claims "74 tests across 10 classes") to match the
   final JUnit test suite count after Step 6a, and note that `GET /characters/{id}` and event-name
   transition inputs remain intentionally unbuilt.
4. Acceptance criteria to carry into reconciled `SPEC.md`:
   - All backend unit and `@WebMvcTest` controller tests pass offline (`./gradlew test --tests '*Test'`).
   - Full `contextLoads` and Playwright suites (`verify`, `verify:error`, `verify:flow`,
     `verify:offer`) pass against a clean PostgreSQL database and live Gemini.
   - Zero high-severity concurrency or validation debt remaining from `SPEC.audit.md`.

---

## Step 6 — Expand automated test coverage & verify live stack (`FR-001`)

### Step 6a — Offline JUnit & `@WebMvcTest` suite (no Postgres, no Gemini)
Add focused unit and controller tests:
1. `src/test/java/com/jivejong/springfieldtalentpipeline/offer/OfferServiceTest.java` — in-range
   accept (`HIRED`), below-range and above-range decline (`WITHDRAWN`), fallback rationale text,
   non-positive/null `offerAmount` (`400`), wrong-stage refusal (`409`), unknown application (`404`).
2. `src/test/java/com/jivejong/springfieldtalentpipeline/offer/OccupationMatcherTest.java` — blank
   occupation, no matches, below `MIN_CONFIDENCE` (`0.0070`), unusable NULL percentiles, confident
   match, missing aggregate row (`NoSuchElementException`).
3. `src/test/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineServiceTest.java` —
   `createApplication` (success + initial transition row, missing candidate/requisition,
   `FILLED`/`CANCELLED` requisition rejected, duplicate active blocked, existing `HIRED` blocked,
   existing `REJECTED`/`WITHDRAWN` allowed), `transition` (valid move + audit row, invalid move
   `409` with no audit row), `history` (`404` on unknown ID).
4. `src/test/java/com/jivejong/springfieldtalentpipeline/ai/GeminiClientTest.java` — unconfigured
   key fails fast, HTTP 429 retry with fractional `Retry-After` and cap, non-429 fails fast,
   invalid JSON reply fails with `GeminiException`.
5. `src/test/java/com/jivejong/springfieldtalentpipeline/web/*ControllerTest.java` (`@WebMvcTest`)
   — verifies HTTP status mapping (`200`, `201`, `400`, `404`, `409` with `allowedNextStages`,
   `502` for Gemini and Simpsons API failures) and request/response JSON shapes.
6. Update `RecruiterFeedbackServiceTest.java` for `sessionId` existence/ownership checks and `404`
   on `listForApplication` for unknown application ID.

### Step 6b — Live verification (requires user go-ahead)
1. Start a disposable `postgres:16` Docker container (`springfield_test` DB) and run full
   `./gradlew test` (including `SpringfieldTalentPipelineApplicationTests.contextLoads`).
2. Start backend against the disposable DB + live Gemini key, run `POST /api/candidates/sync`,
   start Vite dev server, and run `npm run verify`, `npm run verify:error`, `npm run verify:flow`,
   and `npm run verify:offer` in `frontend/`.
3. Tear down the disposable container so the developer's persistent DB is never mutated.

---

## Step 7 — Operator cleanup (user action)

- Inspect gitignored `config/local.yml`, remove the unused `groq:` block noted in
  `docs/EngineeringLog.md:261`, and revoke the old Groq API key if still active.

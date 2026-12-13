<requirements_spec source="codebase_audit" version="0.1" project="SpringfieldTalentPipeline">
  <goal>
    <idea>A Spring Boot REST API and React demo frontend modeling a recruiting pipeline (ATS) backed by Simpsons character data, Gemini AI generation, and deterministic BLS wage-based offer evaluation.</idea>
    <problem>Demonstrates enterprise Java/Spring and React recruiting workflows (candidate sourcing, requisition matching, state-machine stage tracking, AI profiling/mock interviews, recruiter feedback, and salary offers) for portfolio/demo users without real candidate PII.</problem>
    <success>unknown</success>
    <actors>
      <actor>Recruiter / Demo User (via React web UI or REST API)</actor>
      <actor>Operator / Health Monitor (runs sync, inspects /actuator/health, manages config)</actor>
      <actor>The Simpsons API and CDN (upstream candidate and portrait source)</actor>
      <actor>Google Gemini API (upstream OpenAI-compatible LLM provider)</actor>
      <actor>PostgreSQL Database (persistence and full-text search engine)</actor>
    </actors>
  </goal>
  <tier>unset</tier>
  <requirements>
    <requirement id="FR-001" priority="unset" source="codebase" confidence="code_only">
      <title>Health endpoint with database details</title>
      <statement>Given a GET /actuator/health request, the system exposes only the health actuator endpoint with show-details always, reporting overall status and PostgreSQL db connectivity.</statement>
      <evidence kind="doc" ref="README.md:87-97"/>
      <evidence kind="code" ref="src/main/resources/application.yml:39-48"/>
      <evidence kind="code" ref="build.gradle:42"/>
    </requirement>
    <requirement id="FR-002" priority="unset" source="codebase" confidence="confirmed">
      <title>Candidate pool sync with pagination and failure isolation</title>
      <statement>Given POST /api/candidates/sync, the system fetches page 1 from The Simpsons API to obtain total pages, walks remaining pages serially with a configurable pause (default 200ms), upserts each character by externalId in its own REQUIRES_NEW transaction (preserving importedAt on updates), isolates per-record and post-page-1 page failures into a SyncSummary (capping failure details at 50 while reporting exact counts), and aborts with HTTP 502 if page 1 fails.</statement>
      <evidence kind="doc" ref="README.md:208-235"/>
      <evidence kind="doc" ref="docs/SIMPSONS_API.md:91-120"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSyncService.java:39-121"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateUpserter.java:31-70"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/CandidateController.java:82-92"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSyncServiceTest.java:41-107"/>
    </requirement>
    <requirement id="FR-003" priority="unset" source="codebase" confidence="confirmed">
      <title>Character status normalization with fallback</title>
      <statement>Given a raw status string from The Simpsons API, the system maps the seven known values (Alive, Deceased, Unknown, Fictional, Noncanon, Noncanon Deceased, Destroyed Icon) case- and whitespace-insensitively to CharacterStatus, and maps null, blank, or unrecognized values to UNKNOWN with a logged warning.</statement>
      <evidence kind="doc" ref="README.md:240-244"/>
      <evidence kind="doc" ref="docs/DATA_MODEL.md:21-39"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CharacterStatus.java:21-61"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/candidate/CharacterStatusTest.java:14-41"/>
    </requirement>
    <requirement id="FR-004" priority="unset" source="codebase" confidence="confirmed">
      <title>Candidate portrait URL resolution</title>
      <statement>Given a candidate's stored raw portraitPath, the system resolves portraitUrl at read time against simpsons.cdn-base-url (default https://cdn.thesimpsonsapi.com/500) without duplicating slashes, returning null when portraitPath is null or blank.</statement>
      <evidence kind="doc" ref="README.md:245-249"/>
      <evidence kind="doc" ref="docs/SIMPSONS_API.md:74-89"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/SimpsonsApiClient.java:50-58"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/CandidateController.java:75"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/candidate/SimpsonsApiClientPortraitTest.java:17-36"/>
    </requirement>
    <requirement id="FR-005" priority="unset" source="codebase" confidence="confirmed">
      <title>Candidate listing and substring search</title>
      <statement>Given GET /api/candidates with an optional q parameter, the system returns all candidates ordered alphabetically by name when q is absent or blank, or candidates whose name or occupation contains the trimmed q as a case-insensitive literal substring ordered by name, returning 200 with an empty array when nothing matches and omitting phrases.</statement>
      <evidence kind="doc" ref="README.md:251-262"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSearchService.java:31-39"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateRepository.java:22-34"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/CandidateController.java:40-76"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSearchServiceTest.java:28-74"/>
    </requirement>
    <requirement id="FR-006" priority="unset" source="codebase" confidence="doc_only">
      <title>Single-character detail fetch from The Simpsons API</title>
      <statement>Given a character ID, the system fetches single-character detail from GET /characters/{id} on The Simpsons API.</statement>
      <evidence kind="doc" ref="docs/SIMPSONS_API.md:20"/>
    </requirement>
    <requirement id="FR-007" priority="unset" source="codebase" confidence="confirmed">
      <title>Requisition creation and retrieval</title>
      <statement>Given POST /api/requisitions with non-blank title and targetKeywords, the system creates an OPEN requisition (trimming title and targetKeywords, defaulting openedDate to today, setting keywordsUpdatedAt) and returns 201, or 400 when title or targetKeywords is missing/blank; given GET /api/requisitions/{id}, the system returns the requisition or 404 if unknown.</statement>
      <evidence kind="doc" ref="README.md:114-115"/>
      <evidence kind="doc" ref="README.md:160-161"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/RequisitionService.java:31-56"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/RequisitionController.java:78-92"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/requisition/RequisitionServiceTest.java:103-108"/>
    </requirement>
    <requirement id="FR-008" priority="unset" source="codebase" confidence="confirmed">
      <title>Partial requisition update and keyword staleness clock</title>
      <statement>Given PATCH /api/requisitions/{id}, the system updates only non-null fields (title, department, targetKeywords, hiringManager, status), rejects blank title or targetKeywords with 400, and advances keywordsUpdatedAt only when the trimmed targetKeywords text genuinely differs from the stored value.</statement>
      <evidence kind="doc" ref="README.md:116"/>
      <evidence kind="doc" ref="docs/DATA_MODEL.md:82-88"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/RequisitionService.java:63-99"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/Requisition.java:94-99"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/RequisitionController.java:102-112"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/requisition/RequisitionServiceTest.java:41-101"/>
    </requirement>
    <requirement id="FR-009" priority="unset" source="codebase" confidence="code_only">
      <title>Full-text-search candidate matching for a requisition</title>
      <statement>Given GET /api/requisitions/{id}/matches?limit=, the system queries PostgreSQL full-text search over candidate.occupation using OR-rewritten plainto_tsquery('english', targetKeywords), ranked by ts_rank(..., 1) descending then name ascending up to max(1, limit) (default 20), returning 404 if the requisition does not exist.</statement>
      <evidence kind="doc" ref="README.md:117"/>
      <evidence kind="doc" ref="README.md:288-303"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/CandidateMatchRepository.java:64-85"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/RequisitionMatchingService.java:23-33"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/RequisitionController.java:115-128"/>
      <evidence kind="code" ref="src/main/resources/data.sql:10-12"/>
    </requirement>
    <requirement id="FR-010" priority="unset" source="codebase" confidence="conflict">
      <title>Application creation and active-duplicate enforcement</title>
      <statement>Given POST /api/applications with candidateId and requisitionId, the system returns 400 if either ID is null, 404 if candidate or requisition does not exist, 409 if an existing application for the pair has PipelineStage.isActive() true (SOURCED, SCREENING, INTERVIEWING, OFFER), or creates a SOURCED application (201) with an initial stage_transition row (fromStage null). Conflicts with docs/DATA_MODEL.md:103, which defines active as non-Rejected/non-Withdrawn (implying HIRED blocks re-application).</statement>
      <evidence kind="doc" ref="docs/DATA_MODEL.md:103"/>
      <evidence kind="doc" ref="docs/EngineeringLog.md:284"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineService.java:47-70"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineStage.java:22-24"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java:87-95"/>
    </requirement>
    <requirement id="FR-011" priority="unset" source="codebase" confidence="confirmed">
      <title>Pipeline state-machine transition table</title>
      <statement>Given an application's current stage, the state machine allows only single-step forward transitions (SOURCED to SCREENING to INTERVIEWING to OFFER to HIRED) plus REJECTED and WITHDRAWN from any active stage, forbids backward or skipped moves, and treats HIRED, REJECTED, and WITHDRAWN as terminal stages with no outgoing transitions.</statement>
      <evidence kind="doc" ref="README.md:188-205"/>
      <evidence kind="doc" ref="docs/PIPELINE_STATE_MACHINE.md:14-25"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineStateMachineConfig.java:32-108"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineTransitionRules.java:26-43"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineStateMachineConfigTest.java:32-113"/>
    </requirement>
    <requirement id="FR-012" priority="unset" source="codebase" confidence="conflict">
      <title>Stage transition endpoint and audit recording</title>
      <statement>Given POST /api/applications/{id}/transition with upper-case toStage and optional note, the system validates the requested move against the state machine, updates currentStage and inserts a stage_transition row on success (200), or returns 409 with currentStage, requestedStage, and allowedNextStages without writing an audit row (400 if toStage is null, 404 if application unknown). Conflicts with docs/PIPELINE_STATE_MACHINE.md:53, which states the endpoint accepts a target stage or event name.</statement>
      <evidence kind="doc" ref="docs/PIPELINE_STATE_MACHINE.md:51-57"/>
      <evidence kind="doc" ref="README.md:305-321"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineService.java:77-125"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java:59"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java:106-113"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/ApiExceptionHandler.java:31-40"/>
    </requirement>
    <requirement id="FR-013" priority="unset" source="codebase" confidence="code_only">
      <title>Application detail and transition history retrieval</title>
      <statement>Given GET /api/applications/{id}, the system returns the application with its machine-derived allowedNextStages (404 if unknown); given GET /api/applications/{id}/history, the system returns stage_transition rows ordered oldest first (returning 200 with an empty array even if id does not exist).</statement>
      <evidence kind="doc" ref="README.md:124"/>
      <evidence kind="doc" ref="README.md:126"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineService.java:128-149"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java:97-100"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java:116-119"/>
    </requirement>
    <requirement id="FR-014" priority="unset" source="codebase" confidence="confirmed">
      <title>Optional Gemini API configuration</title>
      <statement>Given GEMINI_API_KEY or gemini.api-key in config/local.yml, the system binds GeminiProperties (default base URL https://generativelanguage.googleapis.com/v1beta/openai and model gemini-3.1-flash-lite for profile and interview); when absent, the application starts normally with isConfigured() false and non-AI endpoints remain usable.</statement>
      <evidence kind="doc" ref="README.md:64-75"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/config/GeminiProperties.java:13-44"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/config/GeminiProperties.java:137-160"/>
      <evidence kind="code" ref="src/main/resources/application.yml:63-80"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/config/GeminiPropertiesTest.java:16-40"/>
    </requirement>
    <requirement id="FR-015" priority="unset" source="codebase" confidence="confirmed">
      <title>Cache-aside AI candidate profile and fit score generation</title>
      <statement>Given POST /api/applications/{id}/ai-profile?refresh=, the system returns the cached AiCandidateProfile (origin CACHED, tokens null) when present, refresh is false, and keywordsUpdatedAt is not after generatedAt; otherwise it calls Gemini outside any DB transaction for structured {bio, fitScore, fitRationale}, persists in a REQUIRES_NEW transaction (overwriting in place per application), recovers from concurrent-insert DataIntegrityViolationException by returning the winning row as CACHED, and reports origin (GENERATED_FIRST_TIME, REGENERATED_KEYWORDS_CHANGED, REGENERATED_ON_REQUEST, or CACHED).</statement>
      <evidence kind="doc" ref="README.md:132"/>
      <evidence kind="doc" ref="README.md:324-354"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfileService.java:79-152"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfileStore.java:30-57"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/CandidateProfileGenerator.java:28-151"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java:159-163"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfileServiceTest.java:93-202"/>
    </requirement>
    <requirement id="FR-016" priority="unset" source="codebase" confidence="code_only">
      <title>Cached-only AI profile read</title>
      <statement>Given GET /api/applications/{id}/ai-profile, the system returns the stored AiCandidateProfile with origin CACHED and tokens null without calling Gemini, or 404 if no profile exists for that application.</statement>
      <evidence kind="doc" ref="README.md:133"/>
      <evidence kind="doc" ref="README.md:161"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java:166-174"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfileService.java:154-157"/>
    </requirement>
    <requirement id="FR-017" priority="unset" source="codebase" confidence="confirmed">
      <title>Single-shot AI mock interview generation and failure recording</title>
      <statement>Given POST /api/applications/{id}/mock-interview, the system calls Gemini outside any DB transaction to generate structured turns, overallAssessment, and overallRating, drops turns with blank/null question or answer, sorts and renumbers remaining turns sequentially from 1, appends a new GENERATED session (201) rather than overwriting prior sessions, and persists a FAILED session in a REQUIRES_NEW transaction before throwing GeminiException (502) when Gemini fails or yields zero usable turns.</statement>
      <evidence kind="doc" ref="README.md:134"/>
      <evidence kind="doc" ref="README.md:356-392"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewService.java:60-138"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewStore.java:28-49"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewGenerator.java:33-171"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java:226-231"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewServiceTest.java:95-196"/>
    </requirement>
    <requirement id="FR-018" priority="unset" source="codebase" confidence="code_only">
      <title>Mock interview listing and transcript retrieval</title>
      <statement>Given GET /api/applications/{id}/mock-interviews, the system returns summaries (with eagerly loaded turnCount) of all sessions for that application ordered newest first (200 with empty array if id is unknown); given GET /api/mock-interviews/{sessionId}, the system returns the full transcript with tokens null or 404 if unknown.</statement>
      <evidence kind="doc" ref="README.md:135-136"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java:234-245"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/MockInterviewController.java:25-29"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewSessionRepository.java:18-22"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewStore.java:51-59"/>
    </requirement>
    <requirement id="FR-019" priority="unset" source="codebase" confidence="code_only">
      <title>Gemini structured JSON client with rate-limit retry</title>
      <statement>Given an AI generation call, GeminiClient throws GeminiException (502) if no API key is configured, sends a strict json_schema chat-completions POST with Bearer auth, retries HTTP 429 up to 4 attempts honoring fractional-second Retry-After or 2s/4s/8s backoff, fails fast on non-429 HTTP errors or unparseable JSON replies, and logs token usage.</statement>
      <evidence kind="doc" ref="README.md:159"/>
      <evidence kind="doc" ref="docs/AI_FEATURES.md:58-64"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/GeminiClient.java:68-208"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/ApiExceptionHandler.java:53-56"/>
    </requirement>
    <requirement id="FR-020" priority="unset" source="codebase" confidence="confirmed">
      <title>Recruiter feedback recording and retrieval</title>
      <statement>Given POST /api/applications/{id}/feedback with required integer rating in 1-5 and optional sessionId and comments, the system verifies the application exists (404 if unknown), rejects missing or out-of-range ratings with 400, and stores RecruiterFeedback separately from AI interview assessments (201); given GET /api/applications/{id}/feedback, the system returns feedback ordered newest first.</statement>
      <evidence kind="doc" ref="README.md:149-150"/>
      <evidence kind="doc" ref="docs/DATA_MODEL.md:160-174"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/RecruiterFeedbackService.java:25-42"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java:272-285"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/pipeline/RecruiterFeedbackServiceTest.java:31-72"/>
    </requirement>
    <requirement id="FR-021" priority="unset" source="codebase" confidence="code_only">
      <title>Startup FTS index creation and idempotent BLS wage seeding</title>
      <statement>Given application startup against PostgreSQL, Hibernate updates tables and Spring SQL initialization executes data.sql (creating GIN full-text indexes on candidate.occupation and occupation_wage.occ_title) and db/occupation_wage_seed.sql (inserting 831 May 2025 BLS total and detailed SOC wage rows with ON CONFLICT (soc_code) DO NOTHING).</statement>
      <evidence kind="doc" ref="README.md:410-418"/>
      <evidence kind="code" ref="src/main/resources/application.yml:24-37"/>
      <evidence kind="code" ref="src/main/resources/data.sql:10-19"/>
      <evidence kind="code" ref="src/main/resources/db/occupation_wage_seed.sql:19-851"/>
    </requirement>
    <requirement id="FR-022" priority="unset" source="codebase" confidence="code_only">
      <title>Deterministic BLS wage-backed salary offer evaluation</title>
      <statement>Given POST /api/applications/{id}/offer with positive integer offerAmount (400 if null or non-positive), the system verifies the application exists (404) and is at OFFER (409 otherwise), matches candidate.occupation against non-aggregate occupation_wage.occ_title via PostgreSQL FTS requiring ts_rank at least 0.0070 and non-null pct10/pct90 (falling back to 00-0000 All Occupations), accepts iff offerAmount is within [pct10, pct90], persists an OfferDecision with templated rationale, transitions the application via PipelineService to HIRED (ACCEPTED) or WITHDRAWN (DECLINED), and returns 201.</statement>
      <evidence kind="doc" ref="README.md:142"/>
      <evidence kind="doc" ref="README.md:394-423"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferService.java:70-157"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OccupationMatcher.java:36"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OccupationMatcher.java:53-99"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OccupationWageRepository.java:24-54"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java:347-357"/>
    </requirement>
    <requirement id="FR-023" priority="unset" source="codebase" confidence="code_only">
      <title>Stored offer decision retrieval</title>
      <statement>Given GET /api/applications/{id}/offer, the system returns the stored OfferDecision together with currentStage, allowedNextStages, and fellBackToAggregate, or 404 if no offer exists for that application.</statement>
      <evidence kind="doc" ref="README.md:143"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java:360-369"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferService.java:134-137"/>
    </requirement>
    <requirement id="FR-024" priority="unset" source="codebase" confidence="confirmed">
      <title>Four-page React demo flow with state preservation and API proxy</title>
      <statement>Given the React frontend served via Vite (proxying /api to http://localhost:8080), the user steps through four state-managed pages (Requisition and Ranked Matches, Fit Score, Mock Interview, Decision) where inactive pages stay mounted/hidden so Back/Forward preserves results without repeating Gemini calls, FitScore guards against React StrictMode duplicate POSTs with a ref, and New requisition resets state while discarding stale in-flight interview responses.</statement>
      <evidence kind="doc" ref="README.md:425-437"/>
      <evidence kind="doc" ref="frontend/README.md:3-16"/>
      <evidence kind="code" ref="frontend/vite.config.js:15-26"/>
      <evidence kind="code" ref="frontend/src/App.jsx:22-204"/>
      <evidence kind="code" ref="frontend/src/components/FitScore.jsx:26-51"/>
      <evidence kind="code" ref="frontend/src/components/RequisitionForm.jsx:10-77"/>
      <evidence kind="code" ref="frontend/src/components/MatchList.jsx:13-80"/>
      <evidence kind="code" ref="frontend/src/components/Interview.jsx:11-60"/>
      <evidence kind="code" ref="frontend/src/components/PageNav.jsx:5-27"/>
      <evidence kind="test" ref="frontend/scripts/verify-stage-b.mjs:81-232"/>
    </requirement>
    <requirement id="FR-025" priority="unset" source="codebase" confidence="confirmed">
      <title>Frontend one-step offer walk and reject controls</title>
      <statement>Given an active application on the Decision page, submitting a positive integer salary in OfferForm sequentially transitions the application to OFFER before posting POST /offer, renders the ACCEPTED (HIRED) or DECLINED (WITHDRAWN) outcome with matched SOC or fallback label, and hides the one-shot form; clicking Reject moves directly to REJECTED.</statement>
      <evidence kind="doc" ref="frontend/README.md:10-11"/>
      <evidence kind="doc" ref="frontend/README.md:59-62"/>
      <evidence kind="code" ref="frontend/src/components/PipelineActions.jsx:41-82"/>
      <evidence kind="code" ref="frontend/src/components/PipelineActions.jsx:103-150"/>
      <evidence kind="code" ref="frontend/src/components/OfferForm.jsx:19-112"/>
      <evidence kind="test" ref="frontend/scripts/verify-offer.mjs:98-153"/>
      <evidence kind="test" ref="frontend/scripts/verify-stage-b.mjs:189-225"/>
    </requirement>
    <requirement id="FR-026" priority="unset" source="codebase" confidence="confirmed">
      <title>Frontend candidate search panel with 50-row cap and four render states</title>
      <statement>Given the collapsible Show candidate search panel (closed on initial load), the frontend queries /api/candidates with abortable fetches, renders distinct loading, error, empty, and results states, caps DOM rows at 50 while reporting the true total count, and recovers on subsequent searches after empty or failed responses.</statement>
      <evidence kind="doc" ref="frontend/README.md:47-49"/>
      <evidence kind="doc" ref="frontend/README.md:87-98"/>
      <evidence kind="code" ref="frontend/src/components/CandidateSearch.jsx:10-88"/>
      <evidence kind="code" ref="frontend/src/components/Status.jsx:11-44"/>
      <evidence kind="code" ref="frontend/src/App.jsx:29"/>
      <evidence kind="code" ref="frontend/src/App.jsx:193-202"/>
      <evidence kind="test" ref="frontend/scripts/verify.mjs:78-129"/>
      <evidence kind="test" ref="frontend/scripts/verify-error.mjs:6-32"/>
    </requirement>
    <requirement id="FR-027" priority="unset" source="codebase" confidence="conflict">
      <title>LLM provider, model selection, and reasoning parameters</title>
      <statement>Given an AI generation request, the code calls Google Gemini's OpenAI-compatible endpoint with gemini-3.1-flash-lite for both profile and interview, reasoning_effort low, and no reasoning_format; conflicts with docs/README.md, docs/AI_FEATURES.md, docs/DATA_MODEL.md, and docs/IMPLEMENTATION_PLAN.md, which specify Groq API with openai/gpt-oss-20b (profile), openai/gpt-oss-120b (interview), and reasoning_format hidden.</statement>
      <evidence kind="doc" ref="README.md:33"/>
      <evidence kind="doc" ref="docs/AI_FEATURES.md:3"/>
      <evidence kind="doc" ref="docs/AI_FEATURES.md:19"/>
      <evidence kind="doc" ref="docs/AI_FEATURES.md:25"/>
      <evidence kind="doc" ref="docs/AI_FEATURES.md:70"/>
      <evidence kind="doc" ref="docs/README.md:20"/>
      <evidence kind="code" ref="src/main/resources/application.yml:63-72"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/GeminiChat.java:21-27"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/config/GeminiProperties.java:137-144"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/config/GeminiPropertiesTest.java:33-40"/>
    </requirement>
    <requirement id="FR-028" priority="unset" source="codebase" confidence="tested">
      <title>Uniform sync timestamp across a single sync run</title>
      <statement>Given a candidate sync run (syncAll), every upserted character in that run is stamped with the exact same startedAt Instant for lastSyncedAt (and importedAt when newly created).</statement>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSyncService.java:40"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSyncService.java:57"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSyncService.java:62"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSyncService.java:104"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSyncServiceTest.java:109-120"/>
    </requirement>
    <requirement id="FR-029" priority="unset" source="codebase" confidence="tested">
      <title>Defensive clamping of out-of-range AI scores and ratings</title>
      <statement>Given a Gemini structured reply whose fitScore is outside 0-100 or whose mock interview overallRating is outside 1-5, the system clamps fitScore into [0, 100] and overallRating into [1, 5] (preserving null rating) before saving.</statement>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfileService.java:132"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfileService.java:163-165"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewService.java:99"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewService.java:141-143"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfileServiceTest.java:205-216"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewServiceTest.java:175-184"/>
    </requirement>
  </requirements>
  <data_contracts>
    <contract id="DC-01" external="true">
      The Simpsons API GET /characters?page={n} JSON: {count:int, next:string?, prev:string?, pages:int, results:[{id:int, age:int?, gender:string?, name:string, occupation:string?, portrait_path:string?, phrases:string[]?, status:string?}]}; unknown fields (e.g. birthdate) ignored. Portrait CDN URL: {simpsons.cdn-base-url}{portrait_path} (widths 200/500/1280).
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/SimpsonsCharacterPage.java:9-14"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/SimpsonsCharacter.java:12-20"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/SimpsonsApiClient.java:31-58"/>
    </contract>
    <contract id="DC-02" external="true">
      Google Gemini OpenAI-compatible POST /chat/completions JSON: Bearer Authorization header; request {model, messages:[{role,content}], response_format:{type:"json_schema", json_schema:{name, strict:true, schema}}, reasoning_effort, temperature, max_completion_tokens}; response {choices:[{message:{role,content}, finish_reason}], usage:{prompt_tokens, completion_tokens, total_tokens}, model}. Structured payload schemas: candidate_profile ({bio, fitScore 0-100, fitRationale}) and mock_interview ({turns[5..8]:[{questionNumber, question, answer}], overallAssessment, overallRating 1-5}).
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/GeminiChat.java:20-65"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/CandidateProfileGenerator.java:124-151"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewGenerator.java:136-171"/>
    </contract>
    <contract id="DC-03" external="true">
      Candidate REST API: GET /api/candidates?q= returns CandidateResponse[] ({id, externalId, name, age, gender, occupation, characterStatus, portraitUrl}); POST /api/candidates/sync returns SyncSummary ({startedAt, durationMs, pagesExpected, pagesFetched, pagesFailed, recordsSeen, created, updated, failed, failures:[{externalId, name, reason}]}); 502 error shape {error, detail}.
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/CandidateController.java:40-92"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/SyncSummary.java:13-25"/>
    </contract>
    <contract id="DC-04" external="true">
      Requisition REST API: POST /api/requisitions accepts {title, department, targetKeywords, hiringManager, openedDate} returning 201 RequisitionResponse ({id, title, department, targetKeywords, hiringManager, status, openedDate}); GET /api/requisitions/{id} and PATCH /api/requisitions/{id} ({title?, department?, targetKeywords?, hiringManager?, status?}) return RequisitionResponse; GET /api/requisitions/{id}/matches?limit= returns MatchResponse[] ({candidateId, externalId, name, occupation, characterStatus, rank}).
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/RequisitionController.java:34-128"/>
    </contract>
    <contract id="DC-05" external="true">
      Applications, AI, Offer, Feedback, and Error REST API: POST/GET /api/applications and POST /{id}/transition ({toStage, note}) return ApplicationResponse ({id, candidateId, requisitionId, currentStage, allowedNextStages, createdAt, updatedAt}); GET /{id}/history returns TransitionResponse[]; POST/GET /{id}/ai-profile returns AiProfileResponse ({applicationId, bio, fitScore, fitRationale, modelUsed, generatedAt, cached, origin, tokens}); POST /{id}/mock-interview and GET /api/mock-interviews/{sessionId} return InterviewResponse; GET /{id}/mock-interviews returns InterviewSummaryResponse[]; POST/GET /{id}/feedback uses FeedbackRequest/FeedbackResponse; POST/GET /{id}/offer uses OfferRequest ({offerAmount}) and OfferResponse; ApiExceptionHandler returns ErrorResponse ({error}) for 400/404/409/502 and InvalidTransitionResponse ({error, currentStage, requestedStage, allowedNextStages}) for 409 invalid transitions.
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java:56-369"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/MockInterviewController.java:25-29"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/ApiExceptionHandler.java:23-61"/>
    </contract>
    <contract id="DC-06" external="false">
      PostgreSQL tables candidate (id UUID PK, external_id INT UNIQUE NOT NULL, name NOT NULL, age INT, gender, occupation TEXT, character_status VARCHAR(32) NOT NULL, portrait_path, imported_at TIMESTAMPTZ NOT NULL, last_synced_at TIMESTAMPTZ NOT NULL) and candidate_phrase (candidate_id UUID FK, phrase_order INT, phrase TEXT), plus GIN index idx_candidate_occupation_fts on to_tsvector('english', coalesce(occupation, '')). Retained indefinitely; re-sync updates in place.
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/Candidate.java:29-79"/>
      <evidence kind="code" ref="src/main/resources/data.sql:10-12"/>
    </contract>
    <contract id="DC-07" external="false">
      PostgreSQL table requisition (id UUID PK, title NOT NULL, department, target_keywords TEXT NOT NULL, hiring_manager, status VARCHAR(32) NOT NULL, opened_date DATE NOT NULL, keywords_updated_at TIMESTAMPTZ NOT NULL). Retained indefinitely.
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/Requisition.java:16-48"/>
    </contract>
    <contract id="DC-08" external="false">
      PostgreSQL tables job_application (id UUID PK, candidate_id UUID NOT NULL indexed, requisition_id UUID NOT NULL indexed, current_stage VARCHAR(32) NOT NULL, created_at TIMESTAMPTZ NOT NULL, updated_at TIMESTAMPTZ NOT NULL) and stage_transition (id UUID PK, application_id UUID NOT NULL indexed, from_stage VARCHAR(32), to_stage VARCHAR(32) NOT NULL, transitioned_at TIMESTAMPTZ NOT NULL, note TEXT). No DB foreign keys; retained indefinitely.
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/JobApplication.java:25-53"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/StageTransition.java:16-42"/>
    </contract>
    <contract id="DC-09" external="false">
      PostgreSQL table ai_candidate_profile (id UUID PK, application_id UUID UNIQUE NOT NULL uk_ai_profile_application, generated_bio TEXT NOT NULL, fit_score INT NOT NULL, fit_rationale TEXT NOT NULL, model_used NOT NULL, generated_at TIMESTAMPTZ NOT NULL). No DB FK; overwritten in place on refresh/staleness.
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfile.java:20-51"/>
    </contract>
    <contract id="DC-10" external="false">
      PostgreSQL tables mock_interview_session (id UUID PK, application_id UUID NOT NULL indexed, status VARCHAR(16) NOT NULL, overall_assessment TEXT, overall_rating INT, model_used NOT NULL, generated_at TIMESTAMPTZ NOT NULL) and mock_interview_turn (id UUID PK, session_id UUID FK NOT NULL, question_number INT NOT NULL, question TEXT NOT NULL, answer TEXT NOT NULL). Append-only per generation attempt.
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewSession.java:28-68"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewTurn.java:15-36"/>
    </contract>
    <contract id="DC-11" external="false">
      PostgreSQL table recruiter_feedback (id UUID PK, application_id UUID NOT NULL indexed, session_id UUID indexed, rating INT NOT NULL, comments TEXT, created_at TIMESTAMPTZ NOT NULL). No DB foreign keys; append-only.
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/RecruiterFeedback.java:23-51"/>
    </contract>
    <contract id="DC-12" external="false">
      PostgreSQL tables occupation_wage (soc_code VARCHAR(16) PK, occ_title TEXT NOT NULL, pct10 INT, pct25 INT, median INT, pct75 INT, pct90 INT) with GIN index idx_occupation_wage_title_fts and 831-row idempotent BLS OEWS May 2025 seed (6 rows with NULL percentiles), and offer_decision (id UUID PK, application_id UUID NOT NULL indexed, offer_amount INT NOT NULL, matched_soc_code VARCHAR(16) NOT NULL, matched_occupation_title TEXT NOT NULL, wage_range_low INT NOT NULL, wage_range_high INT NOT NULL, decision VARCHAR(16) NOT NULL, decision_rationale TEXT NOT NULL, decided_at TIMESTAMPTZ NOT NULL). No DB FK or unique constraint on offer_decision.application_id.
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OccupationWage.java:18-45"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferDecision.java:26-64"/>
      <evidence kind="code" ref="src/main/resources/data.sql:17-19"/>
      <evidence kind="code" ref="src/main/resources/db/occupation_wage_seed.sql:19-851"/>
    </contract>
    <contract id="DC-13" external="false">
      Configuration contract: src/main/resources/application.yml optionally imports ./config/local.yml (gitignored; template in config/local.yml.example) and binds env vars DB_URL, DB_USERNAME, DB_PASSWORD, GEMINI_API_KEY, plus simpsons.* and gemini.* properties.
      <evidence kind="code" ref="src/main/resources/application.yml:1-84"/>
      <evidence kind="code" ref="config/local.yml.example:1-12"/>
    </contract>
  </data_contracts>
  <components>
    <component class="required" requirement="FR-001" ref="src/main/java/com/jivejong/springfieldtalentpipeline/SpringfieldTalentPipelineApplication.java:11">Spring Boot entry point enabling GeminiProperties and SimpsonsApiProperties.<evidence>Entry point loaded by SpringfieldTalentPipelineApplicationTests.java:11-17.</evidence></component>
    <component class="required" requirement="FR-002" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/CandidateController.java:24">REST controller exposing GET /api/candidates and POST /api/candidates/sync.<evidence>Mapped at /api/candidates; called by frontend/src/lib/api.js:56-57 and README.md:107-108.</evidence></component>
    <component class="required" requirement="FR-002" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSyncService.java:21">Paginated serial candidate sync orchestrator with failure isolation.<evidence>Injected into CandidateController.java:26; verified by CandidateSyncServiceTest.java (5 tests).</evidence></component>
    <component class="required" requirement="FR-002" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateUpserter.java:18">Per-record REQUIRES_NEW transactional candidate upserter bean.<evidence>Injected into CandidateSyncService.java:29; mocked in CandidateSyncServiceTest.java:26.</evidence></component>
    <component class="required" requirement="FR-002" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/SimpsonsApiClient.java:10">HTTP client for The Simpsons API pagination and portrait URL assembly, configured by SimpsonsApiProperties.<evidence>Injected into CandidateSyncService.java:28 and CandidateController.java:28; portrait logic tested by SimpsonsApiClientPortraitTest.java (3 tests).</evidence></component>
    <component class="required" requirement="FR-003" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/Candidate.java:34">Candidate JPA entity, CandidateRepository, and CharacterStatus enum.<evidence>Used across candidate/, pipeline/, ai/, offer/, requisition/; CharacterStatus tested by CharacterStatusTest.java (13 tests).</evidence></component>
    <component class="required" requirement="FR-007" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/RequisitionService.java:21">Requisition lifecycle service with RequisitionController, Requisition entity, RequisitionRepository, and RequisitionStatus.<evidence>Injected into RequisitionController.java:25; verified by RequisitionServiceTest.java (8 tests).</evidence></component>
    <component class="required" requirement="FR-009" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/RequisitionMatchingService.java:10">PostgreSQL FTS candidate matching service with CandidateMatchRepository and CandidateMatch projection.<evidence>Injected into RequisitionController.java:26; called by frontend/src/lib/api.js:63-64.</evidence></component>
    <component class="required" requirement="FR-010" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java:35">REST controller for applications, transitions, history, AI profiles, mock interviews, feedback, and offers.<evidence>Mapped at /api/applications; called by frontend/src/lib/api.js:66-107.</evidence></component>
    <component class="required" requirement="FR-010" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineService.java:24">Application creation, state-machine transition execution, and history service with JobApplication and StageTransition entities/repositories.<evidence>Injected into JobApplicationController.java:37 and OfferService.java:53.</evidence></component>
    <component class="required" requirement="FR-011" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineStateMachineConfig.java:21">Spring Statemachine transition table with PipelineStage, PipelineEvent, and PipelineTransitionRules.<evidence>Wired into PipelineService.java:28,87,136; verified by PipelineStateMachineConfigTest.java (12 tests).</evidence></component>
    <component class="required" requirement="FR-020" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/RecruiterFeedbackService.java:11">Human recruiter feedback service with RecruiterFeedback entity and repository.<evidence>Injected into JobApplicationController.java:40; verified by RecruiterFeedbackServiceTest.java (8 tests).</evidence></component>
    <component class="required" requirement="FR-019" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/GeminiClient.java:24">Structured JSON HTTP client for Gemini with 429 retry, GeminiChat wire DTOs, GeminiProperties, and GeminiException.<evidence>Injected into CandidateProfileGenerator.java:66 and MockInterviewGenerator.java:77; GeminiProperties tested by GeminiPropertiesTest.java (3 tests).</evidence></component>
    <component class="required" requirement="FR-015" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfileService.java:27">Cache-aside AI profile service with AiCandidateProfileStore, CandidateProfileGenerator, AiCandidateProfile, and repository.<evidence>Injected into JobApplicationController.java:38; verified by AiCandidateProfileServiceTest.java (9 tests).</evidence></component>
    <component class="required" requirement="FR-017" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewService.java:32">Mock interview generation/query service with MockInterviewStore, MockInterviewGenerator, MockInterviewSession/Turn, status, and repository.<evidence>Injected into JobApplicationController.java:39 and MockInterviewController.java:18; verified by MockInterviewServiceTest.java (7 tests).</evidence></component>
    <component class="required" requirement="FR-022" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferService.java:40">Deterministic BLS wage-based offer evaluation service with OccupationMatcher, OccupationWage, OfferDecision, OfferOutcome, and repositories.<evidence>Injected into JobApplicationController.java:41; exercised end-to-end by frontend/scripts/verify-offer.mjs.</evidence></component>
    <component class="required" requirement="FR-012" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/ApiExceptionHandler.java:16">Global REST exception handler mapping domain/upstream exceptions to HTTP 400, 404, 409, and 502.<evidence>@RestControllerAdvice handling InvalidTransitionException, DuplicateApplicationException, NoSuchElementException, GeminiException, IllegalArgumentException.</evidence></component>
    <component class="required" requirement="FR-001" ref="src/main/resources/application.yml:1">Spring Boot runtime configuration for Postgres, JPA, SQL init, Actuator, Simpsons API, and Gemini.<evidence>Loaded at boot; defines datasource, actuator health, simpsons.*, and gemini.* properties.</evidence></component>
    <component class="required" requirement="FR-021" ref="src/main/resources/data.sql:1">Startup SQL scripts (data.sql and db/occupation_wage_seed.sql) creating FTS GIN indexes and seeding 831 BLS wage rows.<evidence>Referenced by spring.sql.init.data-locations in application.yml:37.</evidence></component>
    <component class="required" requirement="FR-024" ref="frontend/src/App.jsx:22">React 19 / Vite 8 demo shell, Vite /api proxy, api.js client, RequisitionForm, MatchList, FitScore, Interview, and PageNav.<evidence>Mounted by frontend/src/main.jsx:6-9; exercised by frontend/scripts/verify-stage-b.mjs.</evidence></component>
    <component class="required" requirement="FR-025" ref="frontend/src/components/PipelineActions.jsx:14">Decision, OfferForm/OfferOutcome, CandidateSearch, and Status UI components.<evidence>Rendered by frontend/src/App.jsx:184,201; exercised by frontend/scripts/verify.mjs, verify-error.mjs, and verify-offer.mjs.</evidence></component>
    <component class="incidental" requirement="FR-012" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/StageTransitionRecorder.java:18">State machine listener that only buffers (from, to) in memory while PipelineService writes the DB row with a fallback to (current, landed).<evidence>Grep: 5 hits, single caller PipelineService.java:84,117-119,153; fallback at line 119 bypasses it if not exactly 1 event recorded.</evidence></component>
    <component class="incidental" requirement="FR-002" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/CandidateController.java:88-92">Controller-local SimpsonsApiException handler duplicating ApiExceptionHandler with a different JSON shape ({error, detail}).<evidence>Only @ExceptionHandler outside ApiExceptionHandler.java; returns Map instead of ErrorResponse.</evidence></component>
    <component class="incidental" requirement="FR-005" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSearchService.java:15">Single-caller pass-through service wrapping two CandidateRepository queries.<evidence>Only injected in CandidateController.java:27; 7 executable lines.</evidence></component>
    <component class="incidental" requirement="FR-018" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/MockInterviewController.java:16">Single-endpoint controller that reuses JobApplicationController.InterviewResponse.<evidence>One @GetMapping("/{sessionId}") method delegating to MockInterviewService.getWithTurns.</evidence></component>
    <component class="incidental" requirement="FR-024" ref="frontend/src/components/FitScore.jsx:32">AbortController instantiated and passed to api.aiProfile, never aborted on cleanup.<evidence>FitScore.jsx:32,36,42,50 creates controller and checks AbortError, but returns undefined from useEffect cleanup.</evidence></component>
    <component class="speculative" requirement="FR-014" ref="src/main/java/com/jivejong/springfieldtalentpipeline/config/GeminiProperties.java:137-160">Separate gemini.models.profile and gemini.models.interview properties left over from the Groq 20B/120B split.<evidence>Both default to gemini-3.1-flash-lite in GeminiProperties.java:140,143 and application.yml:67-68.</evidence></component>
    <component class="speculative" requirement="none" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OccupationWage.java:35-42">Seeded pct25, median, and pct75 wage columns and getters.<evidence>Grep: getPct25, getMedian, getPct75 each have 1 hit (declaration only); OfferService uses only pct10 and pct90.</evidence></component>
    <component class="speculative" requirement="none" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferDecisionRepository.java:12">Multi-offer query findByApplicationIdOrderByDecidedAtDesc despite one-shot offer design.<evidence>Grep: 1 hit (declaration only); 0 callers.</evidence></component>
    <component class="speculative" requirement="none" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/JobApplicationRepository.java:11">Query method findByRequisitionId for listing applications per requisition.<evidence>Grep: 1 hit (declaration only); 0 callers.</evidence></component>
    <component class="speculative" requirement="none" ref="frontend/src/lib/api.js:21-23">Client helpers ApiError.isNetworkFailure and api.offer.<evidence>Grep: isNetworkFailure 1 hit (declaration only); api.offer 0 callers in frontend/src/.</evidence></component>
    <component class="speculative" requirement="none" ref="frontend/src/components/PipelineActions.jsx:14">Optional props PipelineActions.onStageChange and RequisitionForm.disabled.<evidence>Grep: onStageChange 2 hits (both inside PipelineActions.jsx); App.jsx:132,184 passes neither prop.</evidence></component>
    <component class="dead" requirement="none" ref="frontend/src/components/PipelineActions.jsx:85-101">Commented-out terminal 409 probe UI and unreachable probeSecondTransition/probing/rejection state.<evidence>Grep: probeSecondTransition only referenced in commented JSX at PipelineActions.jsx:151-190.</evidence></component>
    <component class="dead" requirement="none" ref="endpoints.txt:1">Stale UTF-16 Select-String controller dump committed before the Offer stage.<evidence>Unreferenced anywhere; omits /offer endpoints present in JobApplicationController.java:347-369.</evidence></component>
    <component class="dead" requirement="none" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/SyncSummary.java:27">Unused helper methods SyncSummary.totalPersisted() and CharacterStatus.apiValue().<evidence>Grep: totalPersisted 1 hit (declaration); apiValue() method has 0 external callers (field read internally at CharacterStatus.java:33).</evidence></component>
    <component class="dead" requirement="none" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/RequisitionMatchingService.java:12">Unused constant DEFAULT_MAX_RESULTS and getter DuplicateApplicationException.getExistingApplicationId().<evidence>Grep: 1 hit each (declaration only); RequisitionController.java:118 hardcodes "20".</evidence></component>
    <component class="dead" requirement="none" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/StageTransitionRecorder.java:37">Unused package-private method StageTransitionRecorder.all().<evidence>Grep: 1 hit (declaration only); PipelineService calls only single().</evidence></component>
    <component class="dead" requirement="none" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferDecision.java:131-138">Unused helpers OfferDecision.wasAccepted(), OfferDecision.usedFallbackOccupation(), and OccupationWage.isAggregate().<evidence>Grep: 1 hit each (declarations only); JobApplicationController.java:366 re-implements AGGREGATE_SOC_CODE.equals(...) inline.</evidence></component>
  </components>
  <constraints>
    <constraint basis="observed" area="technical">Java 21 toolchain, Gradle 9.7.1 wrapper, and Spring Boot 3.5.16 pinned by Spring Statemachine 4.0.2 (Boot 3.5 OSS support ended 2026-06-30).<evidence kind="code" ref="build.gradle:1-29"/><evidence kind="code" ref="gradle/wrapper/gradle-wrapper.properties:4"/></constraint>
    <constraint basis="observed" area="technical">PostgreSQL is strictly required (no embedded DB fallback) due to native to_tsvector, plainto_tsquery, ts_rank, GIN indexes, and ON CONFLICT DO NOTHING SQL.<evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/CandidateMatchRepository.java:64-83"/><evidence kind="code" ref="src/main/resources/data.sql:10-19"/><evidence kind="code" ref="src/main/resources/db/occupation_wage_seed.sql:851"/></constraint>
    <constraint basis="observed" area="technical">JPA uses ddl-auto update, open-in-view false, defer-datasource-initialization true, and spring.sql.init.mode always, with no Flyway/Liquibase migrations.<evidence kind="code" ref="src/main/resources/application.yml:19-37"/></constraint>
    <constraint basis="observed" area="environment">Frontend requires Node ^20.19.0 or &gt;=22.12.0 (React 19.3, Vite 8.3, Playwright 1.63) and relies on Vite dev server on port 5173 proxying /api to hardcoded http://localhost:8080; backend has no CORS configuration.<evidence kind="code" ref="frontend/package.json:6-26"/><evidence kind="code" ref="frontend/vite.config.js:15-26"/></constraint>
    <constraint basis="observed" area="technical">Upstream HTTP budgets: Simpsons API 10s connect / 30s read / 200ms inter-page pause; Gemini API 10s connect / 120s read / 3000 max completion tokens / reasoning_effort low / 4 attempts on HTTP 429.<evidence kind="code" ref="src/main/resources/application.yml:57-80"/><evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/GeminiClient.java:29"/></constraint>
    <constraint basis="observed" area="environment">Observed dataset volumes: 1,182 Simpsons characters across 60 fixed 20-item pages (age null for 94%, phrases empty for 77%); 831 BLS OEWS May 2025 wage rows (6 with NULL percentiles).<evidence kind="code" ref="src/main/resources/db/occupation_wage_seed.sql:19-851"/><evidence kind="doc" ref="docs/SIMPSONS_API.md:19-52"/></constraint>
    <constraint basis="observed" area="working">Non-commercial portfolio demo under MIT license requiring CC BY-SA attribution to The Simpsons Wiki / The Simpsons API; monorepo GitHub Actions only mirrors subtrees and runs no CI build or test jobs.<evidence kind="doc" ref="license:1-21"/><evidence kind="doc" ref="README.md:455-459"/><evidence kind="code" ref="../.github/workflows/mirror.yml:5-140"/></constraint>
  </constraints>
  <assumptions_and_debt>
    <debt severity="high" area="auth">No authentication, authorization, or API rate limiting on any endpoint, including POST /api/candidates/sync, Gemini-calling AI endpoints, and /actuator/health with show-details always.<evidence kind="code" ref="src/main/resources/application.yml:39-48"/><evidence kind="code" ref="build.gradle:37-51"/></debt>
    <debt severity="high" area="auth">Default database credentials (username postgres, password postgres) are hardcoded as fallbacks in application.yml when DB_PASSWORD and config/local.yml are absent.<evidence kind="code" ref="src/main/resources/application.yml:15-16"/></debt>
    <debt severity="high" area="concurrency">OfferService shares a single static final NumberFormat (MONEY) across concurrent web request threads; java.text.NumberFormat is not thread-safe.<evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferService.java:43"/><evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferService.java:118-128"/></debt>
    <debt severity="high" area="concurrency">No optimistic/pessimistic locking on JobApplication and no unique constraint on offer_decision.application_id: concurrent requests can race to create duplicate active applications, perform conflicting stage transitions, or insert multiple OfferDecision rows breaking Optional findByApplicationId.<evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineService.java:48-125"/><evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferService.java:70-132"/><evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferDecision.java:26-37"/></debt>
    <debt severity="medium" area="schema">Six entities (JobApplication, StageTransition, AiCandidateProfile, MockInterviewSession, RecruiterFeedback, OfferDecision) store bare UUID columns without database foreign-key constraints, permitting orphaned rows.<evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/JobApplication.java:38-42"/><evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/RecruiterFeedback.java:36-41"/><evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferDecision.java:36-37"/></debt>
    <debt severity="medium" area="schema">Database schema relies exclusively on Hibernate ddl-auto update with no versioned migration tool (Flyway/Liquibase).<evidence kind="code" ref="src/main/resources/application.yml:24"/></debt>
    <debt severity="medium" area="io">GeminiClient honors Retry-After without an upper-bound sleep cap (blocking the request thread indefinitely on large upstream values), and frontend/src/lib/api.js fetch calls have no client-side timeout.<evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/GeminiClient.java:154-161"/><evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/GeminiClient.java:188"/><evidence kind="code" ref="frontend/src/lib/api.js:29-32"/></debt>
    <debt severity="medium" area="state">Missing input/existence validations: RecruiterFeedbackService does not validate sessionId exists or belongs to applicationId; PipelineService.createApplication accepts FILLED/CANCELLED requisitions; RequisitionMatchingService.findMatches has no upper cap on limit; history, mock-interviews, and feedback list endpoints return 200 [] for unknown application IDs.<evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/RecruiterFeedbackService.java:26-42"/><evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineService.java:48-54"/><evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/RequisitionMatchingService.java:32"/></debt>
    <debt severity="medium" area="state">AiCandidateProfileService.generateOrGet does not null-check generated.bio() or generated.fitRationale() before non-null DB persistence and catches DataIntegrityViolationException broadly; find() wraps a REQUIRES_NEW call inside an outer @Transactional.<evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfileService.java:124-157"/></debt>
    <debt severity="medium" area="state">OfferService.extendOffer throws InvalidTransitionException(currentStage, OFFER, allowedNextStages) when not at OFFER; from INTERVIEWING, allowedNextStages includes OFFER while the error says moving to OFFER is forbidden.<evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferService.java:82-87"/></debt>
    <debt severity="medium" area="state">Zero JUnit tests cover offer/*, PipelineService, GeminiClient, CandidateProfileGenerator, MockInterviewGenerator, CandidateUpserter, RequisitionMatchingService, or any web controller; Playwright E2E scripts have not been run since migrating from Groq to Gemini.<evidence kind="code" ref="src/test/java/com/jivejong/springfieldtalentpipeline/SpringfieldTalentPipelineApplicationTests.java:12"/><evidence kind="doc" ref="docs/EngineeringLog.md:263"/></debt>
    <debt severity="low" area="io">PipelineService.machineAt starts a per-request StateMachine without calling stopReactively() after use; PipelineActions.jsx:130 swallows Reject promise rejection with .catch(() =&gt; {}); verify-error.mjs logs failure without exiting non-zero.<evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineService.java:152-167"/><evidence kind="code" ref="frontend/src/components/PipelineActions.jsx:130"/><evidence kind="code" ref="frontend/scripts/verify-error.mjs:32"/></debt>
    <debt severity="low" area="state">PipelineActions.jsx defines terminal as HIRED or REJECTED, omitting WITHDRAWN (currently masked by checking !offer).<evidence kind="code" ref="frontend/src/components/PipelineActions.jsx:24"/></debt>
  </assumptions_and_debt>
  <discrepancies>
    <discrepancy id="X-01">
      <doc ref="docs/DATA_MODEL.md:103">Enforce one active (non-Rejected/non-Withdrawn) application per candidate-requisition pair, implying HIRED blocks re-application.</doc>
      <code ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineStage.java:22-24">PipelineStage.isActive() excludes HIRED as well as REJECTED and WITHDRAWN, allowing a HIRED candidate to apply again to the same requisition.</code>
    </discrepancy>
    <discrepancy id="X-02">
      <doc ref="docs/AI_FEATURES.md:3-75">docs/README.md, docs/AI_FEATURES.md, docs/DATA_MODEL.md, and docs/IMPLEMENTATION_PLAN.md specify Groq API with openai/gpt-oss-20b (profile), openai/gpt-oss-120b (interview), GROQ_API_KEY, and reasoning_format hidden.</doc>
      <code ref="src/main/resources/application.yml:63-72">Code uses Google Gemini's OpenAI-compatible endpoint with gemini-3.1-flash-lite for both features, GEMINI_API_KEY, and no reasoning_format (while javadocs in GeminiProperties.java:10-11, CandidateProfileGenerator.java:15-16, MockInterviewGenerator.java:20-21, and Interview.jsx:5 still mention smaller/larger or 120b models).</code>
    </discrepancy>
    <discrepancy id="X-03">
      <doc ref="docs/PIPELINE_STATE_MACHINE.md:53">POST /api/applications/{id}/transition takes a target stage (or event name).</doc>
      <code ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java:59">TransitionRequest accepts only PipelineStage toStage (upper-case stage enum); event names (ADVANCE/REJECT/WITHDRAW) are not accepted.</code>
    </discrepancy>
    <discrepancy id="X-04">
      <doc ref="docs/SIMPSONS_API.md:20">Lists GET /characters/{id} under Endpoints used.</doc>
      <code ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/SimpsonsApiClient.java:10-59">SimpsonsApiClient only implements fetchPage(int) calling GET /characters?page={n}; GET /characters/{id} is not implemented.</code>
    </discrepancy>
    <discrepancy id="X-05">
      <doc ref="docs/DATA_MODEL.md:97-171">Documents UUID (FK) foreign keys on JobApplication, StageTransition, AiCandidateProfile, MockInterviewSession, and RecruiterFeedback.</doc>
      <code ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/JobApplication.java:38-42">Those entities declare bare UUID @Column fields without @ManyToOne or DB FK constraints (only MockInterviewTurn.session and Candidate.phrases create DB FKs).</code>
    </discrepancy>
    <discrepancy id="X-06">
      <doc ref="docs/DATA_MODEL.md:61-62">States the AI profile path runs inside a transaction and does not use CandidateRepository.findWithPhrasesById.</doc>
      <code ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfileService.java:79-113">AiCandidateProfileService.generateOrGet is deliberately non-transactional and calls candidates.findWithPhrasesById.</code>
    </discrepancy>
    <discrepancy id="X-07">
      <doc ref="docs/README.md:78-123">docs/README.md and docs/DATA_MODEL.md omit the Offer stage (/api/applications/{id}/offer, OccupationWage, OfferDecision) and React frontend.</doc>
      <code ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java:347-369">Offer endpoints, offer/* package, wage seed SQL, and frontend/ React application are implemented.</code>
    </discrepancy>
    <discrepancy id="X-08">
      <doc ref="README.md:445">Claims 74 tests across 10 classes.</doc>
      <code ref="src/test/java/com/jivejong/springfieldtalentpipeline/SpringfieldTalentPipelineApplicationTests.java:12">src/test/java contains 76 JUnit test cases across 11 test classes.</code>
    </discrepancy>
    <discrepancy id="X-09">
      <doc ref="docs/EngineeringLog.md:60">Claims ${DB_PASSWORD} has no fallback so a missing value fails loudly at startup.</doc>
      <code ref="src/main/resources/application.yml:16">application.yml sets password: ${DB_PASSWORD:postgres} (matching README.md:70).</code>
    </discrepancy>
    <discrepancy id="X-10">
      <doc ref="README.md:161">States HTTP 404 is returned for Unknown id.</doc>
      <code ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineService.java:147-149">GET /api/applications/{id}/history, GET /api/applications/{id}/mock-interviews, and GET /api/applications/{id}/feedback return 200 [] without checking whether the application exists.</code>
    </discrepancy>
    <discrepancy id="X-11">
      <doc ref="docs/PIPELINE_STATE_MACHINE.md:49">Claims StageTransition rows are written from a state machine listener (also README.md:175,321).</doc>
      <code ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineService.java:117-121">StageTransitionRecorder only records (from, to) in memory; PipelineService writes the StageTransition row itself with an orElseGet fallback.</code>
    </discrepancy>
    <discrepancy id="X-12">
      <doc ref="README.md:107">States full candidate sync takes ~20s (and CandidateController.java:79 javadoc says roughly a minute).</doc>
      <code ref="docs/EngineeringLog.md:251">Most recent measured full sync against live API took 30.7s.</code>
    </discrepancy>
    <discrepancy id="X-13">
      <doc ref="docs/EngineeringLog.md:155">States docs/ is gitignored repo-wide (also EngineeringLog.md:244).</doc>
      <code ref=".gitignore:38">.gitignore ignores only docs/EngineeringLog.md; all other docs/*.md files are tracked in git (commit 6603ca4).</code>
    </discrepancy>
  </discrepancies>
  <open_questions>
    <question blocks="FR-010">Should an existing HIRED application block creating another application for the same candidate and requisition (409), or should HIRED allow re-application as PipelineStage.isActive() currently permits?<option>Block re-application when an existing application is HIRED (align code with docs/DATA_MODEL.md:103)</option><option>Allow re-application after any terminal stage including HIRED (keep code and update docs/DATA_MODEL.md)</option></question>
    <question blocks="FR-001">Can the live PostgreSQL context load (SpringfieldTalentPipelineApplicationTests), FTS queries, Gemini 429 retry behavior, and Playwright E2E flows (verify, verify:flow, verify:offer — never executed against Gemini per docs/EngineeringLog.md:263) be verified without mutating the developer's persistent database?<option>Run full backend and Playwright suites against a disposable/isolated PostgreSQL container and Gemini key</option><option>Add unit and sliced integration tests for offer/, PipelineService, GeminiClient, and controllers to verify behavior without live external systems</option></question>
    <question blocks="FR-027">How should the outdated docs/ planning files (Groq references, missing Offer stage/frontend, GET /characters/{id}, event-name transitions, stale AI profile transaction note) be reconciled with the current codebase?<option>Update docs/*.md to match current Gemini, Offer, and frontend behavior</option><option>Freeze docs/*.md as historical planning artifacts and treat README.md plus reconciled SPEC as authoritative</option><option>Implement the unbuilt doc claims (GET /characters/{id}, event-name transition input, Swagger UI)</option></question>
    <question blocks="FR-022">Should production-hardening debt (thread-unsafe static NumberFormat in OfferService, missing JobApplication locking and offer_decision uniqueness, missing DB foreign keys, Hibernate ddl-auto update, missing auth/rate limits) be addressed or kept out of scope for a local portfolio demo?<option>Fix concurrency and integrity bugs (thread-safe formatting, locking/unique constraints, FK/Flyway migrations, auth)</option><option>Fix only correctness/concurrency bugs (NumberFormat, offer/application race) and keep local-demo simplicity for auth and migrations</option><option>Leave unchanged as local portfolio demo</option></question>
    <question blocks="FR-020">Should missing API validations and UI gaps (validating RecruiterFeedback.sessionId, blocking applications to FILLED/CANCELLED requisitions, returning 404 on unknown application IDs for history/interviews/feedback, capping matches limit, restoring or removing commented-out 409 probe UI and dead endpoints.txt) be resolved?<option>Add missing validations, consistent 404s, and remove dead code/artifacts</option><option>Expose frontend UI for recruiter feedback, requisition PATCH, and/or restore the 409 probe</option><option>Keep current behavior as-is</option></question>
    <question blocks="nothing">What explicit success criteria define completion or acceptance for SpringfieldTalentPipeline (none are stated in current docs beyond historical phase checkpoints)?<option>Define explicit verification and quality targets in the reconciled spec</option><option>Leave success criteria as end-to-end demo walkthrough completeness</option></question>
    <question blocks="nothing">Has the unused groq: block with the old key noted in docs/EngineeringLog.md:261 been removed from gitignored config/local.yml (not inspected per X8)?<option>Operator inspects and removes stale groq: entries from config/local.yml</option><option>Leave as local operator cleanup outside repo scope</option></question>
  </open_questions>
  <decisions date="2026-12-13">
    <decision question="FR-010" implemented_in="plan step 1">Block re-application when an existing application for the same candidate and requisition is HIRED (409), while keeping re-application allowed after REJECTED or WITHDRAWN.</decision>
    <decision question="FR-001" implemented_in="plan step 6">Add offline JUnit and @WebMvcTest coverage for offer/, PipelineService, GeminiClient, and controllers, and run contextLoads plus Playwright suites against a disposable PostgreSQL container and live Gemini.</decision>
    <decision question="FR-027" implemented_in="plan step 5">Mark docs/{README,AI_FEATURES,DATA_MODEL,IMPLEMENTATION_PLAN,PIPELINE_STATE_MACHINE,SIMPSONS_API}.md as historical Phase 0-4 handoff records, keep root README.md and reconciled SPEC.md canonical, fix stale Groq/120B code comments, and do not implement GET /characters/{id} or event-name transitions.</decision>
    <decision question="FR-022" implemented_in="plan step 2">Fix correctness and concurrency bugs (remove shared static NumberFormat in OfferService, add @Version optimistic locking on JobApplication, add unique constraint on offer_decision.application_id, cap GeminiClient Retry-After wait, add frontend fetch timeouts, remove hardcoded postgres password fallback); keep auth and Flyway out of scope for local portfolio demo.</decision>
    <decision question="FR-020" implemented_in="plan step 3, plan step 4">Tighten backend validation (validate RecruiterFeedback.sessionId belongs to applicationId, reject applications to FILLED/CANCELLED requisitions, return 404 for unknown applicationId on /history, /mock-interviews, and /feedback, cap matches limit at 100) and remove dead artifacts (endpoints.txt, commented-out 409 probe UI, unused helpers); do not add new UI screens for feedback or requisition PATCH.</decision>
    <decision question="nothing" about="success criteria" implemented_in="plan step 5">Define concrete acceptance criteria for the reconciled SPEC.md: all backend unit and controller tests green offline, full Playwright suite green on a clean DB against Gemini, and zero high-severity concurrency or validation debt.</decision>
    <decision question="nothing" about="config/local.yml groq block" implemented_in="operator action">User removes the unused groq: block from local gitignored config/local.yml and revokes the old Groq API key if still active.</decision>
  </decisions>
  <gate_report stage="requirements_code" date="2026-12-12">
    <check n="1" result="pass">All 29 requirements have file:symbol/line evidence matching confidence tags (14 confirmed, 2 tested, 9 code_only, 1 doc_only, 3 conflict).</check>
    <check n="2" result="pass">All 38 components have an explicit class (21 required, 5 incidental, 6 speculative, 6 dead) and grep/call-graph/code evidence.</check>
    <check n="3" result="pass">Every doc_only (FR-006) and conflict (FR-010, FR-012, FR-027) requirement appears in both discrepancies and open_questions.</check>
    <check n="4" result="pass">config/local.yml was never read and zero secret values appear in the output; only file/line references are cited.</check>
    <check n="5" result="pass">git status confirms only SpringfieldTalentPipeline/docs/KICKOFF/SPEC.audit.md is added/changed.</check>
    <summary>Audited SpringfieldTalentPipeline (Spring Boot 3.5.16 / Java 21 REST API + React 19 / Vite 8 frontend, PostgreSQL FTS, Spring Statemachine 4.0.2, Google Gemini, BLS May 2025 wage seed). Extracted 29 requirements, 13 data contracts, 38 classified components, 7 constraints, 13 debt items, 13 doc-vs-code discrepancies, and 7 open questions. Key findings: docs/ still describe the pre-migration Groq setup and omit Offer/frontend; HIRED re-application behavior conflicts with docs/DATA_MODEL.md; offer/, PipelineService, GeminiClient, and controllers lack JUnit tests; OfferService has a thread-unsafe static NumberFormat and lacks concurrency protection; live Postgres/Gemini/Playwright runtime execution was skipped to avoid mutating persistent state.</summary>
  </gate_report>
</requirements_spec>
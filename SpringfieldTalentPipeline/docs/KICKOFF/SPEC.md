<requirements_spec source="reconciled_truth" version="1.6" project="SpringfieldTalentPipeline">
  <goal>
    <idea>A Spring Boot REST API and React demo frontend modeling a recruiting pipeline (ATS) backed by Simpsons character data, Gemini AI generation, and deterministic BLS wage-based offer evaluation.</idea>
    <problem>A Talent Pipeline for the residents of Springfield doesn't exist.</problem>
    <success>The application running e2e.</success>
    <visibility>public</visibility>
    <actors>
      <actor>Recruiter / Demo User (via React web UI or REST API)</actor>
      <actor>Operator / Health Monitor (runs sync, inspects /actuator/health, manages config)</actor>
      <actor>The Simpsons API and CDN (upstream candidate and portrait source)</actor>
      <actor>Google Gemini API (upstream OpenAI-compatible LLM provider)</actor>
      <actor>PostgreSQL Database (persistence and full-text search engine)</actor>
    </actors>
  </goal>
  <tier>T1</tier>
  <requirements>
    <requirement id="R-001" priority="SHOULD" source="FR-001" origin="code">
      <title>Health endpoint with database details</title>
      <statement>The system SHOULD expose only the Spring Boot Actuator health endpoint at GET /actuator/health with show-details always, reporting overall status and PostgreSQL database connectivity.</statement>
      <verification>Given a GET /actuator/health request, the system returns overall health status and PostgreSQL db connectivity details while exposing no other actuator endpoints.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="code" ref="src/main/resources/application.yml"/>
      <evidence kind="code" ref="build.gradle"/>
    </requirement>
    <requirement id="R-002" priority="MUST" source="FR-002" origin="code">
      <title>Candidate pool sync with pagination and failure isolation</title>
      <statement>The system MUST support POST /api/candidates/sync to fetch page 1 from The Simpsons API to obtain total pages, walk remaining pages serially with a configurable pause (default 200ms), upsert each character by externalId in its own REQUIRES_NEW transaction (preserving importedAt on updates), isolate per-record and post-page-1 page failures into a SyncSummary (capping failure details at 50 while reporting exact counts), and abort with HTTP 502 if page 1 fails.</statement>
      <verification>Given POST /api/candidates/sync, page 1 failure returns HTTP 502; otherwise remaining pages walk serially, each character upserts in an isolated REQUIRES_NEW transaction preserving importedAt, and SyncSummary reports exact counts with at most 50 failure detail entries.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="doc" ref="docs/SIMPSONS_API.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSyncService.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateUpserter.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/CandidateController.java"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSyncServiceTest.java"/>
    </requirement>
    <requirement id="R-003" priority="MUST" source="FR-003" origin="code">
      <title>Character status normalization with fallback</title>
      <statement>The system MUST map the seven known Simpsons API status values (Alive, Deceased, Unknown, Fictional, Noncanon, Noncanon Deceased, Destroyed Icon) case- and whitespace-insensitively to CharacterStatus, and map null, blank, or unrecognized values to UNKNOWN with a logged warning.</statement>
      <verification>Given any raw status string from The Simpsons API, known values resolve case- and whitespace-insensitively to their CharacterStatus enum and null, blank, or unrecognized strings resolve to UNKNOWN with a warning log.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="doc" ref="docs/DATA_MODEL.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CharacterStatus.java"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/candidate/CharacterStatusTest.java"/>
    </requirement>
    <requirement id="R-004" priority="SHOULD" source="FR-004" origin="code">
      <title>Candidate portrait URL resolution</title>
      <statement>The system SHOULD resolve portraitUrl at read time from a candidate's stored portraitPath against simpsons.cdn-base-url (default https://cdn.thesimpsonsapi.com/500) without duplicating slashes, returning null when portraitPath is null or blank.</statement>
      <verification>Given a candidate with portraitPath, portraitUrl combines simpsons.cdn-base-url and portraitPath with a single slash separator; given null or blank portraitPath, portraitUrl is null.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="doc" ref="docs/SIMPSONS_API.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/SimpsonsApiClient.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/CandidateController.java"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/candidate/SimpsonsApiClientPortraitTest.java"/>
    </requirement>
    <requirement id="R-005" priority="MUST" source="FR-005" origin="code">
      <title>Candidate listing and substring search</title>
      <statement>The system MUST expose GET /api/candidates with an optional q parameter, returning all candidates ordered alphabetically by name when q is absent or blank, or candidates whose name or occupation contains the trimmed q as a case-insensitive literal substring ordered by name, returning 200 with an empty array when nothing matches and omitting phrases.</statement>
      <verification>Given GET /api/candidates with blank or absent q, all candidates return sorted by name without phrases; given non-blank q, matching name/occupation literal substrings return sorted by name or 200 [] when unmatched.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSearchService.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateRepository.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/CandidateController.java"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSearchServiceTest.java"/>
    </requirement>
    <requirement id="R-006" priority="MUST" source="FR-007" origin="code">
      <title>Requisition creation and retrieval</title>
      <statement>The system MUST support POST /api/requisitions with non-blank title and targetKeywords to create an OPEN requisition (trimming title and targetKeywords, defaulting openedDate to today, setting keywordsUpdatedAt) returning 201 (or 400 when title or targetKeywords is missing or blank), and GET /api/requisitions/{id} returning the requisition or 404 if unknown.</statement>
      <verification>Given POST /api/requisitions with valid title and targetKeywords, an OPEN requisition is created and returned with 201 (400 if either is blank/missing); given GET /api/requisitions/{id}, the requisition returns 200 or 404 if unknown.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/RequisitionService.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/RequisitionController.java"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/requisition/RequisitionServiceTest.java"/>
    </requirement>
    <requirement id="R-007" priority="SHOULD" source="FR-008" origin="code">
      <title>Partial requisition update and keyword staleness clock</title>
      <statement>The system SHOULD support PATCH /api/requisitions/{id} to update only non-null fields (title, department, targetKeywords, hiringManager, status), reject blank title or targetKeywords with 400, and advance keywordsUpdatedAt only when the trimmed targetKeywords text genuinely differs from the stored value.</statement>
      <verification>Given PATCH /api/requisitions/{id}, non-null fields update, blank title or targetKeywords returns 400, and keywordsUpdatedAt advances if and only if trimmed targetKeywords changes.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="doc" ref="docs/DATA_MODEL.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/RequisitionService.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/Requisition.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/RequisitionController.java"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/requisition/RequisitionServiceTest.java"/>
    </requirement>
    <requirement id="R-008" priority="MUST" source="FR-009" origin="code">
      <title>Full-text-search candidate matching for a requisition</title>
      <statement>The system MUST expose GET /api/requisitions/{id}/matches?limit= to query PostgreSQL full-text search over candidate.occupation using OR-rewritten plainto_tsquery('english', targetKeywords), ranked by ts_rank(..., 1) descending then name ascending, with limit (default 20) clamped to 1–100, returning 404 if the requisition does not exist.</statement>
      <verification>Given GET /api/requisitions/{id}/matches?limit=, ranked candidate matches up to limit clamped to 1–100 return ordered by ts_rank desc then name asc, or 404 if the requisition ID is unknown.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/CandidateMatchRepository.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/RequisitionMatchingService.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/RequisitionController.java"/>
      <evidence kind="code" ref="src/main/resources/data.sql"/>
    </requirement>
    <requirement id="R-009" priority="MUST" source="FR-010" origin="code">
      <title>Application creation and duplicate enforcement</title>
      <statement>The system MUST support POST /api/applications with candidateId and requisitionId, returning 400 if either ID is null, 404 if the candidate or requisition does not exist, 400 if the requisition is not OPEN, 409 if an existing application for the pair is in SOURCED, SCREENING, INTERVIEWING, OFFER or HIRED, or creating a SOURCED application (201) with an initial stage_transition row (fromStage null); only REJECTED and WITHDRAWN allow re-application.</statement>
      <verification>Given POST /api/applications, null IDs return 400, unknown candidate or requisition returns 404, a non-OPEN requisition returns 400, an existing application for the pair in an active stage or HIRED returns 409, and otherwise a SOURCED application with an initial null-fromStage transition row is created with 201 (including after REJECTED or WITHDRAWN).</verification>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineService.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineStage.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java"/>
    </requirement>
    <requirement id="R-010" priority="MUST" source="FR-011" origin="code">
      <title>Pipeline state-machine transition table</title>
      <statement>The system MUST enforce a pipeline state machine that allows only single-step forward transitions (SOURCED to SCREENING to INTERVIEWING to OFFER to HIRED) plus REJECTED and WITHDRAWN from any active stage, forbids backward or skipped moves, and treats HIRED, REJECTED, and WITHDRAWN as terminal stages with no outgoing transitions.</statement>
      <verification>Given any application stage and requested target stage, the state machine permits only the single forward step or REJECTED/WITHDRAWN from active stages, rejects backward/skipped moves, and allows no outgoing transitions from HIRED, REJECTED, or WITHDRAWN.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="doc" ref="docs/PIPELINE_STATE_MACHINE.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineStateMachineConfig.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineTransitionRules.java"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineStateMachineConfigTest.java"/>
    </requirement>
    <requirement id="R-011" priority="MUST" source="FR-012" origin="code">
      <title>Stage transition endpoint and audit recording</title>
      <statement>The system MUST expose POST /api/applications/{id}/transition accepting only upper-case PipelineStage toStage and optional note, validating the move against the state machine, updating currentStage and persisting a stage_transition row in PipelineService on success (200), or returning 409 with currentStage, requestedStage, and allowedNextStages without writing an audit row (400 if toStage is null, 404 if application unknown).</statement>
      <verification>Given POST /api/applications/{id}/transition, valid toStage transitions update currentStage and append a stage_transition row (200); invalid transitions return 409 with currentStage, requestedStage, and allowedNextStages and write no audit row; null toStage returns 400; unknown id returns 404.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineService.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/ApiExceptionHandler.java"/>
    </requirement>
    <requirement id="R-012" priority="MUST" source="FR-013" origin="code">
      <title>Application detail and transition history retrieval</title>
      <statement>The system MUST expose GET /api/applications/{id} returning the application with its machine-derived allowedNextStages (404 if unknown), and GET /api/applications/{id}/history returning stage_transition rows ordered oldest first (404 if unknown).</statement>
      <verification>Given GET /api/applications/{id}, known IDs return application detail with allowedNextStages and unknown IDs return 404; given GET /api/applications/{id}/history, rows return oldest first and unknown IDs return 404.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineService.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java"/>
    </requirement>
    <requirement id="R-013" priority="MUST" source="FR-014" origin="code">
      <title>Optional Gemini API configuration</title>
      <statement>The system MUST bind GeminiProperties from GEMINI_API_KEY or gemini.api-key in config/local.yml (default base URL https://generativelanguage.googleapis.com/v1beta/openai and model gemini-3.1-flash-lite for profile and interview), and start normally with isConfigured() false so non-AI endpoints remain usable when the key is absent.</statement>
      <verification>Given GEMINI_API_KEY or config/local.yml gemini.api-key, GeminiProperties binds with isConfigured() true; when absent, the application boots cleanly with isConfigured() false and non-AI endpoints respond normally.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/config/GeminiProperties.java"/>
      <evidence kind="code" ref="src/main/resources/application.yml"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/config/GeminiPropertiesTest.java"/>
    </requirement>
    <requirement id="R-014" priority="MUST" source="FR-015" origin="code">
      <title>Cache-aside AI candidate profile and fit score generation</title>
      <statement>The system MUST support POST /api/applications/{id}/ai-profile?refresh= to return the cached AiCandidateProfile (origin CACHED, tokens null) when present, refresh is false, and keywordsUpdatedAt is not after generatedAt; otherwise it MUST run generateOrGet non-transactionally, load candidate phrases via findWithPhrasesById, call Gemini outside any DB transaction for structured {bio, fitScore, fitRationale}, fail with GeminiException (502) without persisting when fitScore is missing or bio or fitRationale is blank, persist in a REQUIRES_NEW transaction (overwriting in place per application), recover from concurrent-insert DataIntegrityViolationException by returning the winning row as CACHED, and report origin (GENERATED_FIRST_TIME, REGENERATED_KEYWORDS_CHANGED, REGENERATED_ON_REQUEST, or CACHED).</statement>
      <verification>Given POST /api/applications/{id}/ai-profile?refresh=, fresh cached profiles return CACHED with tokens null; missing, stale, or refresh=true requests call Gemini outside DB transactions, reject a blank bio or fitRationale with 502, save via REQUIRES_NEW, handle concurrent insert conflicts as CACHED, and report the exact origin.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfileService.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfileStore.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/CandidateProfileGenerator.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfileServiceTest.java"/>
    </requirement>
    <requirement id="R-015" priority="SHOULD" source="FR-016" origin="code">
      <title>Cached-only AI profile read</title>
      <statement>The system SHOULD expose GET /api/applications/{id}/ai-profile to return the stored AiCandidateProfile with origin CACHED and tokens null without calling Gemini, or 404 if no profile exists for that application.</statement>
      <verification>Given GET /api/applications/{id}/ai-profile, an existing profile returns 200 with origin CACHED and tokens null without invoking Gemini, and a missing profile returns 404.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfileService.java"/>
    </requirement>
    <requirement id="R-016" priority="MUST" source="FR-017" origin="code">
      <title>Single-shot AI mock interview generation and failure recording</title>
      <statement>The system MUST support POST /api/applications/{id}/mock-interview to call Gemini outside any DB transaction for structured turns, overallAssessment, and overallRating, drop turns with blank/null question or answer, sort and renumber remaining turns sequentially from 1, append a new GENERATED session (201) rather than overwriting prior sessions, and persist a FAILED session in a REQUIRES_NEW transaction before throwing GeminiException (502) when Gemini fails or yields zero usable turns.</statement>
      <verification>Given POST /api/applications/{id}/mock-interview, usable Gemini turns are filtered, renumbered from 1, and appended as a 201 GENERATED session; Gemini failure or zero usable turns records a FAILED session via REQUIRES_NEW and returns 502.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewService.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewStore.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewGenerator.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewServiceTest.java"/>
    </requirement>
    <requirement id="R-017" priority="SHOULD" source="FR-018" origin="code">
      <title>Mock interview listing and transcript retrieval</title>
      <statement>The system SHOULD expose GET /api/applications/{id}/mock-interviews returning summaries (with eagerly loaded turnCount) of all sessions for that application ordered newest first (404 if id is unknown), and GET /api/mock-interviews/{sessionId} returning the full transcript with tokens null or 404 if unknown.</statement>
      <verification>Given GET /api/applications/{id}/mock-interviews, session summaries with turnCount return newest first (or 404 for unknown id); given GET /api/mock-interviews/{sessionId}, the full transcript with tokens null returns 200 or 404 if unknown.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/MockInterviewController.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewSessionRepository.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewStore.java"/>
    </requirement>
    <requirement id="R-018" priority="MUST" source="FR-019" origin="code">
      <title>Gemini structured JSON client with rate-limit retry</title>
      <statement>The system MUST throw GeminiException (HTTP 502) when an AI generation call runs without a configured API key, send a strict json_schema chat-completions POST with Bearer auth, retry HTTP 429 up to 4 attempts honoring fractional-second Retry-After (capped at 30s) or 2s/4s/8s backoff, fail fast on non-429 HTTP errors or unparseable JSON replies, and log token usage.</statement>
      <verification>Given an AI generation call, missing API key returns 502, valid calls send strict json_schema Bearer requests and log token usage, HTTP 429 retries up to 4 attempts with Retry-After (capped at 30s) or 2s/4s/8s backoff, and non-429 errors or invalid JSON fail fast with 502.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="doc" ref="docs/AI_FEATURES.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/GeminiClient.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/ApiExceptionHandler.java"/>
    </requirement>
    <requirement id="R-019" priority="SHOULD" source="FR-020" origin="code">
      <title>Recruiter feedback recording and retrieval</title>
      <statement>The system SHOULD expose POST /api/applications/{id}/feedback with required integer rating in 1-5 and optional sessionId and comments, verifying the application exists (404 if unknown), rejecting missing or out-of-range ratings with 400, requiring any sessionId to name an existing mock interview (404) belonging to that application (400), and storing RecruiterFeedback separately from AI interview assessments (201), and GET /api/applications/{id}/feedback returning feedback ordered newest first (404 if id is unknown).</statement>
      <verification>Given POST /api/applications/{id}/feedback, unknown application returns 404, missing or out-of-range rating returns 400, an unknown sessionId returns 404, another application's sessionId returns 400, and valid feedback saves with 201; given GET /api/applications/{id}/feedback, entries return newest first (or 404 if unknown).</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="doc" ref="docs/DATA_MODEL.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/RecruiterFeedbackService.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/pipeline/RecruiterFeedbackServiceTest.java"/>
    </requirement>
    <requirement id="R-020" priority="MUST" source="FR-021" origin="code">
      <title>Startup FTS index creation and idempotent BLS wage seeding</title>
      <statement>The system MUST update Hibernate tables on PostgreSQL startup and execute Spring SQL initialization scripts data.sql (creating GIN full-text indexes on candidate.occupation and occupation_wage.occ_title, and closing hired requisitions per R-032) and db/occupation_wage_seed.sql (idempotently inserting 831 May 2025 BLS total and detailed SOC wage rows with ON CONFLICT (soc_code) DO NOTHING).</statement>
      <verification>Given application startup against PostgreSQL, both GIN FTS indexes exist and occupation_wage contains the 831 seeded BLS rows idempotently across repeated boots.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="code" ref="src/main/resources/application.yml"/>
      <evidence kind="code" ref="src/main/resources/data.sql"/>
      <evidence kind="code" ref="src/main/resources/db/occupation_wage_seed.sql"/>
    </requirement>
    <requirement id="R-021" priority="MUST" source="FR-022" origin="code">
      <title>Deterministic BLS wage-backed salary offer evaluation</title>
      <statement>The system MUST expose POST /api/applications/{id}/offer with positive integer offerAmount (400 if null or non-positive), verify the application exists (404) and is at OFFER (409 otherwise, with a message stating the application must be at OFFER), match candidate.occupation against non-aggregate occupation_wage.occ_title via PostgreSQL FTS requiring ts_rank at least 0.0070 and non-null pct10/pct90 (falling back to 00-0000 All Occupations), accept iff offerAmount is within [pct10, pct90], persist an OfferDecision with templated rationale, transition the application via PipelineService to HIRED (ACCEPTED) or WITHDRAWN (DECLINED), and return 201.</statement>
      <verification>Given POST /api/applications/{id}/offer, invalid offerAmount returns 400, unknown id returns 404, non-OFFER stage returns 409, and valid requests evaluate deterministically against matched BLS [pct10, pct90] (or 00-0000 fallback), persist OfferDecision, transition to HIRED or WITHDRAWN, and return 201.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferService.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OccupationMatcher.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OccupationWageRepository.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java"/>
    </requirement>
    <requirement id="R-022" priority="SHOULD" source="FR-023" origin="code">
      <title>Stored offer decision retrieval</title>
      <statement>The system SHOULD expose GET /api/applications/{id}/offer returning the stored OfferDecision together with currentStage, allowedNextStages, and fellBackToAggregate, or 404 if no offer exists for that application.</statement>
      <verification>Given GET /api/applications/{id}/offer, an existing offer returns 200 with OfferDecision, currentStage, allowedNextStages, and fellBackToAggregate, and missing offers return 404.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferService.java"/>
    </requirement>
    <requirement id="R-023" priority="MUST" source="FR-024" origin="code">
      <title>Four-page React demo flow with state preservation and API proxy</title>
      <statement>The system MUST provide a React frontend served via Vite on port 5173, reachable as both 127.0.0.1 and localhost (proxying /api to http://localhost:8081 by default) stepping through four state-managed pages (Requisition and Ranked Matches, Fit Score, Mock Interview, Decision) where inactive pages remain mounted/hidden so Back/Forward preserves results without repeating Gemini calls, FitScore guards against React StrictMode duplicate POSTs with a ref, and New requisition returns to the opening page, resetting state and discarding stale in-flight interview responses.</statement>
      <verification>Given the Vite-served React app, users complete all four pages end-to-end, Back/Forward preserves AI results without duplicate Gemini POSTs, StrictMode does not double-POST FitScore, and New requisition resets state cleanly while ignoring stale in-flight interview responses.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="doc" ref="frontend/README.md"/>
      <evidence kind="code" ref="frontend/vite.config.js"/>
      <evidence kind="code" ref="frontend/src/App.jsx"/>
      <evidence kind="code" ref="frontend/src/components/FitScore.jsx"/>
      <evidence kind="code" ref="frontend/src/components/RequisitionForm.jsx"/>
      <evidence kind="code" ref="frontend/src/components/MatchList.jsx"/>
      <evidence kind="code" ref="frontend/src/components/Interview.jsx"/>
      <evidence kind="code" ref="frontend/src/components/PageNav.jsx"/>
      <evidence kind="test" ref="frontend/scripts/verify-stage-b.mjs"/>
    </requirement>
    <requirement id="R-024" priority="MUST" source="FR-025" origin="code">
      <title>Frontend one-step offer walk and reject controls</title>
      <statement>The system MUST provide Decision-page controls where submitting a positive integer salary in OfferForm sequentially transitions an active application to OFFER before posting POST /offer, renders the ACCEPTED (HIRED) or DECLINED (WITHDRAWN) outcome with matched SOC or fallback label, and hides the one-shot form, while clicking Reject moves directly to REJECTED.</statement>
      <verification>Given an active application on the Decision page, submitting a positive integer salary walks stages to OFFER, submits POST /offer, renders ACCEPTED/DECLINED with SOC or fallback label, and hides OfferForm; clicking Reject transitions directly to REJECTED.</verification>
      <evidence kind="doc" ref="frontend/README.md"/>
      <evidence kind="code" ref="frontend/src/components/PipelineActions.jsx"/>
      <evidence kind="code" ref="frontend/src/components/OfferForm.jsx"/>
      <evidence kind="test" ref="frontend/scripts/verify-offer.mjs"/>
      <evidence kind="test" ref="frontend/scripts/verify-stage-b.mjs"/>
    </requirement>
    <requirement id="R-025" priority="SHOULD" source="FR-026" origin="code">
      <title>Frontend candidate search panel with 50-row cap and four render states</title>
      <statement>The system SHOULD provide, on the opening page only, a collapsible Show candidate search panel (closed on initial load) that queries /api/candidates with abortable fetches, renders distinct loading, error, empty, and results states, caps DOM rows at 50 while reporting the true total count, and recovers on subsequent searches after empty or failed responses.</statement>
      <verification>Given the candidate search panel, it appears only on the opening page, starts closed, uses abortable fetches, displays loading/error/empty/results states, caps rendered DOM rows at 50 while showing total count, and recovers after empty or failed queries.</verification>
      <evidence kind="doc" ref="frontend/README.md"/>
      <evidence kind="code" ref="frontend/src/components/CandidateSearch.jsx"/>
      <evidence kind="code" ref="frontend/src/components/Status.jsx"/>
      <evidence kind="code" ref="frontend/src/components/OpeningPage.jsx"/>
      <evidence kind="test" ref="frontend/scripts/verify.mjs"/>
      <evidence kind="test" ref="frontend/scripts/verify-error.mjs"/>
    </requirement>
    <requirement id="R-026" priority="MUST" source="FR-027" origin="code">
      <title>LLM provider, model selection, and reasoning parameters</title>
      <statement>The system MUST execute AI generation requests against Google Gemini's OpenAI-compatible endpoint using GEMINI_API_KEY, gemini-3.1-flash-lite as the default model for both profile and interview, reasoning_effort low, and no reasoning_format parameter.</statement>
      <verification>Given an AI profile or mock interview request, the outbound request targets the configured Gemini OpenAI-compatible URL with default model gemini-3.1-flash-lite, reasoning_effort low, and omits reasoning_format.</verification>
      <evidence kind="doc" ref="README.md"/>
      <evidence kind="code" ref="src/main/resources/application.yml"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/GeminiChat.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/config/GeminiProperties.java"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/config/GeminiPropertiesTest.java"/>
    </requirement>
    <requirement id="R-027" priority="SHOULD" source="FR-028" origin="code">
      <title>Uniform sync timestamp across a single sync run</title>
      <statement>The system SHOULD stamp every upserted character within a single candidate sync run (syncAll) with the exact same startedAt Instant for lastSyncedAt (and importedAt when newly created).</statement>
      <verification>Given a candidate syncAll run upserting multiple characters, all upserted rows receive the identical startedAt Instant for lastSyncedAt (and importedAt on insert).</verification>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSyncService.java"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSyncServiceTest.java"/>
    </requirement>
    <requirement id="R-028" priority="MUST" source="FR-029" origin="code">
      <title>Defensive clamping of out-of-range AI scores and ratings</title>
      <statement>The system MUST clamp Gemini structured replies whose fitScore is outside 0-100 into [0, 100] and whose mock interview overallRating is outside 1-5 into [1, 5] (preserving null rating) before saving.</statement>
      <verification>Given out-of-range fitScore or overallRating values from Gemini, saved values are clamped to [0, 100] and [1, 5] respectively while null overallRating remains null.</verification>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfileService.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewService.java"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfileServiceTest.java"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewServiceTest.java"/>
    </requirement>
    <requirement id="R-029" priority="MUST" source="DEC-6:X-09" origin="chat">
      <title>Fail-fast database password configuration without hardcoded fallback</title>
      <statement>The system MUST remove the hardcoded postgres password fallback from src/main/resources/application.yml so spring.datasource.password binds ${DB_PASSWORD} (or config/local.yml) and fails loudly at startup when no password is configured.</statement>
      <verification>Given application startup with neither DB_PASSWORD nor config/local.yml spring.datasource.password set, startup fails loudly rather than connecting with a hardcoded default password.</verification>
      <evidence kind="doc" ref="docs/EngineeringLog.md"/>
      <evidence kind="code" ref="src/main/resources/application.yml"/>
    </requirement>
    <requirement id="R-030" priority="MUST" source="DEC-39" origin="chat">
      <title>Candidate profile retrieval</title>
      <statement>The system MUST expose GET /api/candidates/{id} returning the candidate record (as listed by GET /api/candidates) together with its catchphrases, or 404 if the id is unknown.</statement>
      <verification>Given GET /api/candidates/{id}, a known id returns 200 with the record and catchphrases, and an unknown id returns 404.</verification>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/CandidateController.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSearchService.java"/>
    </requirement>
    <requirement id="R-031" priority="MUST" source="DEC-39" origin="chat">
      <title>Requisition listing by status</title>
      <statement>The system MUST expose GET /api/requisitions?status= returning the requisitions in that status (default OPEN), newest openedDate first, each with hiredCandidates, the names of the people hired into it (empty when none).</statement>
      <verification>Given GET /api/requisitions, only OPEN requisitions return, newest first; given status=FILLED, filled requisitions return with the names of who was hired.</verification>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/RequisitionController.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/RequisitionRepository.java"/>
      <evidence kind="test" ref="frontend/scripts/verify-recruiting.mjs"/>
    </requirement>
    <requirement id="R-032" priority="MUST" source="DEC-39" origin="chat">
      <title>A hire fills the requisition</title>
      <statement>The system MUST set a requisition's status to FILLED when one of its applications reaches HIRED, by offer or by transition, and MUST at startup set any OPEN requisition that already has a HIRED application to FILLED; rejection and withdrawal leave it unchanged.</statement>
      <verification>Given an application at OFFER, moving it to HIRED marks its requisition FILLED; after startup no OPEN requisition has a HIRED application; rejecting an application leaves the requisition OPEN.</verification>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineService.java"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineServiceTest.java"/>
      <evidence kind="test" ref="frontend/scripts/verify-recruiting.mjs"/>
      <evidence kind="code" ref="src/main/resources/data.sql"/>
    </requirement>
    <requirement id="R-033" priority="MUST" source="DEC-39" origin="chat">
      <title>Open and closed requisitions on the opening page</title>
      <statement>The frontend MUST list on the opening page the open requisitions, each with Fill (open its ranked matches) and Delete (after confirmation, set it to CANCELLED, keeping its applications and history), and the closed (FILLED) requisitions, read-only, each with the names of who was hired.</statement>
      <verification>Given the opening page, Fill shows that requisition's ranked matches; Delete, once confirmed, removes it from both lists and it stays absent after a reload; a hired requisition appears in the closed list with the hired name.</verification>
      <evidence kind="code" ref="frontend/src/components/OpeningPage.jsx"/>
      <evidence kind="code" ref="frontend/src/components/RequisitionList.jsx"/>
      <evidence kind="test" ref="frontend/scripts/verify-recruiting.mjs"/>
    </requirement>
    <requirement id="R-034" priority="MUST" source="DEC-39" origin="chat">
      <title>Candidate profiles and adding from search</title>
      <statement>The frontend MUST offer a profile view on every ranked match and search result, and from a search result's profile let the user add the candidate to an open requisition or to a new one made from the requisition form, going straight to the Fit Score page.</statement>
      <verification>Given a ranked match or search result, View profile shows the candidate record; adding from a search profile creates the application and shows the Fit Score page.</verification>
      <evidence kind="code" ref="frontend/src/components/CandidateProfile.jsx"/>
      <evidence kind="code" ref="frontend/src/components/AddToRequisition.jsx"/>
      <evidence kind="test" ref="frontend/scripts/verify-recruiting.mjs"/>
    </requirement>
    <requirement id="R-035" priority="MUST" source="DEC-39" origin="chat">
      <title>Reject from the assessment pages</title>
      <statement>The frontend MUST offer, on the Fit Score and Mock Interview pages, a control that moves the application to REJECTED and returns to the requisition's ranked matches, and MUST NOT offer it once the application is in a terminal stage.</statement>
      <verification>Given an active application on the Fit Score or Mock Interview page, the control rejects it and shows the ranked matches; after a hire it is absent.</verification>
      <evidence kind="code" ref="frontend/src/App.jsx"/>
      <evidence kind="code" ref="frontend/src/components/PageNav.jsx"/>
      <evidence kind="test" ref="frontend/scripts/verify-recruiting.mjs"/>
    </requirement>
    <requirement id="R-036" priority="MUST" source="DEC-41" origin="chat">
      <title>Hideable requisition lists below candidate search</title>
      <statement>The frontend MUST place candidate search above the open and closed requisition lists on the opening page, and MUST let the user hide and show each list on its own, keeping the choice while the app stays loaded.</statement>
      <verification>Given the opening page, candidate search sits above both lists; each list hides and shows on its own; a hidden list is still hidden after visiting a requisition and returning.</verification>
      <evidence kind="code" ref="frontend/src/components/OpeningPage.jsx"/>
      <evidence kind="code" ref="frontend/src/components/RequisitionList.jsx"/>
      <evidence kind="code" ref="frontend/src/App.jsx"/>
      <evidence kind="test" ref="frontend/scripts/verify-recruiting.mjs"/>
    </requirement>
    <requirement id="R-037" priority="MUST" source="DEC-42" origin="chat">
      <title>Resume an application from its requisition</title>
      <statement>The system MUST list a requisition's applications newest first with the candidate's name, stage and reachable stages (GET /api/requisitions/{id}/applications, 404 for an unknown requisition). The frontend MUST show them on the requisition page, let the user continue any application that has not reached a terminal stage using its stored interview when there is one, and show a candidate with an application that is not REJECTED or WITHDRAWN as already applied.</statement>
      <verification>Given an application left after its interview, reopening the requisition lists it with its stage; Continue shows the cached fit score and the stored interview without generating another; after rejection it has no Continue control and the candidate can be applied again.</verification>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/RequisitionController.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineService.java"/>
      <evidence kind="code" ref="frontend/src/components/Applicants.jsx"/>
      <evidence kind="code" ref="frontend/src/App.jsx"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineServiceTest.java"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/web/WebControllersTest.java"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/DatabaseBehaviourTest.java"/>
      <evidence kind="test" ref="frontend/scripts/verify-recruiting.mjs"/>
    </requirement>
    <requirement id="R-038" priority="MUST" source="DEC-43" origin="chat">
      <title>Applications without a version can still move</title>
      <statement>At startup the system MUST set the version of any job application that has none to 0, so that applications saved before optimistic locking can change stage.</statement>
      <verification>Given an application whose version is null, after the startup scripts run it can be moved to another stage.</verification>
      <evidence kind="code" ref="src/main/resources/data.sql"/>
      <evidence kind="test" ref="src/test/java/com/jivejong/springfieldtalentpipeline/DatabaseBehaviourTest.java"/>
    </requirement>
  </requirements>
  <data_contracts>
    <contract id="DC-01" external="true">
      The Simpsons API GET /characters?page={n} JSON: {count:int, next:string?, prev:string?, pages:int, results:[{id:int, age:int?, gender:string?, name:string, occupation:string?, portrait_path:string?, phrases:string[]?, status:string?}]}; unknown fields (e.g. birthdate) ignored. Portrait CDN URL: {simpsons.cdn-base-url}{portrait_path} (widths 200/500/1280).
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/SimpsonsCharacterPage.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/SimpsonsCharacter.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/SimpsonsApiClient.java"/>
    </contract>
    <contract id="DC-02" external="true">
      Google Gemini OpenAI-compatible POST /chat/completions JSON: Bearer Authorization header; request {model, messages:[{role,content}], response_format:{type:"json_schema", json_schema:{name, strict:true, schema}}, reasoning_effort, temperature, max_completion_tokens}; response {choices:[{message:{role,content}, finish_reason}], usage:{prompt_tokens, completion_tokens, total_tokens}, model}. Structured payload schemas: candidate_profile ({bio, fitScore 0-100, fitRationale}) and mock_interview ({turns[5..8]:[{questionNumber, question, answer}], overallAssessment, overallRating 1-5}).
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/GeminiChat.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/CandidateProfileGenerator.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewGenerator.java"/>
    </contract>
    <contract id="DC-03" external="true">
      Candidate REST API: GET /api/candidates?q= returns CandidateResponse[] ({id, externalId, name, age, gender, occupation, characterStatus, portraitUrl}); GET /api/candidates/{id} returns CandidateProfileResponse ({candidate: CandidateResponse, catchphrases}); POST /api/candidates/sync returns SyncSummary ({startedAt, durationMs, pagesExpected, pagesFetched, pagesFailed, recordsSeen, created, updated, failed, failures:[{externalId, name, reason}]}); 502 error shape {error, detail}.
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/CandidateController.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/SyncSummary.java"/>
    </contract>
    <contract id="DC-04" external="true">
      Requisition REST API: POST /api/requisitions accepts {title, department, targetKeywords, hiringManager, openedDate} returning 201 RequisitionResponse ({id, title, department, targetKeywords, hiringManager, status, openedDate, hiredCandidates}); GET /api/requisitions?status= (default OPEN) returns RequisitionResponse[]; GET /api/requisitions/{id} and PATCH /api/requisitions/{id} ({title?, department?, targetKeywords?, hiringManager?, status?}) return RequisitionResponse; GET /api/requisitions/{id}/applications returns ApplicantResponse[] ({id, candidateId, candidateName, currentStage, allowedNextStages, createdAt}), newest first; GET /api/requisitions/{id}/matches?limit= returns MatchResponse[] ({candidateId, externalId, name, occupation, characterStatus, rank}).
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/RequisitionController.java"/>
    </contract>
    <contract id="DC-05" external="true">
      Applications, AI, Offer, Feedback, and Error REST API: POST/GET /api/applications and POST /{id}/transition ({toStage, note}) return ApplicationResponse ({id, candidateId, requisitionId, currentStage, allowedNextStages, createdAt, updatedAt}); GET /{id}/history returns TransitionResponse[] (404 if unknown); POST/GET /{id}/ai-profile returns AiProfileResponse ({applicationId, bio, fitScore, fitRationale, modelUsed, generatedAt, cached, origin, tokens}); POST /{id}/mock-interview and GET /api/mock-interviews/{sessionId} return InterviewResponse; GET /{id}/mock-interviews returns InterviewSummaryResponse[] (404 if unknown); POST/GET /{id}/feedback uses FeedbackRequest/FeedbackResponse (404 if unknown); POST/GET /{id}/offer uses OfferRequest ({offerAmount}) and OfferResponse; ApiExceptionHandler returns ErrorResponse ({error}) for 400/404/409/502 and InvalidTransitionResponse ({error, currentStage, requestedStage, allowedNextStages}) for 409 invalid transitions.
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/MockInterviewController.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/ApiExceptionHandler.java"/>
    </contract>
    <contract id="DC-06" external="false">
      PostgreSQL tables candidate (id UUID PK, external_id INT UNIQUE NOT NULL, name NOT NULL, age INT, gender, occupation TEXT, character_status VARCHAR(32) NOT NULL, portrait_path, imported_at TIMESTAMPTZ NOT NULL, last_synced_at TIMESTAMPTZ NOT NULL) and candidate_phrase (candidate_id UUID FK, phrase_order INT, phrase TEXT), plus GIN index idx_candidate_occupation_fts on to_tsvector('english', coalesce(occupation, '')). Retained indefinitely; re-sync updates in place.
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/Candidate.java"/>
      <evidence kind="code" ref="src/main/resources/data.sql"/>
    </contract>
    <contract id="DC-07" external="false">
      PostgreSQL table requisition (id UUID PK, title NOT NULL, department, target_keywords TEXT NOT NULL, hiring_manager, status VARCHAR(32) NOT NULL, opened_date DATE NOT NULL, keywords_updated_at TIMESTAMPTZ NOT NULL). Retained indefinitely.
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/Requisition.java"/>
    </contract>
    <contract id="DC-08" external="false">
      PostgreSQL tables job_application (id UUID PK, candidate_id UUID NOT NULL indexed, requisition_id UUID NOT NULL indexed, current_stage VARCHAR(32) NOT NULL, created_at TIMESTAMPTZ NOT NULL, updated_at TIMESTAMPTZ NOT NULL, version BIGINT for optimistic locking) and stage_transition (id UUID PK, application_id UUID NOT NULL indexed, from_stage VARCHAR(32), to_stage VARCHAR(32) NOT NULL, transitioned_at TIMESTAMPTZ NOT NULL, note TEXT). No DB foreign keys; retained indefinitely.
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/JobApplication.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/StageTransition.java"/>
    </contract>
    <contract id="DC-09" external="false">
      PostgreSQL table ai_candidate_profile (id UUID PK, application_id UUID UNIQUE NOT NULL uk_ai_profile_application, generated_bio TEXT NOT NULL, fit_score INT NOT NULL, fit_rationale TEXT NOT NULL, model_used NOT NULL, generated_at TIMESTAMPTZ NOT NULL). No DB FK; overwritten in place on refresh/staleness.
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfile.java"/>
    </contract>
    <contract id="DC-10" external="false">
      PostgreSQL tables mock_interview_session (id UUID PK, application_id UUID NOT NULL indexed, status VARCHAR(16) NOT NULL, overall_assessment TEXT, overall_rating INT, model_used NOT NULL, generated_at TIMESTAMPTZ NOT NULL) and mock_interview_turn (id UUID PK, session_id UUID FK NOT NULL, question_number INT NOT NULL, question TEXT NOT NULL, answer TEXT NOT NULL). Append-only per generation attempt.
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewSession.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewTurn.java"/>
    </contract>
    <contract id="DC-11" external="false">
      PostgreSQL table recruiter_feedback (id UUID PK, application_id UUID NOT NULL indexed, session_id UUID indexed, rating INT NOT NULL, comments TEXT, created_at TIMESTAMPTZ NOT NULL). No DB foreign keys; append-only.
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/RecruiterFeedback.java"/>
    </contract>
    <contract id="DC-12" external="false">
      PostgreSQL tables occupation_wage (soc_code VARCHAR(16) PK, occ_title TEXT NOT NULL, pct10 INT, pct25 INT, median INT, pct75 INT, pct90 INT) with GIN index idx_occupation_wage_title_fts and 831-row idempotent BLS OEWS May 2025 seed (6 rows with NULL percentiles), and offer_decision (id UUID PK, application_id UUID NOT NULL indexed, offer_amount INT NOT NULL, matched_soc_code VARCHAR(16) NOT NULL, matched_occupation_title TEXT NOT NULL, wage_range_low INT NOT NULL, wage_range_high INT NOT NULL, decision VARCHAR(16) NOT NULL, decision_rationale TEXT NOT NULL, decided_at TIMESTAMPTZ NOT NULL). offer_decision.application_id is unique (uk_offer_decision_application); no DB FK.
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OccupationWage.java"/>
      <evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferDecision.java"/>
      <evidence kind="code" ref="src/main/resources/data.sql"/>
      <evidence kind="code" ref="src/main/resources/db/occupation_wage_seed.sql"/>
    </contract>
    <contract id="DC-13" external="false">
      Configuration contract: src/main/resources/application.yml optionally imports ./config/local.yml (gitignored; template in config/local.yml.example) and binds env vars DB_URL, DB_USERNAME, DB_PASSWORD (no hardcoded fallback per R-029), GEMINI_API_KEY, plus simpsons.* and gemini.* properties.
      <evidence kind="code" ref="src/main/resources/application.yml"/>
      <evidence kind="code" ref="config/local.yml.example:1-12"/>
    </contract>
  </data_contracts>
  <non_goals>
    <non_goal>Single-character detail fetch from GET /characters/{id} on The Simpsons API (excluded per DEC-33; paginated sync ingests all required character data).</non_goal>
    <non_goal>Event-name input (ADVANCE/REJECT/WITHDRAW) on POST /api/applications/{id}/transition (excluded per DEC-2).</non_goal>
    <non_goal>Groq API integration and openai/gpt-oss-20b/120b model configuration (superseded by Google Gemini per DEC-3).</non_goal>
    <non_goal>Database foreign-key constraints on job_application, stage_transition, ai_candidate_profile, mock_interview_session, and recruiter_feedback (bare UUID columns kept per DEC-5).</non_goal>
  </non_goals>
  <later/>
  <constraints>
    <constraint basis="observed" area="technical">Java 21 toolchain, Gradle 9.7.1 wrapper, and Spring Boot 3.5.16 pinned by Spring Statemachine 4.0.2 (Boot 3.5 OSS support ended 2026-06-30).<evidence kind="code" ref="build.gradle"/><evidence kind="code" ref="gradle/wrapper/gradle-wrapper.properties:4"/></constraint>
    <constraint basis="observed" area="technical">PostgreSQL is strictly required (no embedded DB fallback) due to native to_tsvector, plainto_tsquery, ts_rank, GIN indexes, and ON CONFLICT DO NOTHING SQL.<evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/CandidateMatchRepository.java"/><evidence kind="code" ref="src/main/resources/data.sql"/><evidence kind="code" ref="src/main/resources/db/occupation_wage_seed.sql"/></constraint>
    <constraint basis="observed" area="technical">JPA uses ddl-auto update, open-in-view false, defer-datasource-initialization true, and spring.sql.init.mode always, with no Flyway/Liquibase migrations.<evidence kind="code" ref="src/main/resources/application.yml"/></constraint>
    <constraint basis="observed" area="environment">Frontend requires Node ^20.19.0 or &gt;=22.12.0 (React 19.3, Vite 8.3, Playwright 1.63) and relies on Vite dev server on port 5173 proxying /api to http://localhost:8081 by default (override with VITE_API_TARGET); frontend requests abort after 15s, or 130s for AI generation calls; backend has no CORS configuration.<evidence kind="code" ref="frontend/package.json:6-26"/><evidence kind="code" ref="frontend/vite.config.js"/></constraint>
    <constraint basis="observed" area="technical">Upstream HTTP budgets: Simpsons API 10s connect / 30s read / 200ms inter-page pause; Gemini API 10s connect / 120s read / 3000 max completion tokens / reasoning_effort low / 4 attempts on HTTP 429.<evidence kind="code" ref="src/main/resources/application.yml"/><evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/GeminiClient.java"/></constraint>
    <constraint basis="observed" area="environment">Observed dataset volumes: 1,182 Simpsons characters across 60 fixed 20-item pages (age null for 94%, phrases empty for 77%); 831 BLS OEWS May 2025 wage rows (6 with NULL percentiles).<evidence kind="code" ref="src/main/resources/db/occupation_wage_seed.sql"/><evidence kind="doc" ref="docs/SIMPSONS_API.md"/></constraint>
    <constraint basis="observed" area="working">Non-commercial public portfolio demo under MIT license requiring CC BY-SA attribution to The Simpsons Wiki / The Simpsons API; monorepo GitHub Actions only mirrors subtrees and runs no CI build or test jobs.<evidence kind="doc" ref="license"/><evidence kind="doc" ref="README.md"/><evidence kind="code" ref="../.github/workflows/mirror.yml"/></constraint>
  </constraints>
  <assumptions_and_debt>
    <debt severity="high" area="auth">No authentication, authorization, or API rate limiting on any endpoint, including POST /api/candidates/sync, Gemini-calling AI endpoints, and /actuator/health with show-details always.<evidence kind="code" ref="src/main/resources/application.yml"/><evidence kind="code" ref="build.gradle"/></debt>
    <debt severity="medium" area="concurrency">Concurrent POST /api/applications for the same candidate and requisition can both pass the duplicate check; job_application has no unique constraint on the pair.<evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineService.java"/><evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/JobApplication.java"/></debt>
    <debt severity="low" area="concurrency">Optimistic-lock and unique-constraint conflicts are not handled by ApiExceptionHandler and surface as HTTP 500.<evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/ApiExceptionHandler.java"/></debt>
    <debt severity="medium" area="schema">Six entities (JobApplication, StageTransition, AiCandidateProfile, MockInterviewSession, RecruiterFeedback, OfferDecision) store bare UUID columns without database foreign-key constraints, permitting orphaned rows (kept per DEC-5).<evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/JobApplication.java"/><evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/RecruiterFeedback.java"/><evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferDecision.java"/></debt>
    <debt severity="medium" area="schema">Database schema relies exclusively on Hibernate ddl-auto update with no versioned migration tool (Flyway/Liquibase).<evidence kind="code" ref="src/main/resources/application.yml"/></debt>
    <debt severity="low" area="state">The 409 for an offer outside OFFER reports requestedStage OFFER and, from INTERVIEWING, lists OFFER in allowedNextStages; the message explains that the application must already be there.<evidence kind="code" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferService.java"/></debt>
    <debt severity="low" area="docs">Files under docs/ other than SPEC.md are historical records and are not kept current.</debt>
  </assumptions_and_debt>
  <open_questions/>
  <change_log>
    <entry version="1.0" date="2026-12-13">Reconciled audit-only SPEC.audit.md into authoritative T1 public spec (R-001–R-029, DEC-1–DEC-34).</entry>
    <entry version="1.1" date="2026-12-13">Trim review reconciliation: HIRED blocks re-application (DEC-35); unknown application IDs return 404 (DEC-36); usedFallbackOccupation kept (DEC-37); ten shipped behaviors added (DEC-38); completed to_build and to_delete items cleared; fixed debt removed; the config/local.yml groq block question closed (user confirmed no groq block).</entry>
    <entry version="1.2" date="2026-12-13">Default backend port changed from 8080 to 8081 (R-023, environment constraint).</entry>
    <entry version="1.3" date="2026-12-14">Added open requisitions, candidate profiles, add-from-search, reject from the assessment pages and fill-on-hire (R-030–R-035, DEC-39); candidate search limited to the opening page (R-025); dev server reachable on 127.0.0.1 (R-023).</entry>
    <entry version="1.4" date="2026-12-14">Requisition listing takes a status and returns hired names; hired requisitions are closed at startup and listed on the opening page (R-020, R-031–R-033, DEC-40).</entry>
    <entry version="1.5" date="2026-12-14">Requisition lists can be hidden and sit below candidate search (R-036, DEC-41).</entry>
    <entry version="1.6" date="2026-12-14">Applications can be resumed from their requisition (R-037, DEC-42); applications with no version are given one at startup (R-038, DEC-43); test counts and line numbers removed from evidence, with the entry for the deleted StageTransitionRecorder.</entry>
  </change_log>
  <components>
    <component class="required" requirement="R-001" ref="src/main/java/com/jivejong/springfieldtalentpipeline/SpringfieldTalentPipelineApplication.java">Spring Boot entry point enabling GeminiProperties and SimpsonsApiProperties.<evidence>Entry point loaded by SpringfieldTalentPipelineApplicationTests.java.</evidence></component>
    <component class="required" requirement="R-002" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/CandidateController.java">REST controller exposing GET /api/candidates, GET /api/candidates/{id}, and POST /api/candidates/sync.<evidence>Mapped at /api/candidates; called by frontend/src/lib/api.js and README.md.</evidence></component>
    <component class="required" requirement="R-002" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSyncService.java">Paginated serial candidate sync orchestrator with failure isolation.<evidence>Injected into CandidateController.java; verified by CandidateSyncServiceTest.java.</evidence></component>
    <component class="required" requirement="R-002" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateUpserter.java">Per-record REQUIRES_NEW transactional candidate upserter bean.<evidence>Injected into CandidateSyncService.java; mocked in CandidateSyncServiceTest.java.</evidence></component>
    <component class="required" requirement="R-002" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/SimpsonsApiClient.java">HTTP client for The Simpsons API pagination and portrait URL assembly, configured by SimpsonsApiProperties.<evidence>Injected into CandidateSyncService.java and CandidateController.java; portrait logic tested by SimpsonsApiClientPortraitTest.java.</evidence></component>
    <component class="required" requirement="R-003" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/Candidate.java">Candidate JPA entity, CandidateRepository, and CharacterStatus enum.<evidence>Used across candidate/, pipeline/, ai/, offer/, requisition/; CharacterStatus tested by CharacterStatusTest.java.</evidence></component>
    <component class="required" requirement="R-006" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/RequisitionService.java">Requisition lifecycle and status-listing service with RequisitionController (including GET /api/requisitions?status= and GET /api/requisitions/{id}/applications), Requisition entity, RequisitionRepository, and RequisitionStatus.<evidence>Injected into RequisitionController.java; verified by RequisitionServiceTest.java and WebControllersTest.java.</evidence></component>
    <component class="required" requirement="R-008" ref="src/main/java/com/jivejong/springfieldtalentpipeline/requisition/RequisitionMatchingService.java">PostgreSQL FTS candidate matching service with CandidateMatchRepository and CandidateMatch projection.<evidence>Injected into RequisitionController.java; called by frontend/src/lib/api.js.</evidence></component>
    <component class="required" requirement="R-009" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/JobApplicationController.java">REST controller for applications, transitions, history, AI profiles, mock interviews, feedback, and offers.<evidence>Mapped at /api/applications; called by frontend/src/lib/api.js.</evidence></component>
    <component class="required" requirement="R-009" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineService.java">Application creation, state-machine transition execution, and history service with JobApplication and StageTransition entities/repositories.<evidence>Injected into JobApplicationController.java and OfferService.java.</evidence></component>
    <component class="required" requirement="R-010" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/PipelineStateMachineConfig.java">Spring Statemachine transition table with PipelineStage, PipelineEvent, and PipelineTransitionRules.<evidence>Wired into PipelineService.java; verified by PipelineStateMachineConfigTest.java.</evidence></component>
    <component class="required" requirement="R-019" ref="src/main/java/com/jivejong/springfieldtalentpipeline/pipeline/RecruiterFeedbackService.java">Human recruiter feedback service with RecruiterFeedback entity and repository.<evidence>Injected into JobApplicationController.java; verified by RecruiterFeedbackServiceTest.java.</evidence></component>
    <component class="required" requirement="R-018" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/GeminiClient.java">Structured JSON HTTP client for Gemini with 429 retry, GeminiChat wire DTOs, GeminiProperties, and GeminiException.<evidence>Injected into CandidateProfileGenerator.java and MockInterviewGenerator.java; GeminiProperties tested by GeminiPropertiesTest.java.</evidence></component>
    <component class="required" requirement="R-014" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/AiCandidateProfileService.java">Cache-aside AI profile service with AiCandidateProfileStore, CandidateProfileGenerator, AiCandidateProfile, and repository.<evidence>Injected into JobApplicationController.java; verified by AiCandidateProfileServiceTest.java.</evidence></component>
    <component class="required" requirement="R-016" ref="src/main/java/com/jivejong/springfieldtalentpipeline/ai/MockInterviewService.java">Mock interview generation/query service with MockInterviewStore, MockInterviewGenerator, MockInterviewSession/Turn, status, and repository.<evidence>Injected into JobApplicationController.java and MockInterviewController.java; verified by MockInterviewServiceTest.java.</evidence></component>
    <component class="required" requirement="R-021" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OfferService.java">Deterministic BLS wage-based offer evaluation service with OccupationMatcher, OccupationWage, OfferDecision, OfferOutcome, and repositories.<evidence>Injected into JobApplicationController.java; exercised end-to-end by frontend/scripts/verify-offer.mjs.</evidence></component>
    <component class="required" requirement="R-011" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/ApiExceptionHandler.java">Global REST exception handler mapping domain/upstream exceptions to HTTP 400, 404, 409, and 502.<evidence>@RestControllerAdvice handling InvalidTransitionException, DuplicateApplicationException, NoSuchElementException, GeminiException, IllegalArgumentException.</evidence></component>
    <component class="required" requirement="R-001" ref="src/main/resources/application.yml">Spring Boot runtime configuration for Postgres, JPA, SQL init, Actuator, Simpsons API, and Gemini.<evidence>Loaded at boot; defines datasource, actuator health, simpsons.*, and gemini.* properties.</evidence></component>
    <component class="required" requirement="R-020" ref="src/main/resources/data.sql">Startup SQL scripts (data.sql and db/occupation_wage_seed.sql) creating FTS GIN indexes, closing hired requisitions and seeding 831 BLS wage rows.<evidence>Referenced by spring.sql.init.data-locations in application.yml.</evidence></component>
    <component class="required" requirement="R-023" ref="frontend/src/App.jsx">React 19 / Vite 8 demo shell, Vite /api proxy, api.js client, RequisitionForm, MatchList, FitScore, Interview, and PageNav.<evidence>Mounted by frontend/src/main.jsx; exercised by frontend/scripts/verify-stage-b.mjs.</evidence></component>
    <component class="required" requirement="R-024" ref="frontend/src/components/PipelineActions.jsx">Decision, OfferForm/OfferOutcome, CandidateSearch, and Status UI components.<evidence>Rendered by frontend/src/App.jsx and components/OpeningPage.jsx; exercised by frontend/scripts/verify.mjs, verify-error.mjs, and verify-offer.mjs.</evidence></component>
    <component class="incidental" requirement="R-002" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/CandidateController.java">Controller-local SimpsonsApiException handler duplicating ApiExceptionHandler with a different JSON shape ({error, detail}).<evidence>Only @ExceptionHandler outside ApiExceptionHandler.java; returns Map instead of ErrorResponse.</evidence></component>
    <component class="incidental" requirement="R-005" ref="src/main/java/com/jivejong/springfieldtalentpipeline/candidate/CandidateSearchService.java">Single-caller pass-through service wrapping two CandidateRepository queries.<evidence>Only injected in CandidateController.java; 7 executable lines.</evidence></component>
    <component class="incidental" requirement="R-017" ref="src/main/java/com/jivejong/springfieldtalentpipeline/web/MockInterviewController.java">Single-endpoint controller that reuses JobApplicationController.InterviewResponse.<evidence>One @GetMapping("/{sessionId}") method delegating to MockInterviewService.getWithTurns.</evidence></component>
    <component class="speculative" requirement="R-013" ref="src/main/java/com/jivejong/springfieldtalentpipeline/config/GeminiProperties.java">Separate gemini.models.profile and gemini.models.interview properties kept per DEC-34.<evidence>Both default to gemini-3.1-flash-lite in GeminiProperties.java and application.yml; tested in GeminiPropertiesTest.</evidence></component>
    <component class="speculative" requirement="R-020" ref="src/main/java/com/jivejong/springfieldtalentpipeline/offer/OccupationWage.java">Seeded pct25, median, and pct75 wage columns and getters kept per DEC-34.<evidence>Present in 831-row db/occupation_wage_seed.sql; OfferService reads only pct10 and pct90.</evidence></component>
    <component class="required" requirement="R-033" ref="frontend/src/components/OpeningPage.jsx">Opening page: requisition form, open and closed RequisitionList and candidate search.<evidence>Rendered by frontend/src/App.jsx.</evidence></component>
    <component class="required" requirement="R-034" ref="frontend/src/components/CandidateProfile.jsx">Candidate profile view and AddToRequisition control.<evidence>Used by MatchList.jsx and CandidateSearch.jsx.</evidence></component>
    <component class="required" requirement="R-037" ref="frontend/src/components/Applicants.jsx">Applicants panel and the hook that fetches a requisition's applications.<evidence>Used by frontend/src/App.jsx.</evidence></component>
  </components>
  <decisions>
    <decision id="DEC-1" superseded_by="DEC-35" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="R-009, FR-010, X-01">Allow re-application after terminal HIRED stage (block 409 only for active stages SOURCED, SCREENING, INTERVIEWING, OFFER); treated as MUST.</decision>
    <decision id="DEC-2" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="R-011, FR-012, X-03, X-11">Accept only upper-case PipelineStage toStage on POST /transition and keep PipelineService writing stage_transition rows; treated as MUST.</decision>
    <decision id="DEC-3" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="R-026, FR-027, X-02, DC-02">Keep Google Gemini OpenAI-compatible provider, gemini-3.1-flash-lite, reasoning_effort low, and no reasoning_format over historical Groq docs; treated as MUST.</decision>
    <decision id="DEC-4" superseded_by="DEC-36" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="R-012, R-017, R-019, FR-013, FR-018, FR-020, X-10">Keep returning 200 [] for unknown applicationId on GET /history, /mock-interviews, and /feedback.</decision>
    <decision id="DEC-5" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="DC-08, DC-09, DC-10, DC-11, DC-12, X-05">Keep bare UUID columns without DB foreign keys on application, stage_transition, ai_candidate_profile, mock_interview_session, and recruiter_feedback.</decision>
    <decision id="DEC-6" bucket="DIRECT_CONFLICT" choice="USE DOC" refs="R-029, DC-13, X-09">Remove hardcoded :postgres fallback for DB_PASSWORD in application.yml so missing credentials fail loudly at startup.</decision>
    <decision id="DEC-7" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="R-014, FR-015, X-06">Keep AiCandidateProfileService.generateOrGet non-transactional with eager phrase loading via findWithPhrasesById.</decision>
    <decision id="DEC-8" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-SHOULD" refs="R-001, FR-001">Keep GET /actuator/health with show-details always as SHOULD.</decision>
    <decision id="DEC-9" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-002, FR-002">Keep POST /api/candidates/sync paginated serial sync with REQUIRES_NEW failure isolation as MUST.</decision>
    <decision id="DEC-10" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-003, FR-003">Keep CharacterStatus normalization with UNKNOWN fallback and warning log as MUST.</decision>
    <decision id="DEC-11" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-SHOULD" refs="R-004, FR-004">Keep read-time portraitUrl resolution against simpsons.cdn-base-url as SHOULD.</decision>
    <decision id="DEC-12" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-005, FR-005">Keep GET /api/candidates?q= listing and case-insensitive substring search as MUST.</decision>
    <decision id="DEC-13" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-006, FR-007">Keep POST /api/requisitions and GET /api/requisitions/{id} as MUST.</decision>
    <decision id="DEC-14" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-SHOULD" refs="R-007, FR-008">Keep PATCH /api/requisitions/{id} and keywordsUpdatedAt staleness clock as SHOULD.</decision>
    <decision id="DEC-15" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-008, FR-009">Keep GET /api/requisitions/{id}/matches PostgreSQL FTS matching as MUST.</decision>
    <decision id="DEC-16" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-010, FR-011">Keep Spring Statemachine single-step forward and terminal stage transition table as MUST.</decision>
    <decision id="DEC-17" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-012, FR-013">Keep GET /api/applications/{id} and GET /api/applications/{id}/history as MUST.</decision>
    <decision id="DEC-18" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-013, FR-014">Keep optional Gemini API configuration with non-AI bootability as MUST.</decision>
    <decision id="DEC-19" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-014, FR-015">Keep cache-aside POST /api/applications/{id}/ai-profile generation as MUST.</decision>
    <decision id="DEC-20" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-SHOULD" refs="R-015, FR-016">Keep cached-only GET /api/applications/{id}/ai-profile read as SHOULD.</decision>
    <decision id="DEC-21" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-016, FR-017">Keep single-shot POST /api/applications/{id}/mock-interview generation and FAILED recording as MUST.</decision>
    <decision id="DEC-22" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-SHOULD" refs="R-017, FR-018">Keep mock interview listing and transcript retrieval endpoints as SHOULD.</decision>
    <decision id="DEC-23" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-018, FR-019">Keep Gemini structured JSON client with HTTP 429 retry up to 4 attempts as MUST.</decision>
    <decision id="DEC-24" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-SHOULD" refs="R-019, FR-020">Keep POST/GET /api/applications/{id}/feedback endpoints as SHOULD.</decision>
    <decision id="DEC-25" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-021, FR-022, X-07">Keep deterministic BLS wage-backed POST /api/applications/{id}/offer evaluation as MUST.</decision>
    <decision id="DEC-26" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-SHOULD" refs="R-022, FR-023, X-07">Keep stored offer retrieval GET /api/applications/{id}/offer as SHOULD.</decision>
    <decision id="DEC-27" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-023, FR-024, X-07">Keep four-page React demo flow with state preservation and Vite /api proxy as MUST.</decision>
    <decision id="DEC-28" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-024, FR-025, X-07">Keep frontend one-step offer walk and reject controls as MUST.</decision>
    <decision id="DEC-29" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-SHOULD" refs="R-025, FR-026, X-07">Keep collapsible frontend candidate search panel with 50-row cap and four render states as SHOULD.</decision>
    <decision id="DEC-30" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-020, FR-021">Keep startup GIN FTS index creation and idempotent 831-row BLS wage seeding as MUST.</decision>
    <decision id="DEC-31" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-SHOULD" refs="R-027, FR-028">Keep uniform startedAt sync timestamp across a single syncAll run as SHOULD.</decision>
    <decision id="DEC-32" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP-MUST" refs="R-028, FR-029">Keep defensive clamping of out-of-range AI fitScore and overallRating as MUST.</decision>
    <decision id="DEC-33" bucket="MISSING_IN_CODE" choice="OUT" refs="FR-006, X-04">Exclude unbuilt single-character GET /characters/{id} fetch from The Simpsons API as a non-goal.</decision>
    <decision id="DEC-34" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP 1,2; DELETE 3-12" refs="R-013, R-020">Keep GeminiProperties.java and OccupationWage.java; schedule the remaining 10 speculative and dead components for deletion.</decision>
    <decision id="DEC-35" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="R-009, DEC-1">Block re-application (409) when an application for the pair is HIRED; only REJECTED and WITHDRAWN allow it. User decision 2026-12-13.</decision>
    <decision id="DEC-36" bucket="DIRECT_CONFLICT" choice="KEEP CODE" refs="R-012, R-017, R-019, DC-05, DEC-4">Return 404 for an unknown applicationId on GET /history, /mock-interviews and /feedback. User decision 2026-12-13.</decision>
    <decision id="DEC-37" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP" refs="R-022, DEC-34">Keep OfferDecision.usedFallbackOccupation(), which JobApplicationController calls. User decision 2026-12-13.</decision>
    <decision id="DEC-38" bucket="UNDOCUMENTED_IN_CODE" choice="KEEP" refs="R-008, R-009, R-014, R-018, R-019, R-021, DC-08, DC-12">Record the behaviors shipped in 8b80429: match limit cap, feedback sessionId check, OPEN-only applications, blank AI field rejection, optimistic locking, unique offer decision, Retry-After cap, frontend request timeouts, VITE_API_TARGET, off-stage offer message. User decision 2026-12-13.</decision>
    <decision id="DEC-39" bucket="NEW_FEATURE" choice="ADD" refs="R-030, R-031, R-032, R-033, R-034, R-035">Fill opens a requisition and an accepted offer marks it FILLED; Delete cancels and keeps history; adding from search offers a new or an open requisition. Existing hired requisitions are not backfilled. User decision 2026-12-14.</decision>
    <decision id="DEC-40" bucket="NEW_FEATURE" choice="ADD" refs="R-020, R-031, R-032, R-033, DEC-39">Any requisition with a hired candidate is closed, including ones hired before the rule (this replaces the no-backfill sentence of DEC-39), and closed requisitions are listed with who was hired. User decision 2026-12-14.</decision>
    <decision id="DEC-41" bucket="NEW_FEATURE" choice="ADD" refs="R-036">The open and closed requisition lists can be hidden, and candidate search sits above both. User decision 2026-12-14.</decision>
    <decision id="DEC-42" bucket="NEW_FEATURE" choice="ADD" refs="R-037">List a requisition's applications and let an unfinished one be continued from its row. User decision 2026-12-14.</decision>
    <decision id="DEC-43" bucket="NEW_FEATURE" choice="ADD" refs="R-038">Give applications with no version the value 0 in a startup statement. User decision 2026-12-14.</decision>
  </decisions>
  <execution_directives>
    <to_build/>
    <to_delete/>
    <invariants_to_preserve>
      <ref id="R-001"/>
      <ref id="R-002"/>
      <ref id="R-003"/>
      <ref id="R-004"/>
      <ref id="R-005"/>
      <ref id="R-006"/>
      <ref id="R-007"/>
      <ref id="R-008"/>
      <ref id="R-009"/>
      <ref id="R-010"/>
      <ref id="R-011"/>
      <ref id="R-012"/>
      <ref id="R-013"/>
      <ref id="R-014"/>
      <ref id="R-015"/>
      <ref id="R-016"/>
      <ref id="R-017"/>
      <ref id="R-018"/>
      <ref id="R-019"/>
      <ref id="R-020"/>
      <ref id="R-021"/>
      <ref id="R-022"/>
      <ref id="R-023"/>
      <ref id="R-024"/>
      <ref id="R-025"/>
      <ref id="R-026"/>
      <ref id="R-027"/>
      <ref id="R-028"/>
      <ref id="R-029"/>
      <ref id="R-030"/>
      <ref id="R-031"/>
      <ref id="R-032"/>
      <ref id="R-033"/>
      <ref id="R-034"/>
      <ref id="R-035"/>
      <ref id="R-036"/>
      <ref id="R-037"/>
      <ref id="R-038"/>
      <ref id="DC-01"/>
      <ref id="DC-02"/>
      <ref id="DC-03"/>
      <ref id="DC-04"/>
      <ref id="DC-05"/>
      <ref id="DC-06"/>
      <ref id="DC-07"/>
      <ref id="DC-08"/>
      <ref id="DC-09"/>
      <ref id="DC-10"/>
      <ref id="DC-11"/>
      <ref id="DC-12"/>
      <ref id="DC-13"/>
    </invariants_to_preserve>
  </execution_directives>
  <gate_report stage="reconciler" date="2026-12-13">
    <check n="1" result="pass">All 34 decisions (DEC-1 through DEC-34) were answered by the user.</check>
    <check n="2" result="pass">Tier is set to T1 (Personal tool) with public visibility.</check>
    <check n="3" result="pass">All 29 requirements (R-001 through R-029) have priority, matching MUST/SHOULD statement, and verification criterion.</check>
    <check n="4" result="pass">All 29 audit FRs, 13 data contracts, 38 components, 7 constraints, 13 debt items, and 13 discrepancies are accounted for with zero silent drops.</check>
    <check n="5" result="pass">All execution_directives IDs (R-029 in to_build; R-001–R-028 and DC-01–DC-12 in invariants_to_preserve) resolve inside the spec; no unresolved FR-IDs appear outside source and decisions/@refs.</check>
    <check n="6" result="na">Audit-only input with no chat spec R-IDs; audit-origin requirements numbered R-001–R-028 with FR-IDs preserved in source, plus R-029 from DEC-6.</check>
    <summary>Reconciled audit-only SPEC.audit.md for SpringfieldTalentPipeline (tier T1, public visibility, e2e goal). Promoted 28 observed requirements to R-001–R-028 (19 MUST, 9 SHOULD) and added R-029 (remove hardcoded DB_PASSWORD fallback per DEC-6). Resolved 7 doc-vs-code conflicts (kept code on HIRED re-application, stage-only transition input, Gemini provider, 200 [] on unknown list IDs, bare UUID columns, and non-transactional AI profile; chose doc to remove postgres password fallback). Excluded FR-006 (GET /characters/{id}) as a non-goal. Marked 10 speculative/dead components for deletion while keeping Gemini per-feature model properties and seeded BLS wage percentile columns. Carried over 13 data contracts, 7 constraints, and 13 debt items; deferred operator cleanup of gitignored config/local.yml.</summary>
  </gate_report>
</requirements_spec>

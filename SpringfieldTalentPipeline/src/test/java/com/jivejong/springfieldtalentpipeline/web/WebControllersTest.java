package com.jivejong.springfieldtalentpipeline.web;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.patch;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.jivejong.springfieldtalentpipeline.ai.AiCandidateProfile;
import com.jivejong.springfieldtalentpipeline.ai.AiCandidateProfileService;
import com.jivejong.springfieldtalentpipeline.ai.GeminiClient;
import com.jivejong.springfieldtalentpipeline.ai.GeminiException;
import com.jivejong.springfieldtalentpipeline.ai.MockInterviewService;
import com.jivejong.springfieldtalentpipeline.ai.MockInterviewSession;
import com.jivejong.springfieldtalentpipeline.candidate.Candidate;
import com.jivejong.springfieldtalentpipeline.candidate.CandidateSearchService;
import com.jivejong.springfieldtalentpipeline.candidate.CandidateSyncService;
import com.jivejong.springfieldtalentpipeline.candidate.CharacterStatus;
import com.jivejong.springfieldtalentpipeline.candidate.SimpsonsApiClient;
import com.jivejong.springfieldtalentpipeline.candidate.SimpsonsApiException;
import com.jivejong.springfieldtalentpipeline.candidate.SyncSummary;
import com.jivejong.springfieldtalentpipeline.offer.OfferDecision;
import com.jivejong.springfieldtalentpipeline.offer.OfferOutcome;
import com.jivejong.springfieldtalentpipeline.offer.OfferService;
import com.jivejong.springfieldtalentpipeline.pipeline.DuplicateApplicationException;
import com.jivejong.springfieldtalentpipeline.pipeline.InvalidTransitionException;
import com.jivejong.springfieldtalentpipeline.pipeline.JobApplication;
import com.jivejong.springfieldtalentpipeline.pipeline.PipelineService;
import com.jivejong.springfieldtalentpipeline.pipeline.PipelineStage;
import com.jivejong.springfieldtalentpipeline.pipeline.RecruiterFeedback;
import com.jivejong.springfieldtalentpipeline.pipeline.RecruiterFeedbackService;
import com.jivejong.springfieldtalentpipeline.pipeline.StageTransition;
import com.jivejong.springfieldtalentpipeline.requisition.CandidateMatch;
import com.jivejong.springfieldtalentpipeline.requisition.Requisition;
import com.jivejong.springfieldtalentpipeline.requisition.RequisitionMatchingService;
import com.jivejong.springfieldtalentpipeline.requisition.RequisitionService;
import com.jivejong.springfieldtalentpipeline.requisition.RequisitionStatus;
import java.time.Instant;
import java.time.LocalDate;
import java.util.List;
import java.util.Map;
import java.util.NoSuchElementException;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.util.ReflectionTestUtils;
import org.springframework.test.web.servlet.MockMvc;

@WebMvcTest({
    CandidateController.class,
    RequisitionController.class,
    JobApplicationController.class,
    MockInterviewController.class
})
class WebControllersTest {

    @Autowired
    private MockMvc mockMvc;

    @MockitoBean
    private CandidateSyncService syncService;

    @MockitoBean
    private CandidateSearchService searchService;

    @MockitoBean
    private SimpsonsApiClient simpsonsApiClient;

    @MockitoBean
    private RequisitionService requisitionService;

    @MockitoBean
    private RequisitionMatchingService matchingService;

    @MockitoBean
    private PipelineService pipelineService;

    @MockitoBean
    private AiCandidateProfileService aiProfileService;

    @MockitoBean
    private MockInterviewService mockInterviewService;

    @MockitoBean
    private RecruiterFeedbackService feedbackService;

    @MockitoBean
    private OfferService offerService;

    @Test
    void candidateSearchAndSyncMapSuccessAndUpstreamFailure() throws Exception {
        Candidate moe = new Candidate(16, "Moe Szyslak");
        ReflectionTestUtils.setField(moe, "id", UUID.randomUUID());
        moe.setOccupation("Bartender");
        moe.setCharacterStatus(CharacterStatus.ALIVE);
        moe.setPortraitPath("/character/16.webp");

        when(searchService.search("moe")).thenReturn(List.of(moe));
        when(simpsonsApiClient.resolvePortraitUrl("/character/16.webp"))
                .thenReturn("https://cdn.thesimpsonsapi.com/500/character/16.webp");

        mockMvc.perform(get("/api/candidates").param("q", "moe"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$[0].name").value("Moe Szyslak"))
                .andExpect(jsonPath("$[0].portraitUrl")
                        .value("https://cdn.thesimpsonsapi.com/500/character/16.webp"));

        when(syncService.syncAll())
                .thenReturn(new SyncSummary(Instant.now(), 100L, 1, 1, 0, 1, 1, 0, 0, List.of()));
        mockMvc.perform(post("/api/candidates/sync"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.created").value(1));

        when(syncService.syncAll()).thenThrow(new SimpsonsApiException("upstream down"));
        mockMvc.perform(post("/api/candidates/sync"))
                .andExpect(status().isBadGateway())
                .andExpect(jsonPath("$.error").value("The Simpsons API is unreachable"));
    }

    private static Requisition sampleRequisition(UUID reqId) {
        Requisition req = new Requisition(
                "Bartender",
                "Food & Beverage",
                "bartender tavern",
                "Marge Simpson",
                LocalDate.of(2026, 9, 9),
                Instant.now());
        ReflectionTestUtils.setField(req, "id", reqId);
        return req;
    }

    @Test
    void createRequisitionReturnsCreatedWithOpenStatus() throws Exception {
        Requisition req = sampleRequisition(UUID.randomUUID());
        when(requisitionService.create(any(), any(), any(), any(), any())).thenReturn(req);

        mockMvc.perform(post("/api/requisitions")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"title":"Bartender","department":"Food & Beverage","targetKeywords":"bartender tavern"}
                                """))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.status").value("OPEN"));
    }

    @Test
    void patchRequisitionReturnsOk() throws Exception {
        UUID reqId = UUID.randomUUID();
        when(requisitionService.update(
                        eq(reqId), any(), any(), any(), any(), eq(RequisitionStatus.FILLED)))
                .thenReturn(sampleRequisition(reqId));

        mockMvc.perform(patch("/api/requisitions/{id}", reqId)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"status":"FILLED"}
                                """))
                .andExpect(status().isOk());
    }

    @Test
    void requisitionMatchesReturnRankedCandidates() throws Exception {
        UUID reqId = UUID.randomUUID();
        CandidateMatch match = new CandidateMatch() {
            @Override public UUID getId() { return UUID.randomUUID(); }
            @Override public Integer getExternalId() { return 16; }
            @Override public String getName() { return "Moe Szyslak"; }
            @Override public String getOccupation() { return "Bartender"; }
            @Override public String getCharacterStatus() { return "ALIVE"; }
            @Override public Double getRank() { return 0.013; }
        };
        when(matchingService.findMatches(reqId, 10)).thenReturn(List.of(match));

        mockMvc.perform(get("/api/requisitions/{id}/matches", reqId).param("limit", "10"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$[0].externalId").value(16))
                .andExpect(jsonPath("$[0].rank").value(0.013));
    }

    @Test
    void unknownRequisitionReturnsNotFound() throws Exception {
        UUID reqId = UUID.randomUUID();
        when(requisitionService.get(reqId)).thenThrow(new NoSuchElementException("No requisition"));

        mockMvc.perform(get("/api/requisitions/{id}", reqId)).andExpect(status().isNotFound());
    }

    @Test
    void applicationTransitionConflictReturnsReachableStagesAndDuplicateReturns409() throws Exception {
        UUID appId = UUID.randomUUID();
        UUID candId = UUID.randomUUID();
        UUID reqId = UUID.randomUUID();

        mockMvc.perform(post("/api/applications")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{}"))
                .andExpect(status().isBadRequest());

        when(pipelineService.createApplication(candId, reqId))
                .thenThrow(new DuplicateApplicationException(appId, PipelineStage.HIRED));
        mockMvc.perform(post("/api/applications")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"candidateId":"%s","requisitionId":"%s"}
                                """.formatted(candId, reqId)))
                .andExpect(status().isConflict());

        when(pipelineService.transition(appId, PipelineStage.HIRED, null))
                .thenThrow(new InvalidTransitionException(
                        PipelineStage.SOURCED,
                        PipelineStage.HIRED,
                        Set.of(PipelineStage.SCREENING, PipelineStage.REJECTED)));

        mockMvc.perform(post("/api/applications/{id}/transition", appId)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"toStage":"HIRED"}
                                """))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.currentStage").value("SOURCED"))
                .andExpect(jsonPath("$.requestedStage").value("HIRED"))
                .andExpect(jsonPath("$.allowedNextStages[0]").value("SCREENING"));
    }

    @Test
    void aiProfileEndpointsMapAMissingProfileAndAGeneratedOne() throws Exception {
        UUID appId = UUID.randomUUID();

        when(aiProfileService.find(appId)).thenReturn(Optional.empty());
        mockMvc.perform(get("/api/applications/{id}/ai-profile", appId))
                .andExpect(status().isNotFound());

        AiCandidateProfile profile = new AiCandidateProfile(appId);
        profile.apply("Bio", 95, "Rationale", "gemini-3.1-flash-lite", Instant.now());
        when(aiProfileService.generateOrGet(appId, false))
                .thenReturn(new AiCandidateProfileService.ProfileResult(
                        profile,
                        AiCandidateProfileService.Origin.GENERATED_FIRST_TIME,
                        new GeminiClient.TokenUsage(10, 20, 30)));
        mockMvc.perform(post("/api/applications/{id}/ai-profile", appId))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.fitScore").value(95))
                .andExpect(jsonPath("$.cached").value(false));

    }

    @Test
    void mockInterviewEndpointsMapUpstreamFailureAndAStoredSession() throws Exception {
        UUID appId = UUID.randomUUID();
        UUID sessionId = UUID.randomUUID();

        when(mockInterviewService.generate(appId)).thenThrow(new GeminiException("upstream error"));
        mockMvc.perform(post("/api/applications/{id}/mock-interview", appId))
                .andExpect(status().isBadGateway());

        MockInterviewSession session = MockInterviewSession.generated(
                appId, "Good.", 4, "gemini-3.1-flash-lite", Instant.now());
        ReflectionTestUtils.setField(session, "id", sessionId);
        session.addTurn(1, "Q1", "A1");
        when(mockInterviewService.getWithTurns(sessionId)).thenReturn(session);
        mockMvc.perform(get("/api/mock-interviews/{sessionId}", sessionId))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.turns[0].question").value("Q1"))
                .andExpect(jsonPath("$.tokens").doesNotExist());

    }

    @Test
    void feedbackEndpointReturnsTheCreatedRating() throws Exception {
        UUID appId = UUID.randomUUID();
        UUID sessionId = UUID.randomUUID();

        RecruiterFeedback fb = new RecruiterFeedback(appId, sessionId, 4, "Solid", Instant.now());
        ReflectionTestUtils.setField(fb, "id", UUID.randomUUID());
        when(feedbackService.record(appId, sessionId, 4, "Solid")).thenReturn(fb);
        mockMvc.perform(post("/api/applications/{id}/feedback", appId)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"sessionId":"%s","rating":4,"comments":"Solid"}
                                """.formatted(sessionId)))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.rating").value(4));

    }

    @Test
    void offerEndpointReturnsTheDecisionAndNewStage() throws Exception {
        UUID appId = UUID.randomUUID();

        JobApplication hiredApp = new JobApplication(UUID.randomUUID(), UUID.randomUUID(), Instant.now());
        ReflectionTestUtils.setField(hiredApp, "id", appId);
        ReflectionTestUtils.setField(hiredApp, "currentStage", PipelineStage.HIRED);
        OfferDecision decision = new OfferDecision(
                appId, 45000, "35-3011", "Bartenders", 20110, 73770, OfferOutcome.ACCEPTED, "Accepted.", Instant.now());
        when(offerService.extendOffer(appId, 45000))
                .thenReturn(new OfferService.OfferResult(decision, hiredApp));
        when(pipelineService.allowedNextStages(appId)).thenReturn(Set.of());

        mockMvc.perform(post("/api/applications/{id}/offer", appId)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"offerAmount":45000}
                                """))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.decision").value("ACCEPTED"))
                .andExpect(jsonPath("$.currentStage").value("HIRED"));
    }

    @Test
    void theCandidateListOmitsCatchphrasesAndTheProfileIncludesThem() throws Exception {
        UUID id = UUID.randomUUID();
        Candidate moe = new Candidate(16, "Moe Szyslak");
        ReflectionTestUtils.setField(moe, "id", id);
        moe.setPhrases(List.of("Moe's Tavern."));
        when(searchService.search(null)).thenReturn(List.of(moe));
        when(searchService.get(id)).thenReturn(moe);

        mockMvc.perform(get("/api/candidates"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$[0].name").value("Moe Szyslak"))
                .andExpect(jsonPath("$[0].catchphrases").doesNotExist())
                .andExpect(jsonPath("$[0].phrases").doesNotExist());
        mockMvc.perform(get("/api/candidates/{id}", id))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.candidate.name").value("Moe Szyslak"))
                .andExpect(jsonPath("$.catchphrases[0]").value("Moe's Tavern."));

        UUID unknown = UUID.randomUUID();
        when(searchService.get(unknown)).thenThrow(new NoSuchElementException("No candidate"));
        mockMvc.perform(get("/api/candidates/{id}", unknown)).andExpect(status().isNotFound());
    }

    @Test
    void requisitionsMapARejectedCreateAKnownIdAndBothListings() throws Exception {
        UUID reqId = UUID.randomUUID();
        Requisition req = new Requisition(
                "Bartender", null, "bartender", null, LocalDate.of(2026, 9, 9), Instant.now());
        ReflectionTestUtils.setField(req, "id", reqId);

        when(requisitionService.create(any(), any(), any(), any(), any()))
                .thenThrow(new IllegalArgumentException("title is required"));
        mockMvc.perform(post("/api/requisitions")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{}"))
                .andExpect(status().isBadRequest());

        when(requisitionService.get(reqId)).thenReturn(req);
        mockMvc.perform(get("/api/requisitions/{id}", reqId))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.title").value("Bartender"));

        mockMvc.perform(get("/api/requisitions")).andExpect(status().isOk());
        verify(requisitionService).list(RequisitionStatus.OPEN);

        when(requisitionService.list(RequisitionStatus.FILLED)).thenReturn(List.of(req));
        when(pipelineService.hiredNames(List.of(reqId)))
                .thenReturn(Map.of(reqId, List.of("Moe Szyslak")));
        mockMvc.perform(get("/api/requisitions").param("status", "FILLED"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$[0].hiredCandidates[0]").value("Moe Szyslak"));
    }

    @Test
    void applicationDetailAndHistoryReturnTheStoredRows() throws Exception {
        UUID appId = UUID.randomUUID();
        JobApplication application =
                new JobApplication(UUID.randomUUID(), UUID.randomUUID(), Instant.now());
        ReflectionTestUtils.setField(application, "id", appId);
        when(pipelineService.get(appId)).thenReturn(application);
        when(pipelineService.allowedNextStages(appId)).thenReturn(Set.of(PipelineStage.SCREENING));
        when(pipelineService.history(appId))
                .thenReturn(List.of(new StageTransition(
                        appId, null, PipelineStage.SOURCED, Instant.now(), "Application created")));

        mockMvc.perform(get("/api/applications/{id}", appId))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.currentStage").value("SOURCED"))
                .andExpect(jsonPath("$.allowedNextStages[0]").value("SCREENING"));
        mockMvc.perform(get("/api/applications/{id}/history", appId))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$[0].toStage").value("SOURCED"));
    }

    @Test
    void unknownApplicationsAre404AndAMissingStageIs400() throws Exception {
        UUID unknown = UUID.randomUUID();
        NoSuchElementException notFound = new NoSuchElementException("No application");
        when(pipelineService.get(unknown)).thenThrow(notFound);
        when(pipelineService.history(unknown)).thenThrow(notFound);
        when(pipelineService.transition(unknown, PipelineStage.SCREENING, null)).thenThrow(notFound);
        when(pipelineService.createApplication(unknown, unknown)).thenThrow(notFound);

        mockMvc.perform(get("/api/applications/{id}", unknown)).andExpect(status().isNotFound());
        mockMvc.perform(get("/api/applications/{id}/history", unknown))
                .andExpect(status().isNotFound());
        mockMvc.perform(post("/api/applications/{id}/transition", unknown)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"toStage":"SCREENING"}
                                """))
                .andExpect(status().isNotFound());
        mockMvc.perform(post("/api/applications")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"candidateId":"%s","requisitionId":"%s"}
                                """.formatted(unknown, unknown)))
                .andExpect(status().isNotFound());
        mockMvc.perform(post("/api/applications/{id}/transition", unknown)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{}"))
                .andExpect(status().isBadRequest());
    }

    @Test
    void aGeneratedMockInterviewIsReturnedAsCreated() throws Exception {
        UUID appId = UUID.randomUUID();
        MockInterviewSession session = MockInterviewSession.generated(
                appId, "Good.", 4, "gemini-3.1-flash-lite", Instant.now());
        when(mockInterviewService.generate(appId))
                .thenReturn(new MockInterviewService.InterviewResult(
                        session, new GeminiClient.TokenUsage(10, 20, 30)));

        mockMvc.perform(post("/api/applications/{id}/mock-interview", appId))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.status").value("GENERATED"));
    }

    @Test
    void aRequisitionsApplicationsAreListedWithStageAndName() throws Exception {
        UUID reqId = UUID.randomUUID();
        UUID appId = UUID.randomUUID();
        JobApplication application = new JobApplication(UUID.randomUUID(), reqId, Instant.now());
        ReflectionTestUtils.setField(application, "id", appId);
        when(pipelineService.applicants(reqId))
                .thenReturn(List.of(new PipelineService.Applicant(application, "Moe Szyslak")));
        when(pipelineService.allowedNextStages(appId)).thenReturn(Set.of(PipelineStage.SCREENING));

        mockMvc.perform(get("/api/requisitions/{id}/applications", reqId))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$[0].id").value(appId.toString()))
                .andExpect(jsonPath("$[0].candidateName").value("Moe Szyslak"))
                .andExpect(jsonPath("$[0].currentStage").value("SOURCED"))
                .andExpect(jsonPath("$[0].allowedNextStages[0]").value("SCREENING"));

        UUID unknown = UUID.randomUUID();
        when(pipelineService.applicants(unknown))
                .thenThrow(new NoSuchElementException("No requisition"));
        mockMvc.perform(get("/api/requisitions/{id}/applications", unknown))
                .andExpect(status().isNotFound());
    }
}

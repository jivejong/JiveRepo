package com.jivejong.springfieldtalentpipeline.offer;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.jivejong.springfieldtalentpipeline.candidate.Candidate;
import com.jivejong.springfieldtalentpipeline.candidate.CandidateRepository;
import com.jivejong.springfieldtalentpipeline.pipeline.InvalidTransitionException;
import com.jivejong.springfieldtalentpipeline.pipeline.JobApplication;
import com.jivejong.springfieldtalentpipeline.pipeline.JobApplicationRepository;
import com.jivejong.springfieldtalentpipeline.pipeline.PipelineService;
import com.jivejong.springfieldtalentpipeline.pipeline.PipelineStage;
import java.time.Instant;
import java.util.NoSuchElementException;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.test.util.ReflectionTestUtils;

class OfferServiceTest {

    private static final UUID APPLICATION_ID = UUID.randomUUID();
    private static final UUID CANDIDATE_ID = UUID.randomUUID();
    private static final UUID REQUISITION_ID = UUID.randomUUID();

    private OfferDecisionRepository decisions;
    private JobApplicationRepository applications;
    private CandidateRepository candidates;
    private OccupationMatcher matcher;
    private PipelineService pipeline;
    private OfferService service;

    @BeforeEach
    void setUp() {
        decisions = mock(OfferDecisionRepository.class);
        applications = mock(JobApplicationRepository.class);
        candidates = mock(CandidateRepository.class);
        matcher = mock(OccupationMatcher.class);
        pipeline = mock(PipelineService.class);

        when(decisions.save(any())).thenAnswer(invocation -> invocation.getArgument(0));

        Candidate moe = new Candidate(16, "Moe Szyslak");
        moe.setOccupation("Bartender and Owner of Moe's Tavern");
        when(candidates.findById(CANDIDATE_ID)).thenReturn(Optional.of(moe));

        OccupationWage bartenderWage =
                new OccupationWage("35-3011", "Bartenders", 20110, 26000, 33000, 48000, 73770);
        when(matcher.match("Bartender and Owner of Moe's Tavern"))
                .thenReturn(new OccupationMatcher.Match(bartenderWage, 0.013, false));

        when(pipeline.transition(eq(APPLICATION_ID), any(), any()))
                .thenAnswer(invocation -> {
                    JobApplication moved =
                            new JobApplication(CANDIDATE_ID, REQUISITION_ID, Instant.now());
                    ReflectionTestUtils.setField(moved, "currentStage", invocation.getArgument(1));
                    return moved;
                });

        service = new OfferService(decisions, applications, candidates, matcher, pipeline);
    }

    private JobApplication applicationAt(PipelineStage stage) {
        JobApplication application =
                new JobApplication(CANDIDATE_ID, REQUISITION_ID, Instant.now());
        ReflectionTestUtils.setField(application, "currentStage", stage);
        return application;
    }

    @Test
    void inRangeOfferIsAcceptedAndTransitionsToHired() {
        when(applications.findById(APPLICATION_ID)).thenReturn(Optional.of(applicationAt(PipelineStage.OFFER)));

        OfferService.OfferResult result = service.extendOffer(APPLICATION_ID, 45000);

        assertThat(result.decision().getDecision()).isEqualTo(OfferOutcome.ACCEPTED);
        assertThat(result.decision().getMatchedSocCode()).isEqualTo("35-3011");
        assertThat(result.decision().getDecisionRationale())
                .isEqualTo("Offer of $45,000 falls within the typical national range for Bartenders ($20,110–$73,770). Accepted.");
        assertThat(result.application().getCurrentStage()).isEqualTo(PipelineStage.HIRED);
        assertThat(result.fellBack()).isFalse();
        verify(pipeline).transition(APPLICATION_ID, PipelineStage.HIRED, "Offer of $45,000 accepted");
    }

    @Test
    void belowRangeOfferIsDeclinedAndTransitionsToWithdrawn() {
        when(applications.findById(APPLICATION_ID)).thenReturn(Optional.of(applicationAt(PipelineStage.OFFER)));

        OfferService.OfferResult result = service.extendOffer(APPLICATION_ID, 15000);

        assertThat(result.decision().getDecision()).isEqualTo(OfferOutcome.DECLINED);
        assertThat(result.decision().getDecisionRationale())
                .contains("below the typical national range for Bartenders");
        assertThat(result.application().getCurrentStage()).isEqualTo(PipelineStage.WITHDRAWN);
        verify(pipeline).transition(APPLICATION_ID, PipelineStage.WITHDRAWN, "Offer of $15,000 declined");
    }

    @Test
    void aboveRangeOfferIsDeclinedAndTransitionsToWithdrawn() {
        when(applications.findById(APPLICATION_ID)).thenReturn(Optional.of(applicationAt(PipelineStage.OFFER)));

        OfferService.OfferResult result = service.extendOffer(APPLICATION_ID, 90000);

        assertThat(result.decision().getDecision()).isEqualTo(OfferOutcome.DECLINED);
        assertThat(result.decision().getDecisionRationale())
                .contains("above the typical national range for Bartenders");
        assertThat(result.application().getCurrentStage()).isEqualTo(PipelineStage.WITHDRAWN);
    }

    @Test
    void aggregateFallbackUsesAllOccupationsScopeInRationale() {
        when(applications.findById(APPLICATION_ID)).thenReturn(Optional.of(applicationAt(PipelineStage.OFFER)));
        Candidate marge = new Candidate(2, "Marge Simpson");
        marge.setOccupation("Unemployed");
        when(candidates.findById(CANDIDATE_ID)).thenReturn(Optional.of(marge));
        OccupationWage aggregate =
                new OccupationWage("00-0000", "All Occupations", 31200, 37590, 50980, 80520, 128560);
        when(matcher.match("Unemployed")).thenReturn(new OccupationMatcher.Match(aggregate, 0d, true));

        OfferService.OfferResult result = service.extendOffer(APPLICATION_ID, 60000);

        assertThat(result.fellBack()).isTrue();
        assertThat(result.decision().usedFallbackOccupation()).isTrue();
        assertThat(result.decision().getDecisionRationale())
                .contains("the typical national range across all occupations ($31,200–$128,560)");
    }

    @Test
    void nonPositiveOrNullOfferAmountIsRejected() {
        assertThatThrownBy(() -> service.extendOffer(APPLICATION_ID, null))
                .isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> service.extendOffer(APPLICATION_ID, 0))
                .isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> service.extendOffer(APPLICATION_ID, -500))
                .isInstanceOf(IllegalArgumentException.class);
        verify(decisions, never()).save(any());
    }

    @Test
    void unknownApplicationThrowsNotFound() {
        when(applications.findById(APPLICATION_ID)).thenReturn(Optional.empty());

        assertThatThrownBy(() -> service.extendOffer(APPLICATION_ID, 45000))
                .isInstanceOf(NoSuchElementException.class);
    }

    @Test
    void extendingOfferOutsideOfferStageThrowsInvalidTransitionWithClearMessage() {
        when(applications.findById(APPLICATION_ID))
                .thenReturn(Optional.of(applicationAt(PipelineStage.INTERVIEWING)));
        when(pipeline.allowedNextStages(APPLICATION_ID))
                .thenReturn(Set.of(PipelineStage.OFFER, PipelineStage.REJECTED, PipelineStage.WITHDRAWN));

        assertThatThrownBy(() -> service.extendOffer(APPLICATION_ID, 45000))
                .isInstanceOf(InvalidTransitionException.class)
                .hasMessageContaining("must be at OFFER")
                .satisfies(ex -> {
                    InvalidTransitionException ite = (InvalidTransitionException) ex;
                    assertThat(ite.getCurrentStage()).isEqualTo(PipelineStage.INTERVIEWING);
                    assertThat(ite.getRequestedStage()).isEqualTo(PipelineStage.OFFER);
                    assertThat(ite.getAllowedStages())
                            .containsExactlyInAnyOrder(
                                    PipelineStage.OFFER, PipelineStage.REJECTED, PipelineStage.WITHDRAWN);
                });
        verify(decisions, never()).save(any());
    }
}

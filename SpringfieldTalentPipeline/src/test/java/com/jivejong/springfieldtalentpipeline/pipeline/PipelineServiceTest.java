package com.jivejong.springfieldtalentpipeline.pipeline;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.jivejong.springfieldtalentpipeline.candidate.Candidate;
import com.jivejong.springfieldtalentpipeline.candidate.CandidateRepository;
import com.jivejong.springfieldtalentpipeline.requisition.Requisition;
import com.jivejong.springfieldtalentpipeline.requisition.RequisitionRepository;
import com.jivejong.springfieldtalentpipeline.requisition.RequisitionStatus;
import java.time.Instant;
import java.time.LocalDate;
import java.util.List;
import java.util.NoSuchElementException;
import java.util.Optional;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.statemachine.config.StateMachineFactory;
import org.springframework.test.util.ReflectionTestUtils;

/** Uses the real Spring Statemachine config with mocked repositories; no database required. */
@SpringBootTest(classes = PipelineStateMachineConfig.class)
class PipelineServiceTest {

    private static final UUID CANDIDATE_ID = UUID.randomUUID();
    private static final UUID REQUISITION_ID = UUID.randomUUID();
    private static final UUID APPLICATION_ID = UUID.randomUUID();

    @Autowired
    private StateMachineFactory<PipelineStage, PipelineEvent> stateMachineFactory;

    private JobApplicationRepository applications;
    private StageTransitionRepository transitions;
    private CandidateRepository candidates;
    private RequisitionRepository requisitions;
    private PipelineService service;

    @BeforeEach
    void setUp() {
        applications = mock(JobApplicationRepository.class);
        transitions = mock(StageTransitionRepository.class);
        candidates = mock(CandidateRepository.class);
        requisitions = mock(RequisitionRepository.class);

        when(candidates.existsById(CANDIDATE_ID)).thenReturn(true);
        when(requisitions.findById(REQUISITION_ID)).thenReturn(Optional.of(openRequisition()));
        when(applications.save(any())).thenAnswer(invocation -> {
            JobApplication app = invocation.getArgument(0);
            if (app.getId() == null) {
                ReflectionTestUtils.setField(app, "id", APPLICATION_ID);
            }
            return app;
        });
        when(transitions.save(any())).thenAnswer(invocation -> invocation.getArgument(0));

        service = new PipelineService(
                stateMachineFactory, applications, transitions, candidates, requisitions);
    }

    private static Requisition openRequisition() {
        return new Requisition(
                "Bartender",
                "Food & Beverage",
                "bartender tavern",
                "Marge Simpson",
                LocalDate.now(),
                Instant.now());
    }

    private static JobApplication applicationAt(PipelineStage stage) {
        JobApplication application =
                new JobApplication(CANDIDATE_ID, REQUISITION_ID, Instant.now());
        ReflectionTestUtils.setField(application, "id", APPLICATION_ID);
        ReflectionTestUtils.setField(application, "currentStage", stage);
        return application;
    }

    @Test
    void createsApplicationOnOpenRequisitionAndSeedsInitialTransition() {
        when(applications.findByCandidateIdAndRequisitionId(CANDIDATE_ID, REQUISITION_ID))
                .thenReturn(List.of());

        JobApplication created = service.createApplication(CANDIDATE_ID, REQUISITION_ID);

        assertThat(created.getCurrentStage()).isEqualTo(PipelineStage.SOURCED);
        verify(transitions).save(any(StageTransition.class));
    }

    @Test
    void rejectsApplicationForFilledOrCancelledRequisition() {
        Requisition filled = openRequisition();
        filled.setStatus(RequisitionStatus.FILLED);
        when(requisitions.findById(REQUISITION_ID)).thenReturn(Optional.of(filled));

        assertThatThrownBy(() -> service.createApplication(CANDIDATE_ID, REQUISITION_ID))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("FILLED");

        Requisition cancelled = openRequisition();
        cancelled.setStatus(RequisitionStatus.CANCELLED);
        when(requisitions.findById(REQUISITION_ID)).thenReturn(Optional.of(cancelled));

        assertThatThrownBy(() -> service.createApplication(CANDIDATE_ID, REQUISITION_ID))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("CANCELLED");
    }

    @Test
    void duplicateActiveOrHiredApplicationIsBlockedWithConflict() {
        when(applications.findByCandidateIdAndRequisitionId(CANDIDATE_ID, REQUISITION_ID))
                .thenReturn(List.of(applicationAt(PipelineStage.SCREENING)));
        assertThatThrownBy(() -> service.createApplication(CANDIDATE_ID, REQUISITION_ID))
                .isInstanceOf(DuplicateApplicationException.class);

        when(applications.findByCandidateIdAndRequisitionId(CANDIDATE_ID, REQUISITION_ID))
                .thenReturn(List.of(applicationAt(PipelineStage.HIRED)));
        assertThatThrownBy(() -> service.createApplication(CANDIDATE_ID, REQUISITION_ID))
                .isInstanceOf(DuplicateApplicationException.class);
    }

    @Test
    void allowsReapplicationAfterRejectedOrWithdrawn() {
        when(applications.findByCandidateIdAndRequisitionId(CANDIDATE_ID, REQUISITION_ID))
                .thenReturn(List.of(
                        applicationAt(PipelineStage.REJECTED),
                        applicationAt(PipelineStage.WITHDRAWN)));

        JobApplication created = service.createApplication(CANDIDATE_ID, REQUISITION_ID);

        assertThat(created.getCurrentStage()).isEqualTo(PipelineStage.SOURCED);
    }

    @Test
    void validTransitionUpdatesStageAndRecordsAuditRow() {
        when(applications.findById(APPLICATION_ID))
                .thenReturn(Optional.of(applicationAt(PipelineStage.SOURCED)));

        JobApplication updated =
                service.transition(APPLICATION_ID, PipelineStage.SCREENING, "Phone screen");

        assertThat(updated.getCurrentStage()).isEqualTo(PipelineStage.SCREENING);
        verify(transitions).save(any(StageTransition.class));
    }

    @Test
    void skippedOrTerminalTransitionThrowsInvalidTransitionWithoutWritingAuditRow() {
        when(applications.findById(APPLICATION_ID))
                .thenReturn(Optional.of(applicationAt(PipelineStage.SOURCED)));

        assertThatThrownBy(() -> service.transition(APPLICATION_ID, PipelineStage.OFFER, null))
                .isInstanceOf(InvalidTransitionException.class)
                .satisfies(ex -> assertThat(((InvalidTransitionException) ex).getAllowedStages())
                        .containsExactlyInAnyOrder(
                                PipelineStage.SCREENING,
                                PipelineStage.REJECTED,
                                PipelineStage.WITHDRAWN));

        when(applications.findById(APPLICATION_ID))
                .thenReturn(Optional.of(applicationAt(PipelineStage.HIRED)));
        assertThatThrownBy(() -> service.transition(APPLICATION_ID, PipelineStage.REJECTED, null))
                .isInstanceOf(InvalidTransitionException.class)
                .satisfies(ex -> assertThat(((InvalidTransitionException) ex).getAllowedStages())
                        .isEmpty());

        verify(transitions, never()).save(any());
    }

    @Test
    void hiringMarksTheRequisitionFilled() {
        when(applications.findById(APPLICATION_ID))
                .thenReturn(Optional.of(applicationAt(PipelineStage.OFFER)));

        service.transition(APPLICATION_ID, PipelineStage.HIRED, null);

        assertThat(requisitions.findById(REQUISITION_ID).orElseThrow().getStatus())
                .isEqualTo(RequisitionStatus.FILLED);
    }

    @Test
    void rejectingLeavesTheRequisitionOpen() {
        when(applications.findById(APPLICATION_ID))
                .thenReturn(Optional.of(applicationAt(PipelineStage.SCREENING)));

        service.transition(APPLICATION_ID, PipelineStage.REJECTED, null);

        assertThat(requisitions.findById(REQUISITION_ID).orElseThrow().getStatus())
                .isEqualTo(RequisitionStatus.OPEN);
    }

    @Test
    void hiredNamesAreGroupedByRequisition() {
        Candidate moe = mock(Candidate.class);
        when(moe.getId()).thenReturn(CANDIDATE_ID);
        when(moe.getName()).thenReturn("Moe Szyslak");
        when(applications.findByRequisitionIdInAndCurrentStage(
                        List.of(REQUISITION_ID), PipelineStage.HIRED))
                .thenReturn(List.of(applicationAt(PipelineStage.HIRED)));
        when(candidates.findAllById(List.of(CANDIDATE_ID))).thenReturn(List.of(moe));

        assertThat(service.hiredNames(List.of(REQUISITION_ID)))
                .containsOnlyKeys(REQUISITION_ID)
                .containsEntry(REQUISITION_ID, List.of("Moe Szyslak"));
    }

    @Test
    void historyForUnknownApplicationThrowsNotFound() {
        when(applications.existsById(APPLICATION_ID)).thenReturn(false);

        assertThatThrownBy(() -> service.history(APPLICATION_ID))
                .isInstanceOf(NoSuchElementException.class);
    }

    @Test
    void anUnknownCandidateOrRequisitionIsNotFound() {
        assertThatThrownBy(() -> service.createApplication(UUID.randomUUID(), REQUISITION_ID))
                .isInstanceOf(NoSuchElementException.class);
        assertThatThrownBy(() -> service.createApplication(CANDIDATE_ID, UUID.randomUUID()))
                .isInstanceOf(NoSuchElementException.class);
        verify(applications, never()).save(any());
    }

    @Test
    void theFirstAuditRowHasNoFromStage() {
        service.createApplication(CANDIDATE_ID, REQUISITION_ID);

        ArgumentCaptor<StageTransition> row = ArgumentCaptor.forClass(StageTransition.class);
        verify(transitions).save(row.capture());
        assertThat(row.getValue().getFromStage()).isNull();
        assertThat(row.getValue().getToStage()).isEqualTo(PipelineStage.SOURCED);
    }

    @Test
    void transitioningAnUnknownApplicationIsNotFound() {
        assertThatThrownBy(() -> service.transition(UUID.randomUUID(), PipelineStage.SCREENING, null))
                .isInstanceOf(NoSuchElementException.class);
    }

    @Test
    void applicantsCarryTheNameOfWhoApplied() {
        Candidate moe = mock(Candidate.class);
        when(moe.getId()).thenReturn(CANDIDATE_ID);
        when(moe.getName()).thenReturn("Moe Szyslak");
        when(requisitions.existsById(REQUISITION_ID)).thenReturn(true);
        when(applications.findByRequisitionIdOrderByCreatedAtDesc(REQUISITION_ID))
                .thenReturn(List.of(applicationAt(PipelineStage.SCREENING)));
        when(candidates.findAllById(List.of(CANDIDATE_ID))).thenReturn(List.of(moe));

        assertThat(service.applicants(REQUISITION_ID))
                .singleElement()
                .satisfies(applicant -> {
                    assertThat(applicant.candidateName()).isEqualTo("Moe Szyslak");
                    assertThat(applicant.application().getCurrentStage())
                            .isEqualTo(PipelineStage.SCREENING);
                });
    }

    @Test
    void applicantsOfAnUnknownRequisitionAreNotFound() {
        assertThatThrownBy(() -> service.applicants(UUID.randomUUID()))
                .isInstanceOf(NoSuchElementException.class);
    }
}

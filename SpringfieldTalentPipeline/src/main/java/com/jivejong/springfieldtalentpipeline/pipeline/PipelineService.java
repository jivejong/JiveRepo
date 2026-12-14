package com.jivejong.springfieldtalentpipeline.pipeline;

import com.jivejong.springfieldtalentpipeline.candidate.Candidate;
import com.jivejong.springfieldtalentpipeline.candidate.CandidateRepository;
import com.jivejong.springfieldtalentpipeline.requisition.Requisition;
import com.jivejong.springfieldtalentpipeline.requisition.RequisitionRepository;
import com.jivejong.springfieldtalentpipeline.requisition.RequisitionStatus;
import java.time.Instant;
import java.util.Collection;
import java.util.List;
import java.util.Map;
import java.util.NoSuchElementException;
import java.util.Set;
import java.util.UUID;
import java.util.stream.Collectors;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.messaging.support.MessageBuilder;
import org.springframework.statemachine.StateMachine;
import org.springframework.statemachine.StateMachineEventResult;
import org.springframework.statemachine.config.StateMachineFactory;
import org.springframework.statemachine.support.DefaultStateMachineContext;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import reactor.core.publisher.Mono;

/** Application creation and stage movement. The state machine is the only authority on moves. */
@Service
public class PipelineService {

    private static final Logger log = LoggerFactory.getLogger(PipelineService.class);

    private final StateMachineFactory<PipelineStage, PipelineEvent> stateMachineFactory;
    private final JobApplicationRepository applications;
    private final StageTransitionRepository transitions;
    private final CandidateRepository candidates;
    private final RequisitionRepository requisitions;

    public PipelineService(
            StateMachineFactory<PipelineStage, PipelineEvent> stateMachineFactory,
            JobApplicationRepository applications,
            StageTransitionRepository transitions,
            CandidateRepository candidates,
            RequisitionRepository requisitions) {
        this.stateMachineFactory = stateMachineFactory;
        this.applications = applications;
        this.transitions = transitions;
        this.candidates = candidates;
        this.requisitions = requisitions;
    }

    @Transactional
    public JobApplication createApplication(UUID candidateId, UUID requisitionId) {
        if (!candidates.existsById(candidateId)) {
            throw new NoSuchElementException("No candidate " + candidateId);
        }
        Requisition requisition = requisitions
                .findById(requisitionId)
                .orElseThrow(() -> new NoSuchElementException("No requisition " + requisitionId));
        if (requisition.getStatus() != RequisitionStatus.OPEN) {
            throw new IllegalArgumentException(
                    "Requisition %s is %s and not accepting applications"
                            .formatted(requisitionId, requisition.getStatus()));
        }
        applications.findByCandidateIdAndRequisitionId(candidateId, requisitionId).stream()
                .filter(existing -> existing.getCurrentStage().blocksReapplication())
                .findFirst()
                .ifPresent(existing -> {
                    throw new DuplicateApplicationException(
                            existing.getId(), existing.getCurrentStage());
                });

        Instant now = Instant.now();
        JobApplication application =
                applications.save(new JobApplication(candidateId, requisitionId, now));
        // Seed the audit log so the trail starts where the application did, with a null fromStage.
        transitions.save(new StageTransition(
                application.getId(), null, PipelineStage.SOURCED, now, "Application created"));
        return application;
    }

    /**
     * Moves an application to {@code requestedStage}.
     *
     * @throws InvalidTransitionException if the machine does not allow the move (surfaces as 409)
     */
    @Transactional
    public JobApplication transition(UUID applicationId, PipelineStage requestedStage, String note) {
        JobApplication application = JobApplicationRepository.requireById(applications, applicationId);
        PipelineStage current = application.getCurrentStage();

        StateMachine<PipelineStage, PipelineEvent> machine = machineAt(current);
        try {
            Map<PipelineStage, PipelineEvent> allowed =
                    PipelineTransitionRules.allowedFrom(machine, current);

            PipelineEvent event = requireEvent(allowed, current, requestedStage);
            StateMachineEventResult.ResultType result = send(machine, event);
            PipelineStage landed = machine.getState().getId();
            if (result != StateMachineEventResult.ResultType.ACCEPTED || landed != requestedStage) {
                log.warn(
                        "State machine refused {} -> {} on application {} (result={}, landed={})",
                        current,
                        requestedStage,
                        applicationId,
                        result,
                        landed);
                throw new InvalidTransitionException(
                        current, requestedStage, Set.copyOf(allowed.keySet()));
            }

            recordMove(application, landed, note);
            if (landed == PipelineStage.HIRED) {
                markFilled(application.getRequisitionId());
            }
            return application;
        } finally {
            machine.stopReactively().block();
        }
    }

    /**
     * The event that reaches {@code requested}. Refusing here covers both terminal stages (nothing
     * allowed) and skipping ahead, e.g. Sourced -> Offer: ADVANCE would be accepted but would land
     * on Screening, which is not what was asked for. Consulting the machine's own transition table
     * first means we never perform a move the caller did not request.
     */
    private static PipelineEvent requireEvent(
            Map<PipelineStage, PipelineEvent> allowed,
            PipelineStage current,
            PipelineStage requested) {
        PipelineEvent event = allowed.get(requested);
        if (event == null) {
            throw new InvalidTransitionException(current, requested, Set.copyOf(allowed.keySet()));
        }
        return event;
    }

    /** Saves the new stage and its audit row. */
    private void recordMove(JobApplication application, PipelineStage landed, String note) {
        PipelineStage from = application.getCurrentStage();
        Instant now = Instant.now();
        application.moveTo(landed, now);
        applications.save(application);
        transitions.save(new StageTransition(application.getId(), from, landed, now, note));
    }

    /** A hire fills the opening, so it stops accepting applications. */
    private void markFilled(UUID requisitionId) {
        requisitions.findById(requisitionId).ifPresent(requisition -> {
            requisition.setStatus(RequisitionStatus.FILLED);
            requisitions.save(requisition);
        });
    }

    /** Stages currently reachable, straight from the machine's configuration. */
    @Transactional(readOnly = true)
    public Set<PipelineStage> allowedNextStages(UUID applicationId) {
        JobApplication application = JobApplicationRepository.requireById(applications, applicationId);
        StateMachine<PipelineStage, PipelineEvent> machine = machineAt(application.getCurrentStage());
        try {
            return Set.copyOf(
                    PipelineTransitionRules.allowedFrom(machine, application.getCurrentStage()).keySet());
        } finally {
            machine.stopReactively().block();
        }
    }

    @Transactional(readOnly = true)
    public JobApplication get(UUID applicationId) {
        return JobApplicationRepository.requireById(applications, applicationId);
    }

    @Transactional(readOnly = true)
    public List<StageTransition> history(UUID applicationId) {
        JobApplicationRepository.requireExists(applications, applicationId);
        return transitions.findByApplicationIdOrderByTransitionedAtAsc(applicationId);
    }

    /** Names of the people hired into each of these requisitions; one with no hire is absent. */
    @Transactional(readOnly = true)
    public Map<UUID, List<String>> hiredNames(Collection<UUID> requisitionIds) {
        List<JobApplication> hires = applications.findByRequisitionIdInAndCurrentStage(
                requisitionIds, PipelineStage.HIRED);
        Map<UUID, String> names = candidateNames(hires);
        return hires.stream()
                .collect(Collectors.groupingBy(
                        JobApplication::getRequisitionId,
                        Collectors.mapping(
                                hire -> names.get(hire.getCandidateId()), Collectors.toList())));
    }

    /** An application with the name of the person who made it. */
    public record Applicant(JobApplication application, String candidateName) {}

    /** Everyone who has applied to a requisition, newest first; an unknown requisition is a 404. */
    @Transactional(readOnly = true)
    public List<Applicant> applicants(UUID requisitionId) {
        if (!requisitions.existsById(requisitionId)) {
            throw new NoSuchElementException("No requisition " + requisitionId);
        }
        List<JobApplication> found =
                applications.findByRequisitionIdOrderByCreatedAtDesc(requisitionId);
        Map<UUID, String> names = candidateNames(found);
        return found.stream()
                .map(application ->
                        new Applicant(application, names.get(application.getCandidateId())))
                .toList();
    }

    private Map<UUID, String> candidateNames(List<JobApplication> of) {
        return candidates
                .findAllById(of.stream().map(JobApplication::getCandidateId).toList())
                .stream()
                .collect(Collectors.toMap(Candidate::getId, Candidate::getName));
    }

    /** A machine rehydrated to an application's stored stage. */
    private StateMachine<PipelineStage, PipelineEvent> machineAt(PipelineStage stage) {
        StateMachine<PipelineStage, PipelineEvent> machine = stateMachineFactory.getStateMachine();
        machine.stopReactively().block();
        machine.getStateMachineAccessor()
                .doWithAllRegions(access -> access.resetStateMachineReactively(
                                new DefaultStateMachineContext<PipelineStage, PipelineEvent>(
                                        stage, null, null, null))
                        .block());
        machine.startReactively().block();
        return machine;
    }

    private static StateMachineEventResult.ResultType send(
            StateMachine<PipelineStage, PipelineEvent> machine, PipelineEvent event) {
        List<StateMachineEventResult<PipelineStage, PipelineEvent>> results = machine
                .sendEventCollect(Mono.just(MessageBuilder.withPayload(event).build()))
                .block();
        if (results == null || results.isEmpty()) {
            return StateMachineEventResult.ResultType.DENIED;
        }
        return results.get(0).getResultType();
    }
}

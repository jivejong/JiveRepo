package com.jivejong.springfieldtalentpipeline.offer;

import com.jivejong.springfieldtalentpipeline.candidate.Candidate;
import com.jivejong.springfieldtalentpipeline.candidate.CandidateRepository;
import com.jivejong.springfieldtalentpipeline.pipeline.InvalidTransitionException;
import com.jivejong.springfieldtalentpipeline.pipeline.JobApplication;
import com.jivejong.springfieldtalentpipeline.pipeline.JobApplicationRepository;
import com.jivejong.springfieldtalentpipeline.pipeline.PipelineService;
import com.jivejong.springfieldtalentpipeline.pipeline.PipelineStage;
import java.text.NumberFormat;
import java.time.Instant;
import java.util.Locale;
import java.util.NoSuchElementException;
import java.util.Optional;
import java.util.UUID;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/**
 * Extending an offer and recording what the candidate did with it.
 *
 * <p>The accept/decline call is arithmetic against reference wage data - inside the published
 * 10th-90th percentile band for the matched occupation is an acceptance, outside it is a decline.
 * No model is involved, so the same offer always produces the same answer and the stored rationale
 * is a statement of fact rather than a generated opinion.
 *
 * <p>A decline moves the application to {@code WITHDRAWN}, not {@code REJECTED}: the candidate
 * walked away, the employer did not turn them down, and conflating the two would misreport why the
 * pipeline ended. Both are terminal, so an offer is one-shot - there is no second attempt on the
 * same application, which is also how a real offer works.
 *
 * <p>This is a wrapper around {@link PipelineService#transition}, never a bypass. The state machine
 * stays the only thing that decides whether a move is legal; if it refuses, that refusal surfaces
 * unchanged.
 */
@Service
public class OfferService {

    private final OfferDecisionRepository decisions;
    private final JobApplicationRepository applications;
    private final CandidateRepository candidates;
    private final OccupationMatcher matcher;
    private final PipelineService pipeline;

    public OfferService(
            OfferDecisionRepository decisions,
            JobApplicationRepository applications,
            CandidateRepository candidates,
            OccupationMatcher matcher,
            PipelineService pipeline) {
        this.decisions = decisions;
        this.applications = applications;
        this.candidates = candidates;
        this.matcher = matcher;
        this.pipeline = pipeline;
    }

    public record OfferResult(OfferDecision decision, JobApplication application) {}

    @Transactional
    public OfferResult extendOffer(UUID applicationId, Integer offerAmount) {
        if (offerAmount == null || offerAmount <= 0) {
            throw new IllegalArgumentException("offerAmount must be a positive annual salary");
        }

        JobApplication application = applicationAtOffer(applicationId);
        OfferDecision decision = decisions.save(
                decide(applicationId, application.getCandidateId(), offerAmount));
        return new OfferResult(decision, closeApplication(decision));
    }

    private JobApplication applicationAtOffer(UUID applicationId) {
        JobApplication application = applications
                .findById(applicationId)
                .orElseThrow(() -> new NoSuchElementException("No application " + applicationId));

        // An offer only means anything at OFFER. Refusing here mirrors the transition endpoint's own
        // 409 rather than inventing a second way to describe an illegal move.
        if (application.getCurrentStage() != PipelineStage.OFFER) {
            throw new InvalidTransitionException(
                    "Cannot extend an offer while application is in stage %s; application must be at OFFER"
                            .formatted(application.getCurrentStage()),
                    application.getCurrentStage(),
                    PipelineStage.OFFER,
                    pipeline.allowedNextStages(applicationId));
        }
        return application;
    }

    private OfferDecision decide(UUID applicationId, UUID candidateId, int offerAmount) {
        Candidate candidate = candidates
                .findById(candidateId)
                .orElseThrow(() -> new NoSuchElementException("No candidate " + candidateId));

        OccupationMatcher.Match match = matcher.match(candidate.getOccupation());
        OccupationWage wage = match.wage();
        int low = wage.getPct10();
        int high = wage.getPct90();
        boolean within = offerAmount >= low && offerAmount <= high;

        return new OfferDecision(
                applicationId,
                offerAmount,
                wage.getSocCode(),
                wage.getOccTitle(),
                low,
                high,
                within ? OfferOutcome.ACCEPTED : OfferOutcome.DECLINED,
                rationale(offerAmount, wage, low, high, within, match.fellBack()),
                Instant.now());
    }

    /** Moves the application to the terminal stage the decision calls for. */
    private JobApplication closeApplication(OfferDecision decision) {
        boolean accepted = decision.getDecision() == OfferOutcome.ACCEPTED;
        String amount = formatCurrency(decision.getOfferAmount());
        return pipeline.transition(
                decision.getApplicationId(),
                accepted ? PipelineStage.HIRED : PipelineStage.WITHDRAWN,
                accepted
                        ? "Offer of %s accepted".formatted(amount)
                        : "Offer of %s declined".formatted(amount));
    }

    @Transactional(readOnly = true)
    public Optional<OfferDecision> findForApplication(UUID applicationId) {
        return decisions.findByApplicationId(applicationId);
    }

    private static String formatCurrency(int amount) {
        NumberFormat money = NumberFormat.getCurrencyInstance(Locale.US);
        money.setMaximumFractionDigits(0);
        return money.format(amount);
    }

    /**
     * Templated, deliberately. This sentence is the audit trail for a decision that has already been
     * made arithmetically; generating it would make the record depend on a model.
     */
    private static String rationale(
            int offerAmount, OccupationWage wage, int low, int high, boolean within, boolean fellBack) {
        String scope = fellBack
                ? "the typical national range across all occupations"
                : "the typical national range for %s".formatted(wage.getOccTitle());
        String band = "%s–%s".formatted(formatCurrency(low), formatCurrency(high));

        if (within) {
            return "Offer of %s falls within %s (%s). Accepted."
                    .formatted(formatCurrency(offerAmount), scope, band);
        }
        String direction = offerAmount < low ? "below" : "above";
        return "Offer of %s falls %s %s (%s). Declined."
                .formatted(formatCurrency(offerAmount), direction, scope, band);
    }
}

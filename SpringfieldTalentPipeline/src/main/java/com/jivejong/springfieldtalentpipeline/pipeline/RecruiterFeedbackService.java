package com.jivejong.springfieldtalentpipeline.pipeline;

import com.jivejong.springfieldtalentpipeline.ai.MockInterviewSession;
import com.jivejong.springfieldtalentpipeline.ai.MockInterviewSessionRepository;
import java.time.Instant;
import java.util.List;
import java.util.NoSuchElementException;
import java.util.UUID;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class RecruiterFeedbackService {

    public static final int MIN_RATING = 1;
    public static final int MAX_RATING = 5;

    private final RecruiterFeedbackRepository feedback;
    private final JobApplicationRepository applications;
    private final MockInterviewSessionRepository sessions;

    public RecruiterFeedbackService(
            RecruiterFeedbackRepository feedback,
            JobApplicationRepository applications,
            MockInterviewSessionRepository sessions) {
        this.feedback = feedback;
        this.applications = applications;
        this.sessions = sessions;
    }

    @Transactional
    public RecruiterFeedback record(
            UUID applicationId, UUID sessionId, Integer rating, String comments) {
        if (!applications.existsById(applicationId)) {
            throw new NoSuchElementException("No application " + applicationId);
        }
        if (sessionId != null) {
            MockInterviewSession session = sessions
                    .findById(sessionId)
                    .orElseThrow(() -> new NoSuchElementException("No mock interview " + sessionId));
            if (!applicationId.equals(session.getApplicationId())) {
                throw new IllegalArgumentException(
                        "Mock interview session %s does not belong to application %s"
                                .formatted(sessionId, applicationId));
            }
        }
        if (rating == null || rating < MIN_RATING || rating > MAX_RATING) {
            throw new IllegalArgumentException(
                    "rating is required and must be between %d and %d".formatted(MIN_RATING, MAX_RATING));
        }
        return feedback.save(
                new RecruiterFeedback(applicationId, sessionId, rating, comments, Instant.now()));
    }

    @Transactional(readOnly = true)
    public List<RecruiterFeedback> listForApplication(UUID applicationId) {
        if (!applications.existsById(applicationId)) {
            throw new NoSuchElementException("No application " + applicationId);
        }
        return feedback.findByApplicationIdOrderByCreatedAtDesc(applicationId);
    }
}

package com.jivejong.springfieldtalentpipeline.pipeline;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import com.jivejong.springfieldtalentpipeline.ai.MockInterviewSession;
import com.jivejong.springfieldtalentpipeline.ai.MockInterviewSessionRepository;
import java.time.Instant;
import java.util.List;
import java.util.NoSuchElementException;
import java.util.Optional;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

class RecruiterFeedbackServiceTest {

    private static final UUID APPLICATION_ID = UUID.randomUUID();
    private static final UUID SESSION_ID = UUID.randomUUID();

    private RecruiterFeedbackRepository feedback;
    private MockInterviewSessionRepository sessions;
    private RecruiterFeedbackService service;

    @BeforeEach
    void setUp() {
        feedback = mock(RecruiterFeedbackRepository.class);
        JobApplicationRepository applications = mock(JobApplicationRepository.class);
        sessions = mock(MockInterviewSessionRepository.class);
        when(applications.existsById(APPLICATION_ID)).thenReturn(true);
        when(sessions.findById(SESSION_ID))
                .thenReturn(Optional.of(MockInterviewSession.generated(
                        APPLICATION_ID, "Solid.", 4, "gemini-3.1-flash-lite", Instant.now())));
        when(feedback.save(any())).thenAnswer(invocation -> invocation.getArgument(0));
        service = new RecruiterFeedbackService(feedback, applications, sessions);
    }

    @Test
    void recordsTheRecruitersOwnVerdictAgainstAnInterview() {
        RecruiterFeedback saved =
                service.record(APPLICATION_ID, SESSION_ID, 2, "Reads better than he interviews.");

        assertThat(saved.getApplicationId()).isEqualTo(APPLICATION_ID);
        assertThat(saved.getSessionId()).isEqualTo(SESSION_ID);
        assertThat(saved.getRating()).isEqualTo(2);
        assertThat(saved.getComments()).isEqualTo("Reads better than he interviews.");
        assertThat(saved.getCreatedAt()).isNotNull();
    }

    @Test
    void feedbackCanStandAloneWithoutAnInterview() {
        // sessionId is optional: a recruiter may have a view before any interview is generated.
        RecruiterFeedback saved = service.record(APPLICATION_ID, null, 4, "Worth a screen.");

        assertThat(saved.getSessionId()).isNull();
        assertThat(saved.getRating()).isEqualTo(4);
    }

    @ParameterizedTest
    @ValueSource(ints = {0, 6, -1, 100})
    void ratingsOutsideOneToFiveAreRejected(int rating) {
        assertThatThrownBy(() -> service.record(APPLICATION_ID, null, rating, null))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("rating");
    }

    @Test
    void ratingIsRequired() {
        assertThatThrownBy(() -> service.record(APPLICATION_ID, null, null, "no number"))
                .isInstanceOf(IllegalArgumentException.class);
    }

    @Test
    void feedbackForAnUnknownApplicationIsRejected() {
        assertThatThrownBy(() -> service.record(UUID.randomUUID(), null, 3, null))
                .isInstanceOf(NoSuchElementException.class);
    }

    @Test
    void unknownSessionIdIsRejected() {
        UUID missingSession = UUID.randomUUID();
        when(sessions.findById(missingSession)).thenReturn(Optional.empty());

        assertThatThrownBy(() -> service.record(APPLICATION_ID, missingSession, 3, "Missing"))
                .isInstanceOf(NoSuchElementException.class);
    }

    @Test
    void sessionBelongingToAnotherApplicationIsRejected() {
        UUID otherSession = UUID.randomUUID();
        when(sessions.findById(otherSession))
                .thenReturn(Optional.of(MockInterviewSession.generated(
                        UUID.randomUUID(), "Other.", 3, "gemini-3.1-flash-lite", Instant.now())));

        assertThatThrownBy(() -> service.record(APPLICATION_ID, otherSession, 3, "Wrong app"))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("does not belong");
    }

    @Test
    void listingFeedbackForUnknownApplicationIsRejected() {
        assertThatThrownBy(() -> service.listForApplication(UUID.randomUUID()))
                .isInstanceOf(NoSuchElementException.class);
    }

    @Test
    void listingFeedbackForKnownApplicationReturnsStoredEntries() {
        RecruiterFeedback entry =
                new RecruiterFeedback(APPLICATION_ID, SESSION_ID, 5, "Great.", Instant.now());
        when(feedback.findByApplicationIdOrderByCreatedAtDesc(APPLICATION_ID))
                .thenReturn(List.of(entry));

        assertThat(service.listForApplication(APPLICATION_ID)).containsExactly(entry);
    }
}

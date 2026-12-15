package com.jivejong.springfieldtalentpipeline;

import static org.assertj.core.api.Assertions.assertThat;

import com.jivejong.springfieldtalentpipeline.candidate.Candidate;
import com.jivejong.springfieldtalentpipeline.candidate.CandidateRepository;
import com.jivejong.springfieldtalentpipeline.candidate.CandidateSearchService;
import com.jivejong.springfieldtalentpipeline.pipeline.JobApplication;
import com.jivejong.springfieldtalentpipeline.pipeline.JobApplicationRepository;
import com.jivejong.springfieldtalentpipeline.pipeline.PipelineService;
import com.jivejong.springfieldtalentpipeline.pipeline.PipelineStage;
import com.jivejong.springfieldtalentpipeline.pipeline.StageTransition;
import com.jivejong.springfieldtalentpipeline.pipeline.StageTransitionRepository;
import com.jivejong.springfieldtalentpipeline.requisition.CandidateMatch;
import com.jivejong.springfieldtalentpipeline.requisition.Requisition;
import com.jivejong.springfieldtalentpipeline.requisition.RequisitionMatchingService;
import com.jivejong.springfieldtalentpipeline.requisition.RequisitionRepository;
import com.jivejong.springfieldtalentpipeline.requisition.RequisitionService;
import com.jivejong.springfieldtalentpipeline.requisition.RequisitionStatus;
import jakarta.persistence.EntityManager;
import java.time.Instant;
import java.time.LocalDate;
import java.util.UUID;
import javax.sql.DataSource;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.core.io.ClassPathResource;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.datasource.DataSourceUtils;
import org.springframework.jdbc.datasource.init.ResourceDatabasePopulator;
import org.springframework.test.util.ReflectionTestUtils;
import org.springframework.transaction.annotation.Transactional;

/**
 * Behaviour that lives in SQL, so a mocked repository cannot show it. Runs against the local
 * Postgres like {@link SpringfieldTalentPipelineApplicationTests}; every test rolls back.
 */
@SpringBootTest
@Transactional
class DatabaseBehaviourTest {

    @Autowired
    private CandidateRepository candidates;

    @Autowired
    private CandidateSearchService search;

    @Autowired
    private RequisitionRepository requisitions;

    @Autowired
    private RequisitionService requisitionService;

    @Autowired
    private RequisitionMatchingService matching;

    @Autowired
    private JobApplicationRepository applications;

    @Autowired
    private StageTransitionRepository transitions;

    @Autowired
    private PipelineService pipeline;

    @Autowired
    private JdbcTemplate jdbc;

    @Autowired
    private DataSource dataSource;

    @Autowired
    private EntityManager entities;

    /** Negative external ids cannot collide with anything synced from the API. */
    private Candidate candidate(int externalId, String name, String occupation) {
        Candidate candidate = new Candidate(externalId, name);
        candidate.setOccupation(occupation);
        candidate.setImportedAt(Instant.now());
        candidate.setLastSyncedAt(Instant.now());
        return candidates.saveAndFlush(candidate);
    }

    private Requisition requisition(String keywords, LocalDate opened) {
        return requisitions.saveAndFlush(
                new Requisition("Zzq", null, keywords, null, opened, Instant.now()));
    }

    @Test
    void candidatesComeBackSortedByName() {
        candidate(-1, "Zzqsort Beta", null);
        candidate(-2, "Zzqsort Alpha", null);

        assertThat(search.search("zzqsort"))
                .extracting(Candidate::getName)
                .containsExactly("Zzqsort Alpha", "Zzqsort Beta");
        assertThat(search.search(null))
                .extracting(Candidate::getName)
                .containsSubsequence("Zzqsort Alpha", "Zzqsort Beta");
    }

    @Test
    void searchTermsAreMatchedLiterally() {
        candidate(-1, "Zzq 100% literal", null);
        candidate(-2, "Zzq 100x literal", null);
        candidate(-3, "Zzq a_b", null);
        candidate(-4, "Zzq axb", null);

        assertThat(search.search("100% lit"))
                .extracting(Candidate::getName)
                .containsExactly("Zzq 100% literal");
        assertThat(search.search("zzq a_b"))
                .extracting(Candidate::getName)
                .containsExactly("Zzq a_b");
    }

    @Test
    void matchesAreOrderedByRankThenName() {
        candidate(-1, "Zzq Beta", "Zzqologist");
        candidate(-2, "Zzq Alpha", "Zzqologist");
        candidate(-3, "Zzq Zed", "Zzqologist vuvuzelist");
        UUID id = requisition("zzqologist vuvuzelist", LocalDate.now()).getId();

        assertThat(matching.findMatches(id, 10))
                .extracting(CandidateMatch::getName)
                .containsExactly("Zzq Zed", "Zzq Alpha", "Zzq Beta");
    }

    @Test
    void bothFullTextIndexesExist() {
        assertThat(jdbc.queryForList(
                        "select indexname from pg_indexes where indexname in "
                                + "('idx_candidate_occupation_fts', 'idx_occupation_wage_title_fts')",
                        String.class))
                .hasSize(2);
    }

    @Test
    void runningTheStartupScriptsAgainClosesHiredRequisitionsAndKeeps831WageRows() {
        Requisition hired = requisition("zzq", LocalDate.now());
        Requisition unhired = requisition("zzq", LocalDate.now());
        JobApplication application =
                new JobApplication(UUID.randomUUID(), hired.getId(), Instant.now());
        ReflectionTestUtils.setField(application, "currentStage", PipelineStage.HIRED);
        applications.saveAndFlush(application);

        runStartupScripts();

        String status = "select status from requisition where id = ?";
        assertThat(jdbc.queryForObject(status, String.class, hired.getId())).isEqualTo("FILLED");
        assertThat(jdbc.queryForObject(status, String.class, unhired.getId())).isEqualTo("OPEN");
        assertThat(jdbc.queryForObject("select count(*) from occupation_wage", Integer.class))
                .isEqualTo(831);
    }

    @Test
    void anApplicationWithNoVersionCanBeMovedOnceTheStartupScriptsHaveRun() {
        UUID id = applications
                .saveAndFlush(new JobApplication(UUID.randomUUID(), UUID.randomUUID(), Instant.now()))
                .getId();
        // What a row written before the version column existed looks like.
        jdbc.update("update job_application set version = null where id = ?", id);
        entities.clear();
        runStartupScripts();

        pipeline.transition(id, PipelineStage.REJECTED, null);
        entities.flush();

        assertThat(pipeline.get(id).getCurrentStage()).isEqualTo(PipelineStage.REJECTED);
    }

    @Test
    void openRequisitionsAreListedNewestFirst() {
        Requisition older = requisition("zzq", LocalDate.of(2999, 1, 1));
        Requisition newer = requisition("zzq", LocalDate.of(2999, 1, 2));
        Requisition cancelled = requisition("zzq", LocalDate.of(2999, 1, 3));
        cancelled.setStatus(RequisitionStatus.CANCELLED);
        requisitions.saveAndFlush(cancelled);

        assertThat(requisitionService.list(RequisitionStatus.OPEN))
                .extracting(Requisition::getId)
                .startsWith(newer.getId(), older.getId())
                .doesNotContain(cancelled.getId());
    }

    @Test
    void historyIsReturnedOldestFirst() {
        UUID id = applications
                .saveAndFlush(new JobApplication(UUID.randomUUID(), UUID.randomUUID(), Instant.now()))
                .getId();
        Instant start = Instant.parse("2026-01-01T00:00:00Z");
        // Written newest first, so insertion order cannot pass this by accident.
        transitions.saveAndFlush(new StageTransition(
                id, PipelineStage.SOURCED, PipelineStage.SCREENING, start.plusSeconds(60), "second"));
        transitions.saveAndFlush(
                new StageTransition(id, null, PipelineStage.SOURCED, start, "first"));

        assertThat(pipeline.history(id))
                .extracting(StageTransition::getNote)
                .containsExactly("first", "second");
    }

    @Test
    void applicantsAreListedNewestFirstAndOnlyForTheirRequisition() {
        UUID requisitionId = requisition("zzq", LocalDate.now()).getId();
        Instant start = Instant.parse("2026-01-01T00:00:00Z");
        // Written out of order, so insertion order cannot pass this by accident.
        UUID newer = applications
                .saveAndFlush(new JobApplication(
                        UUID.randomUUID(), requisitionId, start.plusSeconds(60)))
                .getId();
        UUID older = applications
                .saveAndFlush(new JobApplication(UUID.randomUUID(), requisitionId, start))
                .getId();
        applications.saveAndFlush(new JobApplication(
                UUID.randomUUID(), UUID.randomUUID(), start.plusSeconds(120)));

        assertThat(pipeline.applicants(requisitionId))
                .extracting(applicant -> applicant.application().getId())
                .containsExactly(newer, older);
    }

    /** Both startup scripts, on this test's connection, so the rollback covers them. */
    private void runStartupScripts() {
        new ResourceDatabasePopulator(
                        new ClassPathResource("data.sql"),
                        new ClassPathResource("db/occupation_wage_seed.sql"))
                .populate(DataSourceUtils.getConnection(dataSource));
    }
}

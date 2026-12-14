package com.jivejong.springfieldtalentpipeline;

import static org.assertj.core.api.Assertions.assertThat;

import com.jivejong.springfieldtalentpipeline.pipeline.JobApplication;
import com.jivejong.springfieldtalentpipeline.pipeline.JobApplicationRepository;
import com.jivejong.springfieldtalentpipeline.pipeline.PipelineService;
import com.jivejong.springfieldtalentpipeline.requisition.Requisition;
import com.jivejong.springfieldtalentpipeline.requisition.RequisitionRepository;
import java.time.Instant;
import java.time.LocalDate;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.transaction.annotation.Transactional;

/** The order of the list comes from the query, so it needs Postgres. Rolls back. */
@SpringBootTest
@Transactional
class ApplicantListingDatabaseTest {

    @Autowired
    private RequisitionRepository requisitions;

    @Autowired
    private JobApplicationRepository applications;

    @Autowired
    private PipelineService pipeline;

    @Test
    void applicantsAreListedNewestFirstAndOnlyForTheirRequisition() {
        UUID requisition = requisitions
                .saveAndFlush(new Requisition("Zzq", null, "zzq", null, LocalDate.now(), Instant.now()))
                .getId();
        Instant start = Instant.parse("2026-01-01T00:00:00Z");
        // Written out of order, so insertion order cannot pass this by accident.
        UUID newer = apply(requisition, start.plusSeconds(60));
        UUID older = apply(requisition, start);
        apply(UUID.randomUUID(), start.plusSeconds(120));

        assertThat(pipeline.applicants(requisition))
                .extracting(applicant -> applicant.application().getId())
                .containsExactly(newer, older);
    }

    private UUID apply(UUID requisition, Instant at) {
        return applications
                .saveAndFlush(new JobApplication(UUID.randomUUID(), requisition, at))
                .getId();
    }
}

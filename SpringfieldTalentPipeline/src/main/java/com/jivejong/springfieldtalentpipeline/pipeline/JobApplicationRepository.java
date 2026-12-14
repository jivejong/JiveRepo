package com.jivejong.springfieldtalentpipeline.pipeline;

import java.util.Collection;
import java.util.List;
import java.util.NoSuchElementException;
import java.util.UUID;
import org.springframework.data.jpa.repository.JpaRepository;

public interface JobApplicationRepository extends JpaRepository<JobApplication, UUID> {

    List<JobApplication> findByCandidateIdAndRequisitionId(UUID candidateId, UUID requisitionId);

    List<JobApplication> findByRequisitionIdOrderByCreatedAtDesc(UUID requisitionId);

    List<JobApplication> findByRequisitionIdInAndCurrentStage(
            Collection<UUID> requisitionIds, PipelineStage currentStage);

    /** The stored application; an unknown id throws, which the API reports as 404. */
    static JobApplication requireById(JobApplicationRepository applications, UUID id) {
        return applications.findById(id).orElseThrow(() -> unknownApplication(id));
    }

    /** As {@link #requireById}, for callers that do not need the row. */
    static void requireExists(JobApplicationRepository applications, UUID id) {
        if (!applications.existsById(id)) {
            throw unknownApplication(id);
        }
    }

    private static NoSuchElementException unknownApplication(UUID id) {
        return new NoSuchElementException("No application " + id);
    }
}

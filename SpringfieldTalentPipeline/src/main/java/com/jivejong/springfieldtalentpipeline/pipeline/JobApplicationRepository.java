package com.jivejong.springfieldtalentpipeline.pipeline;

import java.util.List;
import java.util.NoSuchElementException;
import java.util.UUID;
import org.springframework.data.jpa.repository.JpaRepository;

public interface JobApplicationRepository extends JpaRepository<JobApplication, UUID> {

    List<JobApplication> findByCandidateIdAndRequisitionId(UUID candidateId, UUID requisitionId);

    /** The stored application; an unknown id throws, which the API reports as 404. */
    static JobApplication requireById(JobApplicationRepository applications, UUID id) {
        return applications
                .findById(id)
                .orElseThrow(() -> new NoSuchElementException("No application " + id));
    }
}

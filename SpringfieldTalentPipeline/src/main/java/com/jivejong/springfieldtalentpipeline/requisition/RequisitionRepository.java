package com.jivejong.springfieldtalentpipeline.requisition;

import java.util.List;
import java.util.UUID;
import org.springframework.data.jpa.repository.JpaRepository;

public interface RequisitionRepository extends JpaRepository<Requisition, UUID> {

    /** Newest first; {@code keywordsUpdatedAt} separates requisitions opened on the same day. */
    List<Requisition> findByStatusOrderByOpenedDateDescKeywordsUpdatedAtDesc(RequisitionStatus status);
}

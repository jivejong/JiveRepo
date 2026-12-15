package com.jivejong.springfieldtalentpipeline.requisition;

import java.util.List;
import java.util.NoSuchElementException;
import java.util.UUID;
import org.springframework.data.jpa.repository.JpaRepository;

public interface RequisitionRepository extends JpaRepository<Requisition, UUID> {

    /** Newest first; {@code keywordsUpdatedAt} separates requisitions opened on the same day. */
    List<Requisition> findByStatusOrderByOpenedDateDescKeywordsUpdatedAtDesc(RequisitionStatus status);

    /** The stored requisition; an unknown id throws, which the API reports as 404. */
    static Requisition requireById(RequisitionRepository requisitions, UUID id) {
        return requisitions.findById(id).orElseThrow(() -> unknownRequisition(id));
    }

    /** As {@link #requireById}, for callers that do not need the row. */
    static void requireExists(RequisitionRepository requisitions, UUID id) {
        if (!requisitions.existsById(id)) {
            throw unknownRequisition(id);
        }
    }

    private static NoSuchElementException unknownRequisition(UUID id) {
        return new NoSuchElementException("No requisition " + id);
    }
}

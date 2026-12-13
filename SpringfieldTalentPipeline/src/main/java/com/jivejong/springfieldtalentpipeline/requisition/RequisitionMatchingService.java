package com.jivejong.springfieldtalentpipeline.requisition;

import java.util.List;
import java.util.NoSuchElementException;
import java.util.UUID;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class RequisitionMatchingService {

    public static final int MAX_RESULTS_CAP = 100;

    private final RequisitionRepository requisitions;
    private final CandidateMatchRepository matches;

    public RequisitionMatchingService(
            RequisitionRepository requisitions, CandidateMatchRepository matches) {
        this.requisitions = requisitions;
        this.matches = matches;
    }

    @Transactional(readOnly = true)
    public List<CandidateMatch> findMatches(UUID requisitionId, int maxResults) {
        Requisition requisition = requisitions
                .findById(requisitionId)
                .orElseThrow(() -> new NoSuchElementException("No requisition " + requisitionId));
        String keywords = requisition.getTargetKeywords();
        if (keywords == null || keywords.isBlank()) {
            return List.of();
        }
        int clampedLimit = Math.min(MAX_RESULTS_CAP, Math.max(1, maxResults));
        return matches.findMatches(keywords, clampedLimit);
    }
}

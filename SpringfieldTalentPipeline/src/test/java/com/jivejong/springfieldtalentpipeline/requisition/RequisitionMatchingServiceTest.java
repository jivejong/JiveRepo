package com.jivejong.springfieldtalentpipeline.requisition;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.anyInt;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.time.Instant;
import java.time.LocalDate;
import java.util.List;
import java.util.NoSuchElementException;
import java.util.Optional;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class RequisitionMatchingServiceTest {

    private static final UUID REQUISITION_ID = UUID.randomUUID();

    private RequisitionRepository requisitions;
    private CandidateMatchRepository matches;
    private RequisitionMatchingService service;

    @BeforeEach
    void setUp() {
        requisitions = mock(RequisitionRepository.class);
        matches = mock(CandidateMatchRepository.class);
        service = new RequisitionMatchingService(requisitions, matches);
    }

    private static Requisition requisitionWithKeywords(String keywords) {
        return new Requisition(
                "Bartender",
                "Food & Beverage",
                keywords,
                "Marge Simpson",
                LocalDate.now(),
                Instant.now());
    }

    @Test
    void clampsLimitBetweenOneAndMaxResultsCap() {
        when(requisitions.findById(REQUISITION_ID))
                .thenReturn(Optional.of(requisitionWithKeywords("bartender tavern")));
        when(matches.findMatches(anyString(), anyInt())).thenReturn(List.of());

        service.findMatches(REQUISITION_ID, 0);
        verify(matches).findMatches("bartender tavern", 1);

        service.findMatches(REQUISITION_ID, 5000);
        verify(matches).findMatches("bartender tavern", RequisitionMatchingService.MAX_RESULTS_CAP);
    }

    @Test
    void blankKeywordsReturnEmptyWithoutQueryingDatabase() {
        when(requisitions.findById(REQUISITION_ID))
                .thenReturn(Optional.of(requisitionWithKeywords("   ")));

        assertThat(service.findMatches(REQUISITION_ID, 20)).isEmpty();
        verify(matches, never()).findMatches(anyString(), anyInt());
    }

    @Test
    void unknownRequisitionThrowsNotFound() {
        when(requisitions.findById(REQUISITION_ID)).thenReturn(Optional.empty());

        assertThatThrownBy(() -> service.findMatches(REQUISITION_ID, 20))
                .isInstanceOf(NoSuchElementException.class);
    }
}

package com.jivejong.springfieldtalentpipeline.offer;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.util.List;
import java.util.NoSuchElementException;
import java.util.Optional;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class OccupationMatcherTest {

    private static final OccupationWage AGGREGATE =
            new OccupationWage("00-0000", "All Occupations", 31200, 37590, 50980, 80520, 128560);

    private OccupationWageRepository wages;
    private OccupationMatcher matcher;

    @BeforeEach
    void setUp() {
        wages = mock(OccupationWageRepository.class);
        when(wages.findById("00-0000")).thenReturn(Optional.of(AGGREGATE));
        matcher = new OccupationMatcher(wages);
    }

    @Test
    void blankOccupationFallsBackToAggregate() {
        OccupationMatcher.Match match = matcher.match("   ");

        assertThat(match.fellBack()).isTrue();
        assertThat(match.wage()).isSameAs(AGGREGATE);
        assertThat(match.confidence()).isZero();
        verify(wages, never()).findByOccupationText("   ");
    }

    @Test
    void noMatchesFallBackToAggregate() {
        when(wages.findByOccupationText("Nuclear Monorail Conductor")).thenReturn(List.of());

        OccupationMatcher.Match match = matcher.match("Nuclear Monorail Conductor");

        assertThat(match.fellBack()).isTrue();
        assertThat(match.wage()).isSameAs(AGGREGATE);
    }

    @Test
    void matchBelowConfidenceThresholdFallsBackToAggregate() {
        OccupationWage weak =
                new OccupationWage("11-1021", "General and Operations Managers", 50090, 72320, 105770, 167280, 253390);
        when(wages.findByOccupationText("Owner of Virgin")).thenReturn(List.of(weak));
        when(wages.rankFor("11-1021", "Owner of Virgin")).thenReturn(Optional.of(0.0040));

        OccupationMatcher.Match match = matcher.match("Owner of Virgin");

        assertThat(match.fellBack()).isTrue();
        assertThat(match.wage()).isSameAs(AGGREGATE);
        assertThat(match.confidence()).isEqualTo(0.0040);
    }

    @Test
    void matchWithNullPercentileBoundsFallsBackToAggregate() {
        OccupationWage suppressed =
                new OccupationWage("11-1011", "Chief Executives", 75700, 129540, 213990, 356200, null);
        when(wages.findByOccupationText("Chief Executive")).thenReturn(List.of(suppressed));
        when(wages.rankFor("11-1011", "Chief Executive")).thenReturn(Optional.of(0.025));

        OccupationMatcher.Match match = matcher.match("Chief Executive");

        assertThat(match.fellBack()).isTrue();
        assertThat(match.wage()).isSameAs(AGGREGATE);
    }

    @Test
    void confidentMatchWithUsableRangeReturnsSpecificOccupation() {
        OccupationWage bartenders =
                new OccupationWage("35-3011", "Bartenders", 20110, 26000, 33000, 48000, 73770);
        when(wages.findByOccupationText("Bartender")).thenReturn(List.of(bartenders));
        when(wages.rankFor("35-3011", "Bartender")).thenReturn(Optional.of(0.013));

        OccupationMatcher.Match match = matcher.match("Bartender");

        assertThat(match.fellBack()).isFalse();
        assertThat(match.wage()).isSameAs(bartenders);
        assertThat(match.confidence()).isEqualTo(0.013);
    }

    @Test
    void missingAggregateRowThrowsClearError() {
        when(wages.findById("00-0000")).thenReturn(Optional.empty());

        assertThatThrownBy(() -> matcher.match(null))
                .isInstanceOf(NoSuchElementException.class)
                .hasMessageContaining("00-0000");
    }
}

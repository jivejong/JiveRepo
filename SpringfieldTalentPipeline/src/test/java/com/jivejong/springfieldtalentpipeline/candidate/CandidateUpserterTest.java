package com.jivejong.springfieldtalentpipeline.candidate;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import java.time.Instant;
import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.Test;
import org.springframework.test.util.ReflectionTestUtils;

class CandidateUpserterTest {

    @Test
    void anUpdateKeepsTheOriginalImportTime() {
        CandidateRepository repository = mock(CandidateRepository.class);
        Instant imported = Instant.parse("2026-01-01T00:00:00Z");
        Instant resynced = Instant.parse("2026-02-01T00:00:00Z");
        Candidate existing = new Candidate(1, "Homer");
        existing.setImportedAt(imported);
        when(repository.findByExternalId(1)).thenReturn(Optional.of(existing));
        SimpsonsCharacter source = new SimpsonsCharacter(
                1, null, "Male", "Homer Simpson", "Safety Inspector", "/character/1.webp", List.of(), "Alive");

        CandidateUpserter.Outcome outcome = new CandidateUpserter(repository).upsert(source, resynced);

        assertThat(outcome).isEqualTo(CandidateUpserter.Outcome.UPDATED);
        assertThat(ReflectionTestUtils.getField(existing, "importedAt")).isEqualTo(imported);
        assertThat(ReflectionTestUtils.getField(existing, "lastSyncedAt")).isEqualTo(resynced);
    }
}

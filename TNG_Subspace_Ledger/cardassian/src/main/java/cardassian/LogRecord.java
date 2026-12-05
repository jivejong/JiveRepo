package cardassian;

import java.time.OffsetDateTime;

record LogRecord(
        long id,
        String sector,
        int clearanceLevel,
        String operativeBadge,
        String auditHash,
        String interrogationNotes,
        long version,
        OffsetDateTime createdAt,
        OffsetDateTime updatedAt) {
}

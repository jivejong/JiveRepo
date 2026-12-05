package cardassian;

import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;

record LogPatch(
        @NotNull(message = VersionedRequest.VERSION_RULE)
        @Min(value = 1, message = VersionedRequest.VERSION_RULE)
        Long version,
        Integer clearanceLevel,
        String auditHash,
        String interrogationNotes) {

    LogChanges changes() {
        return new LogChanges(clearanceLevel, auditHash, interrogationNotes);
    }
}

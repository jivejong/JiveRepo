package cardassian;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;

record NewLog(
        @NotEmpty(message = "sector must be non-empty text")
        String sector,
        @NotNull(message = LogChanges.CLEARANCE_RULE)
        @Min(value = 1, message = LogChanges.CLEARANCE_RULE)
        @Max(value = 10, message = LogChanges.CLEARANCE_RULE)
        Integer clearanceLevel,
        @NotEmpty(message = "operative_badge must be non-empty text")
        String operativeBadge,
        @NotNull(message = LogChanges.HASH_RULE)
        @Pattern(regexp = LogChanges.HASH_PATTERN, message = LogChanges.HASH_RULE)
        String auditHash,
        @NotEmpty(message = LogChanges.NOTES_RULE)
        String interrogationNotes) {
}

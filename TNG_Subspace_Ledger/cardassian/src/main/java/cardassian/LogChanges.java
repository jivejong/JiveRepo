package cardassian;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

import com.fasterxml.jackson.annotation.JsonInclude;

/** The mutable fields; null means the field is left as it is. */
@JsonInclude(JsonInclude.Include.NON_NULL)
record LogChanges(
        @Min(value = 1, message = CLEARANCE_RULE)
        @Max(value = 10, message = CLEARANCE_RULE)
        Integer clearanceLevel,
        @Pattern(regexp = HASH_PATTERN, message = HASH_RULE)
        String auditHash,
        @Size(min = 1, message = NOTES_RULE)
        String interrogationNotes) {

    static final String CLEARANCE_RULE = "clearance_level must be a whole number from 1 to 10";
    static final String HASH_PATTERN = "[0-9a-f]{64}";
    static final String HASH_RULE = "audit_hash must be 64 lowercase hex characters";
    static final String NOTES_RULE = "interrogation_notes must be non-empty text";
}

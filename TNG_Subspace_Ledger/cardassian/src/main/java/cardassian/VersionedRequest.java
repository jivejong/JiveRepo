package cardassian;

import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;

record VersionedRequest(
        @NotNull(message = VERSION_RULE)
        @Min(value = 1, message = VERSION_RULE)
        Long version) {

    static final String VERSION_RULE = "version must be a positive integer";
}

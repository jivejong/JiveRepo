package cardassian;

import java.util.function.Function;
import java.util.stream.Collectors;

import jakarta.validation.Validator;

import org.springframework.stereotype.Component;

import tools.jackson.core.JacksonException;
import tools.jackson.databind.json.JsonMapper;

/** Turns untrusted JSON into validated records; the caller decides which Problem a rejection becomes. */
@Component
class TypeBoundary {

    private final JsonMapper json;
    private final Validator validator;

    TypeBoundary(JsonMapper json, Validator validator) {
        this.json = json;
        this.validator = validator;
    }

    <T> T read(String text, Class<T> shape, Function<String, Problem> reject) {
        T value;
        try {
            value = json.readValue(text, shape);
        } catch (JacksonException error) {
            throw reject.apply(error.getOriginalMessage());
        }
        if (value == null) {
            throw reject.apply("expected a JSON object");
        }
        return validate(value, reject);
    }

    <T> T validate(T value, Function<String, Problem> reject) {
        String violations = validator.validate(value).stream()
                .map(violation -> violation.getMessage())
                .distinct()
                .sorted()
                .collect(Collectors.joining("; "));
        if (!violations.isEmpty()) {
            throw reject.apply(violations);
        }
        return value;
    }
}

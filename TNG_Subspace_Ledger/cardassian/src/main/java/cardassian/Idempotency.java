package cardassian;

import java.util.Optional;
import java.util.function.Supplier;

import jakarta.servlet.http.HttpServletRequest;

import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Component;
import org.springframework.transaction.support.TransactionTemplate;

import tools.jackson.core.JacksonException;
import tools.jackson.databind.cfg.JsonNodeFeature;
import tools.jackson.databind.json.JsonMapper;

@Component
class Idempotency {

    private final LogStore store;
    private final TransactionTemplate transactions;
    private final JsonMapper json;

    Idempotency(LogStore store, TransactionTemplate transactions, JsonMapper json) {
        this.store = store;
        this.transactions = transactions;
        this.json = json;
    }

    /** Runs one mutation and its idempotency record in a single transaction. */
    ResponseEntity<String> commitOnce(
            HttpServletRequest request, String body, HttpStatus status, Supplier<Object> mutate) {
        String key = request.getHeader("Idempotency-Key");
        boolean keyed = key != null && !key.isEmpty();
        return transactions.execute(transaction -> {
            if (keyed) {
                store.lockIdempotencyKey(key);
            }
            Optional<ResponseEntity<String>> replay = findReplay(request, body);
            if (replay.isPresent()) {
                return replay.get();
            }
            String response = json.writeValueAsString(mutate.get());
            if (keyed) {
                store.saveOutcome(key, new LogStore.SavedOutcome(hashRequest(request, body), status.value(), response));
            }
            return reply(status.value(), response);
        });
    }

    Optional<ResponseEntity<String>> findReplay(HttpServletRequest request, String body) {
        String key = request.getHeader("Idempotency-Key");
        if (key == null || key.isEmpty()) {
            return Optional.empty();
        }
        return store.findSavedOutcome(key).map(saved -> {
            if (!saved.requestHash().equals(hashRequest(request, body))) {
                throw new Problem(HttpStatus.UNPROCESSABLE_CONTENT,
                        "Idempotency-Key '" + key + "' was already used for a different request");
            }
            return reply(saved.statusCode(), saved.responseBody());
        });
    }

    private static ResponseEntity<String> reply(int status, String body) {
        return ResponseEntity.status(status).contentType(MediaType.APPLICATION_JSON).body(body);
    }

    private String hashRequest(HttpServletRequest request, String body) {
        String query = Optional.ofNullable(request.getQueryString()).orElse("");
        return Sha256.hex(
                request.getMethod() + "|" + request.getRequestURI() + "|" + query + "|" + canonicalize(body));
    }

    private String canonicalize(String body) {
        if (body.isEmpty()) {
            return "";
        }
        try {
            return json.writer().with(JsonNodeFeature.WRITE_PROPERTIES_SORTED).writeValueAsString(json.readTree(body));
        } catch (JacksonException error) {
            throw new Problem(HttpStatus.UNPROCESSABLE_CONTENT,
                    "request body is not valid JSON: " + error.getOriginalMessage());
        }
    }
}

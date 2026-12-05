package cardassian;

import java.util.List;
import java.util.Map;
import java.util.Objects;

import jakarta.servlet.http.HttpServletRequest;

import org.springframework.dao.DataAccessException;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestAttribute;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import tools.jackson.databind.json.JsonMapper;

@RestController
class LogController {

    private final LogStore store;
    private final Idempotency idempotency;
    private final TypeBoundary boundary;
    private final JdbcClient database;
    private final JsonMapper json;

    LogController(LogStore store, Idempotency idempotency, TypeBoundary boundary, JdbcClient database,
            JsonMapper json) {
        this.store = store;
        this.idempotency = idempotency;
        this.boundary = boundary;
        this.database = database;
        this.json = json;
    }

    @GetMapping("/health")
    Map<String, String> checkHealth() {
        try {
            // Hikari validates a pooled connection before lending it, so a restarted database is not mistaken
            // for an outage.
            database.sql("SELECT 1").query(Integer.class).single();
        } catch (DataAccessException error) {
            throw new Problem(HttpStatus.SERVICE_UNAVAILABLE, "operational data store is unreachable");
        }
        return Map.of("status", "healthy");
    }

    @GetMapping("/logs")
    List<LogRecord> listLogs() {
        return store.fetchLogs();
    }

    @GetMapping("/logs/{rawId}")
    LogRecord readLog(@PathVariable String rawId) {
        return store.fetchLog(LogStore.parseLogId(rawId));
    }

    @PostMapping("/logs")
    ResponseEntity<String> createLog(
            @RequestBody(required = false) String body,
            @RequestAttribute(TraceFilter.TRACE_ID) String traceId,
            HttpServletRequest request) {
        String text = Objects.toString(body, "");
        NewLog newLog = boundary.read(text, NewLog.class, LogController::invalidRequest);
        return idempotency.commitOnce(request, text, HttpStatus.CREATED, () -> store.createLog(newLog, traceId));
    }

    @PatchMapping("/logs/{rawId}")
    ResponseEntity<String> updateLog(
            @PathVariable String rawId,
            @RequestBody(required = false) String body,
            @RequestAttribute(TraceFilter.TRACE_ID) String traceId,
            HttpServletRequest request) {
        String text = Objects.toString(body, "");
        LogPatch patch = readPatch(text);
        long id = LogStore.parseLogId(rawId);
        return idempotency.commitOnce(request, text, HttpStatus.OK,
                () -> store.changeLog(id, patch.version(), patch.changes(), "PATCH", traceId));
    }

    @DeleteMapping("/logs/{rawId}")
    ResponseEntity<String> deleteLog(
            @PathVariable String rawId,
            @RequestParam(required = false) String version,
            @RequestBody(required = false) String body,
            @RequestAttribute(TraceFilter.TRACE_ID) String traceId,
            HttpServletRequest request) {
        long expectedVersion = parseVersion(version);
        long id = LogStore.parseLogId(rawId);
        return idempotency.commitOnce(request, Objects.toString(body, ""), HttpStatus.OK, () -> {
            LogRecord record = store.deleteLog(id, expectedVersion, traceId);
            return Map.of(
                    "status", "DELETED",
                    "record_id", String.valueOf(record.id()),
                    "version", record.version(),
                    "trace_id", traceId);
        });
    }

    private LogPatch readPatch(String body) {
        LogPatch patch = boundary.read(body, LogPatch.class, LogController::invalidRequest);
        boolean hasNull = json.readTree(body).valueStream().anyMatch(value -> value.isNull());
        if (hasNull || patch.changes().equals(new LogChanges(null, null, null))) {
            throw new Problem(HttpStatus.UNPROCESSABLE_CONTENT,
                    "an update needs version plus at least one mutable field, none of them null");
        }
        boundary.validate(patch.changes(), LogController::invalidRequest);
        return patch;
    }

    private static long parseVersion(String version) {
        if (version == null || !version.matches("[0-9]{1,18}") || Long.parseLong(version) < 1) {
            throw new Problem(HttpStatus.UNPROCESSABLE_CONTENT, "delete needs ?version= as a positive integer");
        }
        return Long.parseLong(version);
    }

    static Problem invalidRequest(String cause) {
        return new Problem(HttpStatus.UNPROCESSABLE_CONTENT, "request body is invalid: " + cause);
    }
}

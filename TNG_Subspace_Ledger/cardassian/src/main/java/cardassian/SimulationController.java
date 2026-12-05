package cardassian;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;

import jakarta.servlet.http.HttpServletRequest;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestAttribute;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import tools.jackson.databind.JsonNode;

@RestController
class SimulationController {

    private static final String RUNTIME = "java/spring-boot";

    private final LogStore store;
    private final Idempotency idempotency;
    private final TypeBoundary boundary;
    private final Gemini gemini;

    SimulationController(LogStore store, Idempotency idempotency, TypeBoundary boundary, Gemini gemini) {
        this.store = store;
        this.idempotency = idempotency;
        this.boundary = boundary;
        this.gemini = gemini;
    }

    @PostMapping("/simulate/create")
    ResponseEntity<String> simulateCreate(
            @RequestParam(required = false) String explain,
            @RequestBody(required = false) String body,
            @RequestAttribute(TraceFilter.TRACE_ID) String traceId,
            HttpServletRequest request) {
        long startedAt = System.nanoTime();
        boolean explaining = parseExplain(explain);
        String text = Objects.toString(body, "");
        Optional<ResponseEntity<String>> replay = idempotency.findReplay(request, text);
        if (replay.isPresent()) {
            return replay.get();
        }
        Gemini.Synthesis<NewLog> synthesis = gemini.synthesizeLog();
        return idempotency.commitOnce(request, text, HttpStatus.CREATED, () -> {
            long persistingSince = System.nanoTime();
            JsonNode queryPlan = explaining ? store.explain(store.insert(synthesis.log())) : null;
            LogRecord record = store.createLog(synthesis.log(), traceId);
            return executionTrace(traceId, "CREATED", record, synthesis, startedAt, persistingSince, queryPlan);
        });
    }

    @PostMapping("/simulate/escalate/{rawId}")
    ResponseEntity<String> simulateEscalation(
            @PathVariable String rawId,
            @RequestParam(required = false) String explain,
            @RequestBody(required = false) String body,
            @RequestAttribute(TraceFilter.TRACE_ID) String traceId,
            HttpServletRequest request) {
        long startedAt = System.nanoTime();
        boolean explaining = parseExplain(explain);
        String text = Objects.toString(body, "");
        long expectedVersion = boundary.read(text, VersionedRequest.class, LogController::invalidRequest).version();
        long id = LogStore.parseLogId(rawId);
        Optional<ResponseEntity<String>> replay = idempotency.findReplay(request, text);
        if (replay.isPresent()) {
            return replay.get();
        }
        // Checked before synthesis so a doomed request spends no tokens.
        LogRecord current = store.fetchLog(id);
        if (current.version() != expectedVersion) {
            throw LogStore.staleVersion(current, expectedVersion);
        }
        Gemini.Synthesis<LogChanges> synthesis = gemini.synthesizeEscalation(current);
        return idempotency.commitOnce(request, text, HttpStatus.OK, () -> {
            long persistingSince = System.nanoTime();
            JsonNode queryPlan = explaining
                    ? store.explain(store.update(id, expectedVersion, synthesis.log()))
                    : null;
            LogRecord record = store.changeLog(id, expectedVersion, synthesis.log(), "ESCALATE", traceId);
            return executionTrace(traceId, "ESCALATED", record, synthesis, startedAt, persistingSince, queryPlan);
        });
    }

    private static Map<String, Object> executionTrace(
            String traceId,
            String status,
            LogRecord record,
            Gemini.Synthesis<?> synthesis,
            long startedAt,
            long persistingSince,
            JsonNode queryPlan) {
        Map<String, Object> persistence = new HashMap<>();
        persistence.put("node", "3_DB_TRANSACTION");
        persistence.put("duration_ms", Gemini.millisecondsSince(persistingSince));
        if (queryPlan != null) {
            persistence.put("query_plan", queryPlan);
        }
        List<Map<String, ?>> planNodes = List.of(
                Map.of(
                        "node", "1_LLM_SYNTHESIS",
                        "duration_ms", synthesis.callMs(),
                        "prompt_tokens", synthesis.promptTokens(),
                        "completion_tokens", synthesis.completionTokens(),
                        "max_output_tokens", Gemini.MAX_OUTPUT_TOKENS),
                Map.of("node", "2_TYPE_BOUNDARY", "duration_ms", synthesis.validationMs()),
                persistence,
                // Assimilation is operator-triggered, so queuing does no work here.
                Map.of("node", "4_BORG_ASSIMILATION", "duration_ms", 0, "status", "QUEUED_FOR_MANUAL_BATCH"));
        return Map.of(
                "trace_id", traceId,
                "faction", LogStore.FACTION,
                "runtime", RUNTIME,
                "total_duration_ms", Gemini.millisecondsSince(startedAt),
                "outcome", Map.of(
                        "status", status,
                        "record_id", String.valueOf(record.id()),
                        "version", record.version(),
                        "record", record),
                "plan_nodes", planNodes);
    }

    private static boolean parseExplain(String explain) {
        if (explain == null || explain.equalsIgnoreCase("false")) {
            return false;
        }
        if (explain.equalsIgnoreCase("true")) {
            return true;
        }
        throw new Problem(HttpStatus.UNPROCESSABLE_CONTENT, "explain must be true or false");
    }
}

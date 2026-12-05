package cardassian;

import java.net.ProtocolException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.CompletionException;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.function.Function;

import jakarta.validation.constraints.NotNull;

import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;

import tools.jackson.core.JacksonException;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

/** Direct HTTPS synthesis with Gemini. Any unusable outcome becomes an upstream Problem. */
@Component
class Gemini {

    static final int MAX_OUTPUT_TOKENS = 512;

    private static final String MODEL = "gemini-3.1-flash-lite";
    private static final String DEFAULT_BASE_URL = "https://generativelanguage.googleapis.com";
    private static final int DEADLINE_SECONDS = 30;
    private static final String CREATE_PROMPT = "Invent one Cardassian interrogation log entry.\nBe brief.";
    private static final String ESCALATION_PROMPT = "Escalate this Cardassian interrogation log: raise the stakes "
            + "with a new clearance_level and interrogation_notes. Be brief.\n";
    private static final Map<String, Object> ESCALATION_PROPERTIES = Map.of(
            "clearance_level", Map.of("type", "integer", "minimum", 1, "maximum", 10),
            "interrogation_notes", Map.of("type", "string", "maxLength", 160));
    private static final Map<String, Object> CREATE_PROPERTIES = createProperties();

    record Synthesis<T>(T log, double callMs, double validationMs, int promptTokens, int completionTokens) {
    }

    // audit_hash is never requested: a language model cannot compute one, so the service does.
    record SynthesizedLog(
            String sector,
            @NotNull(message = "clearance_level is missing") Integer clearanceLevel,
            String operativeBadge,
            @NotNull(message = "interrogation_notes is missing") String interrogationNotes) {
    }

    record SynthesizedEscalation(
            @NotNull(message = "clearance_level is missing") Integer clearanceLevel,
            @NotNull(message = "interrogation_notes is missing") String interrogationNotes) {
    }

    private final HttpClient client = HttpClient.newHttpClient();
    private final JsonMapper json;
    private final TypeBoundary boundary;

    Gemini(JsonMapper json, TypeBoundary boundary) {
        this.json = json;
        this.boundary = boundary;
    }

    static double millisecondsSince(long nanoTime) {
        return Math.round((System.nanoTime() - nanoTime) / 1_000.0) / 1_000.0;
    }

    Synthesis<NewLog> synthesizeLog() {
        return synthesize(CREATE_PROMPT, CREATE_PROPERTIES, SynthesizedLog.class, log -> boundary.validate(
                new NewLog(log.sector(), log.clearanceLevel(), log.operativeBadge(),
                        Sha256.hex(log.interrogationNotes()), log.interrogationNotes()),
                Gemini::invalidPayload));
    }

    Synthesis<LogChanges> synthesizeEscalation(LogRecord current) {
        String shownFields = json.writeValueAsString(Map.of(
                "sector", current.sector(),
                "clearance_level", current.clearanceLevel(),
                "operative_badge", current.operativeBadge(),
                "interrogation_notes", current.interrogationNotes()));
        return synthesize(ESCALATION_PROMPT + shownFields, ESCALATION_PROPERTIES, SynthesizedEscalation.class,
                escalation -> boundary.validate(
                        new LogChanges(escalation.clearanceLevel(), Sha256.hex(escalation.interrogationNotes()),
                                escalation.interrogationNotes()),
                        Gemini::invalidPayload));
    }

    private <S, T> Synthesis<T> synthesize(
            String prompt, Map<String, Object> properties, Class<S> shape, Function<S, T> accept) {
        long calledAt = System.nanoTime();
        String replyText = post(prompt, properties);
        double callMs = millisecondsSince(calledAt);
        long receivedAt = System.nanoTime();
        JsonNode reply = parseReply(replyText);
        String text = extractText(reply);
        T log = accept.apply(boundary.read(text, shape, Gemini::invalidPayload));
        return new Synthesis<>(log, callMs, millisecondsSince(receivedAt),
                tokenCount(reply, "promptTokenCount"), tokenCount(reply, "candidatesTokenCount"));
    }

    private String post(String prompt, Map<String, Object> properties) {
        var replied = new AtomicBoolean();
        HttpResponse<String> response;
        try {
            response = client.sendAsync(buildRequest(prompt, properties), reply -> {
                replied.set(true);
                return HttpResponse.BodySubscribers.ofString(StandardCharsets.UTF_8);
            }).orTimeout(DEADLINE_SECONDS, TimeUnit.SECONDS).join();
        } catch (CompletionException error) {
            throw transportFailure(error.getCause(), replied.get());
        }
        int code = response.statusCode();
        if (code / 100 != 2) {
            HttpStatus status = code == 429 || code == 503 ? HttpStatus.SERVICE_UNAVAILABLE : HttpStatus.BAD_GATEWAY;
            throw new Problem(status, "Gemini " + MODEL + " returned HTTP " + code);
        }
        return response.body();
    }

    private static Problem transportFailure(Throwable cause, boolean replied) {
        if (cause instanceof TimeoutException) {
            return new Problem(HttpStatus.SERVICE_UNAVAILABLE, "Gemini " + MODEL + " timed out");
        }
        if (replied || cause instanceof ProtocolException) {
            return new Problem(HttpStatus.BAD_GATEWAY, "Gemini " + MODEL + " sent a broken HTTP reply: " + cause);
        }
        return new Problem(HttpStatus.SERVICE_UNAVAILABLE, "Gemini " + MODEL + " is unreachable: " + cause);
    }

    private HttpRequest buildRequest(String prompt, Map<String, Object> properties) {
        Map<String, Object> body = Map.of(
                "contents", List.of(Map.of("parts", List.of(Map.of("text", prompt)))),
                "generationConfig", Map.of(
                        "maxOutputTokens", MAX_OUTPUT_TOKENS,
                        "thinkingConfig", Map.of("thinkingLevel", "minimal"),
                        "responseMimeType", "application/json",
                        "responseJsonSchema", Map.of(
                                "type", "object", "properties", properties, "required", properties.keySet())));
        String baseUrl = Optional.ofNullable(System.getenv("GEMINI_API_BASE_URL"))
                .filter(url -> !url.isEmpty())
                .orElse(DEFAULT_BASE_URL);
        return HttpRequest.newBuilder(URI.create(baseUrl + "/v1beta/models/" + MODEL + ":generateContent"))
                .header("Content-Type", "application/json")
                .header("x-goog-api-key", System.getenv("GEMINI_API_KEY"))
                .POST(HttpRequest.BodyPublishers.ofString(json.writeValueAsString(body)))
                .build();
    }

    private JsonNode parseReply(String replyText) {
        try {
            return json.readTree(replyText);
        } catch (JacksonException error) {
            throw invalidPayload(error.getOriginalMessage());
        }
    }

    private static String extractText(JsonNode reply) {
        JsonNode candidate = reply.path("candidates").path(0);
        String finishReason = candidate.path("finishReason").asString("");
        if (!finishReason.equals("STOP")) {
            throw new Problem(HttpStatus.BAD_GATEWAY,
                    "Gemini " + MODEL + " did not finish: finishReason '" + finishReason + "'");
        }
        JsonNode text = candidate.path("content").path("parts").path(0).path("text");
        if (!text.isString()) {
            throw invalidPayload("no content");
        }
        return text.stringValue();
    }

    private static int tokenCount(JsonNode reply, String name) {
        JsonNode count = reply.path("usageMetadata").path(name);
        if (!count.isInt()) {
            throw invalidPayload("no usageMetadata." + name);
        }
        return count.intValue();
    }

    private static Problem invalidPayload(String cause) {
        return new Problem(HttpStatus.BAD_GATEWAY, "Gemini " + MODEL + " returned an invalid payload: " + cause);
    }

    private static Map<String, Object> createProperties() {
        Map<String, Object> properties = new HashMap<>(ESCALATION_PROPERTIES);
        properties.put("sector", Map.of("type", "string", "maxLength", 40));
        properties.put("operative_badge", Map.of("type", "string", "maxLength", 20));
        return properties;
    }
}

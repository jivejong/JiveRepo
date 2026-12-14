package com.jivejong.springfieldtalentpipeline.ai;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.header;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.jsonPath;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.method;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withStatus;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withSuccess;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.jivejong.springfieldtalentpipeline.config.GeminiProperties;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestClient;

class GeminiClientTest {

    private GeminiProperties properties;
    private ObjectMapper objectMapper;
    private MockRestServiceServer server;
    private List<Duration> sleeps;
    private GeminiClient client;

    record SampleReply(String summary, int score) {}

    @BeforeEach
    void setUp() {
        properties = new GeminiProperties();
        properties.setApiKey("test-key");
        objectMapper = new ObjectMapper();
        RestClient.Builder builder = RestClient.builder().baseUrl(properties.getBaseUrl());
        server = MockRestServiceServer.bindTo(builder).build();
        sleeps = new ArrayList<>();
        client = new GeminiClient(properties, objectMapper, builder.build(), sleeps::add);
    }

    @Test
    void unconfiguredApiKeyFailsBeforeSendingRequest() {
        properties.setApiKey("   ");

        assertThatThrownBy(() -> client.completeStructured(
                        "gemini-3.1-flash-lite",
                        "sys",
                        "usr",
                        "sample",
                        Map.of("type", "object"),
                        SampleReply.class,
                        0.1))
                .isInstanceOf(GeminiException.class)
                .hasMessageContaining("No Gemini API key configured");
    }

    @Test
    void parsesStructuredReplyAndReturnsTokenUsage() {
        String responseJson = """
                {
                  "model": "gemini-3.1-flash-lite",
                  "choices": [{
                    "message": {
                      "role": "assistant",
                      "content": "{\\"summary\\":\\"Solid fit\\",\\"score\\":88}"
                    },
                    "finish_reason": "stop"
                  }],
                  "usage": {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 150}
                }
                """;
        server.expect(requestTo(properties.getBaseUrl() + "/chat/completions"))
                .andExpect(method(HttpMethod.POST))
                .andExpect(header("Authorization", "Bearer test-key"))
                .andRespond(withSuccess(responseJson, MediaType.APPLICATION_JSON));

        GeminiClient.StructuredResult<SampleReply> result = client.completeStructured(
                "gemini-3.1-flash-lite",
                "sys",
                "usr",
                "sample",
                Map.of("type", "object"),
                SampleReply.class,
                0.1);

        server.verify();
        assertThat(result.value()).isEqualTo(new SampleReply("Solid fit", 88));
        assertThat(result.usage().totalTokens()).isEqualTo(150);
    }

    @Test
    void retriesOn429HonouringFractionalAndCappedRetryAfter() {
        HttpHeaders fractional = new HttpHeaders();
        fractional.add("Retry-After", "0.5");
        HttpHeaders excessive = new HttpHeaders();
        excessive.add("Retry-After", "999");

        server.expect(requestTo(properties.getBaseUrl() + "/chat/completions"))
                .andRespond(withStatus(HttpStatus.TOO_MANY_REQUESTS).headers(fractional));
        server.expect(requestTo(properties.getBaseUrl() + "/chat/completions"))
                .andRespond(withStatus(HttpStatus.TOO_MANY_REQUESTS).headers(excessive));
        server.expect(requestTo(properties.getBaseUrl() + "/chat/completions"))
                .andRespond(withSuccess(
                        """
                        {"model":"gemini-3.1-flash-lite","choices":[{"message":{"role":"assistant","content":"{\\"summary\\":\\"Ok\\",\\"score\\":50}"}}]}
                        """,
                        MediaType.APPLICATION_JSON));

        GeminiClient.StructuredResult<SampleReply> result = client.completeStructured(
                "gemini-3.1-flash-lite",
                "sys",
                "usr",
                "sample",
                Map.of("type", "object"),
                SampleReply.class,
                0.1);

        server.verify();
        assertThat(result.value().score()).isEqualTo(50);
        assertThat(sleeps).containsExactly(Duration.ofMillis(500), GeminiClient.MAX_RETRY_AFTER);
    }

    @Test
    void exhaustsRetriesWithExponentialBackoffWhenRetryAfterAbsent() {
        for (int i = 0; i < 4; i++) {
            server.expect(requestTo(properties.getBaseUrl() + "/chat/completions"))
                    .andRespond(withStatus(HttpStatus.TOO_MANY_REQUESTS).body("slow down"));
        }

        assertThatThrownBy(() -> client.completeStructured(
                        "gemini-3.1-flash-lite",
                        "sys",
                        "usr",
                        "sample",
                        Map.of("type", "object"),
                        SampleReply.class,
                        0.1))
                .isInstanceOf(GeminiException.class)
                .hasMessageContaining("after 4 attempts");

        server.verify();
        assertThat(sleeps).containsExactly(
                Duration.ofSeconds(2), Duration.ofSeconds(4), Duration.ofSeconds(8));
    }

    @Test
    void failsFastOnNon429HttpError() {
        server.expect(requestTo(properties.getBaseUrl() + "/chat/completions"))
                .andRespond(withStatus(HttpStatus.BAD_REQUEST).body("invalid schema"));

        assertThatThrownBy(() -> client.completeStructured(
                        "gemini-3.1-flash-lite",
                        "sys",
                        "usr",
                        "sample",
                        Map.of("type", "object"),
                        SampleReply.class,
                        0.1))
                .isInstanceOf(GeminiException.class)
                .hasMessageContaining("400");

        server.verify();
        assertThat(sleeps).isEmpty();
    }

    @Test
    void throwsGeminiExceptionWhenReplyCannotBeParsed() {
        server.expect(requestTo(properties.getBaseUrl() + "/chat/completions"))
                .andRespond(withSuccess(
                        """
                        {"model":"gemini-3.1-flash-lite","choices":[{"message":{"role":"assistant","content":"not-json"}}]}
                        """,
                        MediaType.APPLICATION_JSON));

        assertThatThrownBy(() -> client.completeStructured(
                        "gemini-3.1-flash-lite",
                        "sys",
                        "usr",
                        "sample",
                        Map.of("type", "object"),
                        SampleReply.class,
                        0.1))
                .isInstanceOf(GeminiException.class)
                .hasMessageContaining("Could not parse Gemini reply");
    }

    @Test
    void sendsAStrictSchemaRequestWithLowReasoningEffortAndTheDefaultModel() {
        server.expect(requestTo(properties.getBaseUrl() + "/chat/completions"))
                .andExpect(jsonPath("$.model").value("gemini-3.1-flash-lite"))
                .andExpect(jsonPath("$.response_format.type").value("json_schema"))
                .andExpect(jsonPath("$.response_format.json_schema.strict").value(true))
                .andExpect(jsonPath("$.reasoning_effort").value("low"))
                .andExpect(jsonPath("$.reasoning_format").doesNotExist())
                .andRespond(withSuccess(
                        """
                        {"model":"gemini-3.1-flash-lite","choices":[{"message":{"role":"assistant","content":"{\\"summary\\":\\"Ok\\",\\"score\\":50}"}}]}
                        """,
                        MediaType.APPLICATION_JSON));

        client.completeStructured(
                properties.getModels().getProfile(),
                "sys",
                "usr",
                "sample",
                Map.of("type", "object"),
                SampleReply.class,
                0.1);

        server.verify();
    }
}

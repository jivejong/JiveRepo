package com.jivejong.springfieldtalentpipeline;

import static org.assertj.core.api.Assertions.assertThat;

import com.jivejong.springfieldtalentpipeline.config.GeminiProperties;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.client.TestRestTemplate;

/** The empty property outranks both config/local.yml and GEMINI_API_KEY. Needs Postgres. */
@SpringBootTest(properties = "gemini.api-key=", webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class StartupWithoutGeminiKeyTest {

    @Autowired
    private TestRestTemplate http;

    @Autowired
    private GeminiProperties gemini;

    @Test
    void theApplicationStartsAndServesTheOtherEndpoints() {
        assertThat(gemini.isConfigured()).isFalse();
        assertThat(status("/actuator/health")).isEqualTo(200);
        assertThat(status("/api/candidates?q=szyslak")).isEqualTo(200);
        assertThat(status("/api/requisitions")).isEqualTo(200);
    }

    private int status(String path) {
        return http.getForEntity(path, String.class).getStatusCode().value();
    }
}

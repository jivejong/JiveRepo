package cardassian;

import java.net.URI;
import java.net.URISyntaxException;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;
import java.util.stream.Stream;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.annotation.Bean;
import org.springframework.web.servlet.config.annotation.CorsRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

import tools.jackson.databind.DeserializationFeature;
import tools.jackson.databind.PropertyNamingStrategies;
import tools.jackson.databind.cfg.CoercionAction;
import tools.jackson.databind.cfg.CoercionInputShape;
import tools.jackson.databind.json.JsonMapper;
import tools.jackson.databind.type.LogicalType;

@SpringBootApplication
public class CardassianApplication {

    public static void main(String[] arguments) {
        List<String> missingVariables = Stream.of("DATABASE_URL", "GEMINI_API_KEY")
                .filter(name -> System.getenv().getOrDefault(name, "").isEmpty())
                .toList();
        if (!missingVariables.isEmpty()) {
            exit("environment variables not set: " + String.join(", ", missingVariables));
        }
        var application = new SpringApplication(CardassianApplication.class);
        application.setDefaultProperties(dataSourceProperties(System.getenv("DATABASE_URL")));
        application.run(arguments);
    }

    /** The JDBC driver does not read the postgresql://user:password@host:port/database form the services share. */
    private static Map<String, Object> dataSourceProperties(String databaseUrl) {
        String expected = "DATABASE_URL is not a postgresql://user:password@host:port/database URL";
        try {
            var url = new URI(databaseUrl);
            if (!"postgresql".equals(url.getScheme()) && !"postgres".equals(url.getScheme())
                    || url.getHost() == null || url.getRawUserInfo() == null) {
                exit(expected);
            }
            String[] credentials = url.getRawUserInfo().split(":", 2);
            String port = url.getPort() == -1 ? "" : ":" + url.getPort();
            return Map.of(
                    "spring.datasource.url", "jdbc:postgresql://" + url.getHost() + port + url.getRawPath(),
                    "spring.datasource.username", decode(credentials[0]),
                    "spring.datasource.password", credentials.length == 2 ? decode(credentials[1]) : "");
        } catch (URISyntaxException error) {
            // The parser's message repeats the whole URL, password included.
            exit(expected);
            throw new AssertionError(error);
        }
    }

    private static String decode(String credential) {
        // A literal + in a URL's user information is not an encoded space.
        return URLDecoder.decode(credential.replace("+", "%2B"), StandardCharsets.UTF_8);
    }

    private static void exit(String cause) {
        System.err.println(cause);
        System.exit(1);
    }

    @Bean
    JsonMapper jsonMapper() {
        return JsonMapper.builder()
                .propertyNamingStrategy(PropertyNamingStrategies.SNAKE_CASE)
                .enable(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES)
                // Extra decimal places are rejected rather than rounded.
                .disable(DeserializationFeature.ACCEPT_FLOAT_AS_INT)
                // Text must arrive as text, and an empty string must not read as an absent number.
                .withCoercionConfig(LogicalType.Textual, textual -> textual
                        .setCoercion(CoercionInputShape.Integer, CoercionAction.Fail)
                        .setCoercion(CoercionInputShape.Float, CoercionAction.Fail)
                        .setCoercion(CoercionInputShape.Boolean, CoercionAction.Fail))
                .withCoercionConfig(LogicalType.Integer, integer -> integer
                        .setCoercion(CoercionInputShape.EmptyString, CoercionAction.Fail))
                .build();
    }

    @Bean
    WebMvcConfigurer cors() {
        return new WebMvcConfigurer() {
            @Override
            public void addCorsMappings(CorsRegistry registry) {
                registry.addMapping("/**").allowedOrigins("*").allowedMethods("*").allowedHeaders("*")
                        .exposedHeaders("X-Trace-Id");
            }
        };
    }
}

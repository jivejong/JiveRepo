package com.jivejong.springfieldtalentpipeline;

import static org.assertj.core.api.Assertions.assertThat;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

/**
 * Starts the application in its own JVM, from an empty directory where there is no
 * config/local.yml and with no password in the environment. Needs Postgres.
 */
class StartupWithoutDatabasePasswordTest {

    @Test
    void startupFails(@TempDir Path directory) throws Exception {
        // The test classpath is too long for a Windows command line, so it goes in an argument file.
        Path arguments = directory.resolve("java.args");
        Files.writeString(
                arguments, "-cp \"" + System.getProperty("java.class.path").replace('\\', '/') + "\"");
        Path log = directory.resolve("startup.log");
        ProcessBuilder builder = new ProcessBuilder(
                        Path.of(System.getProperty("java.home"), "bin", "java").toString(),
                        "@" + arguments,
                        SpringfieldTalentPipelineApplication.class.getName(),
                        "--server.port=0")
                .directory(directory.toFile())
                .redirectErrorStream(true)
                .redirectOutput(log.toFile());
        builder.environment().remove("DB_PASSWORD");
        builder.environment().remove("SPRING_DATASOURCE_PASSWORD");
        builder.environment().remove("SPRING_APPLICATION_JSON");

        Process process = builder.start();
        try {
            assertThat(process.waitFor(90, TimeUnit.SECONDS))
                    .as("the application should give up, not stay up")
                    .isTrue();
        } finally {
            process.destroyForcibly().waitFor();
        }

        assertThat(process.exitValue()).isNotZero();
        assertThat(Files.readString(log)).contains("password authentication failed");
    }
}

FROM eclipse-temurin:25-jdk AS build
WORKDIR /src
COPY gradlew settings.gradle build.gradle ./
COPY gradle ./gradle
COPY src ./src
RUN sh ./gradlew --no-daemon bootJar

FROM eclipse-temurin:25-jre
COPY --from=build /src/build/libs/cardassian.jar /app/cardassian.jar
USER nobody
# Do not cache negative DNS lookups, so Postgres is reachable as soon as its container restarts.
CMD ["java", "-Dsun.net.inetaddr.negative.ttl=0", "-jar", "/app/cardassian.jar"]

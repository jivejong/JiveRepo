FROM eclipse-temurin:25-jdk AS build
WORKDIR /src
COPY gradlew settings.gradle build.gradle ./
COPY gradle ./gradle
COPY src ./src
RUN sh ./gradlew --no-daemon bootJar

FROM eclipse-temurin:25-jre
COPY --from=build /src/build/libs/cardassian.jar /app/cardassian.jar
USER nobody
CMD ["java", "-jar", "/app/cardassian.jar"]

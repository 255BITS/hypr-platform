FROM eclipse-temurin:8-jre-jammy

COPY build/libs/hypr.jar hypr.jar

CMD ["java", "-jar", "hypr.jar"]

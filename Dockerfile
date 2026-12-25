FROM eclipse-temurin:25-jre-noble

COPY build/libs/hypr.jar hypr.jar

CMD ["java", "-jar", "hypr.jar"]

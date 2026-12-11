---
layout: concept
track: ops
n: 2
slug: dockerfile-java
title: "Building Images for Spring Boot"
gist: "Multi-stage Dockerfiles with layered jars, or Buildpacks and Jib without a Dockerfile, producing small, cache-friendly, non-root images."
layers: [container]
permalink: /ops/dockerfile-java/
---

<div class="intro" markdown="1">

**New to this? Start here.**

The naive Dockerfile copies a fat jar onto a full JDK image and runs it as root. It works, but every code change uploads a new 100 MB layer, the image ships a compiler it doesn't need, and the process has more privileges than necessary.

Spring Boot helps with **layered jars**: dependencies, Spring Boot loader, snapshot dependencies and your application code are extracted into separate layers, so a code change only rebuilds the small top layer. You can use them in a **multi-stage Dockerfile**, or skip the Dockerfile entirely with **Cloud Native Buildpacks** (`spring-boot:build-image`) or **Jib**, both of which produce optimised, layered, non-root images from your build.

**Words you'll meet below**

- **Multi-stage build**: several `FROM` stages; only the final stage ships.
- **Layered jar**: Spring Boot's jar layout split into layers (`dependencies`, `spring-boot-loader`, `snapshot-dependencies`, `application`).
- **`jarmode=tools`**: extract a Boot jar's layers or an exploded layout for containers.
- **Buildpacks**: build images from source without a Dockerfile (Paketo for Java).
- **Jib**: Google's Maven/Gradle plugin building images without Docker.
- **Distroless**: base images with only the runtime, no shell or package manager.
- **CDS / AOT cache**: class data sharing to speed up JVM startup.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Buildpacks (from Heroku and Cloud Foundry, now a CNCF project) and Jib remove the need to maintain Dockerfiles for standard Java apps. Dockerfiles remain the most flexible option and the common denominator across languages.

**In this track.** It applies [container basics]({{ site.baseurl }}/ops/containers-basics/), sets JVM options from [the JVM in containers]({{ site.baseurl }}/ops/jvm-in-containers/), runs in [CI pipelines]({{ site.baseurl }}/ops/ci-pipelines/) and is scanned by [image security]({{ site.baseurl }}/ops/image-security/). Startup improvements connect to [JVM startup work]({{ site.baseurl }}/jvm/startup/).

**Where it shows up.** The `Dockerfile` in every service repo, `pom.xml` build-image configuration, image sizes in the registry, and deploy times.

</details>

## The idea

- **Separate build and runtime stages**: JDK and Maven in the builder, a JRE (or distroless Java) in the runtime.
- **Extract layers** so dependencies are cached separately from your code.
- **Non-root user**, read-only filesystem where possible.
- **Exec-form `ENTRYPOINT`** (`["java", ...]`) so the JVM is PID 1 and receives SIGTERM for graceful shutdown.
- **No build-time secrets in layers**: use BuildKit secret mounts.
- **Consider Buildpacks or Jib** for standard services; they apply these practices automatically and support CDS.

## In code

```dockerfile
# syntax=docker/dockerfile:1
FROM eclipse-temurin:21-jdk AS build
WORKDIR /src
COPY .mvn .mvn
COPY mvnw pom.xml ./
RUN --mount=type=cache,target=/root/.m2 ./mvnw -B -q dependency:go-offline
COPY src src
RUN --mount=type=cache,target=/root/.m2 ./mvnw -B -q package -DskipTests \
 && java -Djarmode=tools -jar target/*.jar extract --layers --launcher --destination /extracted

FROM eclipse-temurin:21-jre-alpine
RUN addgroup -S app && adduser -S app -G app
USER app
WORKDIR /app
COPY --from=build /extracted/dependencies/ ./
COPY --from=build /extracted/spring-boot-loader/ ./
COPY --from=build /extracted/snapshot-dependencies/ ./
COPY --from=build /extracted/application/ ./
EXPOSE 8080
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "org.springframework.boot.loader.launch.JarLauncher"]
```

```bash
# or, no Dockerfile at all:
./mvnw spring-boot:build-image -Dspring-boot.build-image.imageName=ghcr.io/acme/orders:3f9a2c1
./mvnw compile jib:build -Dimage=ghcr.io/acme/orders:3f9a2c1
```

## Pitfalls & production gotchas

- **Shell-form entrypoint** (`ENTRYPOINT java -jar app.jar`), so the shell is PID 1 and SIGTERM never reaches the JVM.
- **Copying the whole source before resolving dependencies**, invalidating the dependency cache on every change.
- **Full JDK in the runtime image**.
- **Running tests inside `docker build`**, slowing and complicating builds; test in CI before building.
- **Alpine with native libraries** expecting glibc (some JNI libraries); choose the base image deliberately.

## Interview angle

> **How do you make Spring Boot images rebuild quickly?** Use layered jars so dependencies sit in lower, cached layers and only the application layer changes.
>
> **Why use a multi-stage build?** The build stage has JDK and build tools; the runtime stage ships only the JRE and the app, making images smaller and safer.
>
> **Why does exec-form `ENTRYPOINT` matter?** It makes the JVM PID 1 so it receives SIGTERM directly and can shut down gracefully.

## My notes

<p class="empty">Nothing here yet.</p>

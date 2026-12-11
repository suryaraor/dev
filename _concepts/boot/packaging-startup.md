---
layout: concept
track: boot
n: 20
slug: packaging-startup
title: "Packaging, Startup & Graceful Shutdown"
gist: "Build a runnable jar or container image, start it fast, and stop it without dropping requests."
layers: [container]
permalink: /boot/packaging-startup/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Your code has to end up running somewhere. Spring Boot packages the application, its libraries and an embedded web server into one **executable jar** you start with `java -jar`. From there it usually goes into a container image and runs on Kubernetes.

Two moments in that life matter more than they seem. **Startup**: how long until the app can serve traffic, which affects scaling and deployments. **Shutdown**: when Kubernetes stops a pod, in-flight requests should finish instead of failing. Boot has settings for both.

**Words you'll meet below**

- **Fat jar / executable jar**: one jar holding your classes, all dependencies and a launcher.
- **Layered jar**: a jar split into layers (dependencies, application) so container images rebuild only what changed.
- **Buildpacks**: build a container image without a Dockerfile (`./mvnw spring-boot:build-image`).
- **Graceful shutdown**: stop accepting new requests and let in-flight ones finish before exiting.
- **AOT / native image**: processing the app ahead of time, optionally compiling it to a native executable with GraalVM.
- **CDS / CRaC**: JVM features that speed up startup by reusing class data or restoring a saved checkpoint.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Containers and Kubernetes made startup time and clean shutdown first-class concerns: pods start and stop constantly during deployments and autoscaling. The JVM's traditional slow start led to GraalVM native images, Spring AOT, Class Data Sharing and CRaC. Containers and Kubernetes are a track on the roadmap.

**In this track.** Startup is the [bean lifecycle]({{ site.baseurl }}/boot/bean-lifecycle/) for every bean, shaped by [component scanning]({{ site.baseurl }}/boot/component-scan/) and [auto-configuration]({{ site.baseurl }}/boot/auto-configuration/). Shutdown triggers `@PreDestroy` callbacks and must cooperate with readiness probes from [Actuator]({{ site.baseurl }}/boot/actuator/).

**Where it shows up.** Deployment pipelines, rolling updates that drop requests, slow autoscaling, and container images that rebuild 200 MB of dependencies for a one-line change.

</details>

## The idea

- **Graceful shutdown** is on by default since Boot 3.4 (`server.shutdown=graceful`). On `SIGTERM`, the server stops accepting new requests, readiness goes down, in-flight requests get `spring.lifecycle.timeout-per-shutdown-phase` (default 30 s) to finish, then beans are destroyed.
- **Layered jars** are the default: copy layers into separate image layers so dependency layers are cached.
- **Startup speed:** lazy initialization (`spring.main.lazy-initialization`, trades startup for first-request latency), CDS (`-XX:SharedArchiveFile`, supported by Boot 3.3+), or GraalVM native images via `spring-boot-starter-parent` and `native` profile.
- **Memory:** set container-aware limits with `-XX:MaxRAMPercentage=75` rather than a fixed `-Xmx`.

## In code

```dockerfile
FROM eclipse-temurin:21-jre AS build
WORKDIR /app
COPY target/shop.jar app.jar
RUN java -Djarmode=tools -jar app.jar extract --layers --launcher

FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /app/app/dependencies/ ./
COPY --from=build /app/app/spring-boot-loader/ ./
COPY --from=build /app/app/snapshot-dependencies/ ./
COPY --from=build /app/app/application/ ./
USER 1000
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "org.springframework.boot.loader.launch.JarLauncher"]
```

```yaml
server:
  shutdown: graceful
spring:
  lifecycle:
    timeout-per-shutdown-phase: 25s     # less than the pod's terminationGracePeriodSeconds (30s)
```

## Pitfalls & production gotchas

- **Dropped requests on deploy.** Kubernetes removes the pod from the load balancer and sends `SIGTERM` at the same time; a short `preStop` sleep (5 to 10 s) gives the endpoint change time to spread.
- **Shutdown timeout longer than the grace period.** Kubernetes kills the process with `SIGKILL` before Spring finishes.
- **Running as root** in the container. Add a non-root `USER`.
- **Fixed `-Xmx` above the container limit** gets the pod OOM-killed by the kernel with no Java stack trace.
- **Native images** need reflection hints for some libraries and give up runtime JIT peak performance; measure before switching.

## Interview angle

> **How does graceful shutdown work in Spring Boot?** On `SIGTERM` the web server stops taking requests, waits for in-flight ones up to a timeout, then the context closes and destroy callbacks run.
>
> **What is a layered jar for?** Faster container builds and smaller pushes: dependencies change rarely and stay cached.
>
> **How would you improve a Spring Boot app's startup time?** Measure first (startup actuator endpoint), then trim auto-configuration and scanning, lazy init, CDS or AOT, and finally a native image if it fits.

## My notes

<p class="empty">Nothing here yet.</p>

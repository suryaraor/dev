---
layout: concept
track: test
n: 11
slug: testcontainers
title: "Testcontainers: Real Dependencies in Tests"
gist: "Start throwaway Docker containers for PostgreSQL, Kafka, Redis and more from your tests, wired into Spring with one annotation."
layers: [container, db]
permalink: /test/testcontainers/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Integration tests need the things your application depends on: a PostgreSQL database, a Kafka broker, Redis, an identity provider. Shared test servers are fragile (other people's data, version drift, availability), and in-memory imitations behave differently from the real thing.

**Testcontainers** starts real dependencies as Docker containers from your test code, waits until they're ready, gives you their connection details, and removes them afterwards. With Spring Boot's **`@ServiceConnection`**, the connection details flow into your application's configuration automatically. Every developer and CI run gets the same, isolated, real infrastructure.

**Words you'll meet below**

- **Container module**: a ready-made wrapper like `PostgreSQLContainer` or `KafkaContainer`.
- **`@Testcontainers` / `@Container`**: JUnit integration managing container lifecycles.
- **`@ServiceConnection`**: Spring Boot wiring a container's connection details into auto-configuration.
- **Singleton container pattern**: one container shared across the whole test suite.
- **Reusable containers**: keeping containers running between local test runs (opt-in).
- **Wait strategy**: how Testcontainers decides a container is ready.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Testcontainers exists for Java, Go, .NET, Node, Python and more, and is now maintained by Docker. Spring Boot 3.1 added `@ServiceConnection` and the ability to run the app locally with containers (`spring-boot:test-run`), replacing many docker-compose setups for development.

**In this track.** Containers back [data layer tests]({{ site.baseurl }}/test/data-layer-tests/), [Spring Boot integration tests]({{ site.baseurl }}/test/spring-boot-tests/) and Kafka tests ([Spring for Apache Kafka]({{ site.baseurl }}/kafka/spring-kafka/)). Speed and CI setup are covered in [tests in CI]({{ site.baseurl }}/test/tests-in-ci/).

**Where it shows up.** `TestcontainersConfig` classes, CI runners with Docker available, local development with `TestApplication` main classes, and the end of "works on my machine" database bugs.

</details>

## The idea

- **Pin image versions** to match production (`postgres:16.6-alpine`), not `latest`.
- **Share containers** across the suite (static fields in a shared config or base class) so they start once per JVM; combined with context caching, this keeps suites fast.
- **`@ServiceConnection`** instead of hand-written `@DynamicPropertySource` where supported.
- **Local development:** a `TestApplication` that runs your app with the same containers.
- **CI:** needs Docker (or a compatible runtime, or Testcontainers Cloud); cache images.
- **Clean data between tests**, not containers.

## In code

```java
@TestConfiguration(proxyBeanMethods = false)
public class TestcontainersConfig {
    @Bean @ServiceConnection
    PostgreSQLContainer<?> postgres() {
        return new PostgreSQLContainer<>("postgres:16.6-alpine");
    }

    @Bean @ServiceConnection
    KafkaContainer kafka() {
        return new KafkaContainer("apache/kafka-native:4.1.0");
    }

    @Bean @ServiceConnection(name = "redis")
    GenericContainer<?> redis() {
        return new GenericContainer<>("redis:7.4-alpine").withExposedPorts(6379);
    }
}

// run the app locally with the same containers: ./mvnw spring-boot:test-run
public class TestShopApplication {
    public static void main(String[] args) {
        SpringApplication.from(ShopApplication::main).with(TestcontainersConfig.class).run(args);
    }
}
```

```properties
# ~/.testcontainers.properties: keep containers between local runs (not in CI)
testcontainers.reuse.enable=true
```

## Pitfalls & production gotchas

- **A new container per test class** (non-shared `@Container` fields), multiplying startup time.
- **`latest` image tags**, so tests change behaviour when images update.
- **Different versions** from production (PostgreSQL 13 in tests, 16 in production).
- **CI without Docker** (or rootless setups needing configuration), discovered late.
- **Port assumptions**: always use the mapped port the container reports.

## Interview angle

> **What problem does Testcontainers solve?** Running real dependencies (databases, brokers) in isolated, disposable containers for tests, instead of shared servers or in-memory fakes.
>
> **What does `@ServiceConnection` do?** Lets Spring Boot derive connection properties from a container bean automatically.
>
> **How do you keep Testcontainers suites fast?** Share containers across the suite, keep Spring context configuration consistent for caching, and clean data instead of restarting containers.

## My notes

<p class="empty">Nothing here yet.</p>

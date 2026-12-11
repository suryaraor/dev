---
layout: concept
track: boot
n: 19
slug: testing-slices
title: "Testing with Slices & @SpringBootTest"
gist: "Test one layer with a narrow Spring context, or the whole app with real infrastructure in containers."
layers: [container]
permalink: /boot/testing-slices/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A Spring application can be tested at several sizes. A **unit test** creates one class with `new` and passes in fakes; no Spring at all. At the other end, `@SpringBootTest` starts the entire application, which is realistic but slow.

**Test slices** sit in between. `@WebMvcTest` starts just the web layer so you can test a controller's URLs, validation and JSON. `@DataJpaTest` starts just JPA so you can test queries against a real database. With **Testcontainers**, that database is a real PostgreSQL running in Docker for the length of the test.

**Words you'll meet below**

- **Test slice**: an annotation that loads only part of the application context.
- **`MockMvc`**: sends fake HTTP requests to your controllers without a real server.
- **`@MockitoBean`**: replaces a bean in the test context with a Mockito mock (replaces `@MockBean` in Boot 3.4).
- **Testcontainers**: a library that starts real services (PostgreSQL, Kafka, Redis) in Docker for tests.
- **Context caching**: Spring reuses a started context across tests that share the same configuration.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The test pyramid says: many fast unit tests, fewer integration tests, very few end-to-end tests. Testcontainers changed the middle of that pyramid by making real-database tests cheap enough to run on every build, replacing fragile in-memory substitutes like H2. Testing is a full track on the roadmap; the ideas behind good tests are in [testing](https://suryarao.in/msds/ds/testing/) on the MSDS site.

**In this track.** Constructor [dependency injection]({{ site.baseurl }}/boot/ioc-di/) is what makes plain unit tests easy. Slices work by narrowing [component scanning]({{ site.baseurl }}/boot/component-scan/) and [auto-configuration]({{ site.baseurl }}/boot/auto-configuration/). `@DataJpaTest` is how you catch the [N+1 problem]({{ site.baseurl }}/jpa/n-plus-one/) and check [migrations]({{ site.baseurl }}/jpa/schema-migrations/) before production does.

**Where it shows up.** CI pipelines, and the confidence to upgrade Spring Boot or refactor a service without fear.

</details>

## The idea

| Test | Loads | Use for |
|---|---|---|
| Plain JUnit + Mockito | Nothing | Business logic in services and domain objects |
| `@WebMvcTest(OrderController.class)` | MVC, Jackson, validation, advice, security | URLs, status codes, JSON, validation |
| `@DataJpaTest` | JPA, repositories, Flyway | Queries, mappings, migrations |
| `@JsonTest` | Jackson | Serialization format |
| `@SpringBootTest` | Everything | Wiring and end-to-end flows |

Each distinct context configuration is cached and reused; every new mock combination creates another context, so keep them consistent.

## In code

```java
@WebMvcTest(OrderController.class)
class OrderControllerTest {
    @Autowired MockMvc mvc;
    @MockitoBean OrderService service;

    @Test
    void rejectsEmptyOrder() throws Exception {
        mvc.perform(post("/api/orders").contentType(APPLICATION_JSON)
                .content("""
                    {"customerId": 7, "lines": []}
                    """))
           .andExpect(status().isBadRequest());
    }
}

@DataJpaTest
@AutoConfigureTestDatabase(replace = Replace.NONE)
@Testcontainers
class OrderRepositoryTest {
    @Container @ServiceConnection
    static PostgreSQLContainer<?> db = new PostgreSQLContainer<>("postgres:16");

    @Autowired OrderRepository orders;

    @Test
    void findsOpenOrders() {
        assertThat(orders.findByStatus(Status.OPEN, Pageable.ofSize(10))).isEmpty();
    }
}
```

`@ServiceConnection` (Boot 3.1+) wires the container's URL and credentials into the context automatically.

## Pitfalls & production gotchas

- **H2 instead of your real database.** SQL dialects, JSON columns, locking and constraints differ; tests pass and production fails. Use Testcontainers.
- **Too many `@SpringBootTest`s** with different mocks: each gets its own context, and the suite takes twenty minutes.
- **`@Transactional` tests roll back**, so they never flush or commit: constraint violations and commit-time behaviour go unseen. Call `flush()` or test without the rollback.
- **Mocking everything** tests the mocks, not the code. Mock at boundaries (HTTP, messaging), not your own repositories in an integration test.

## Interview angle

> **`@WebMvcTest` vs `@SpringBootTest`?** A web-layer slice with mocked services vs the whole application context.
>
> **Why Testcontainers over H2?** It tests against the same database engine and version you run in production.
>
> **How do you speed up a slow Spring test suite?** More unit tests, slices instead of full contexts, consistent configurations for context caching, and reusable containers.

## My notes

<p class="empty">Nothing here yet.</p>

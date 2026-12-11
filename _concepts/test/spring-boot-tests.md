---
layout: concept
track: test
n: 8
slug: spring-boot-tests
title: "Spring Boot Integration Tests & Context Caching"
gist: "@SpringBootTest loads the real application; keeping configurations consistent lets Spring cache contexts so the suite stays fast."
layers: [controller, service, repository]
permalink: /test/spring-boot-tests/
---

<div class="intro" markdown="1">

**New to this? Start here.**

`@SpringBootTest` starts your actual application context in a test: real beans, real configuration, real wiring. It's the most realistic way to test how components work together, and with Testcontainers for the database and broker, it catches the bugs unit tests can't: wrong bean wiring, broken transactions, misconfigured serialization, failing migrations.

Starting a context takes seconds, so Spring **caches** contexts between test classes that use the same configuration. Change the configuration in one class (a different property, a `@MockitoBean`, a different profile) and Spring must build a new context. A suite with fifty slightly different configurations starts fifty contexts and becomes painfully slow. Managing this is the key to fast Spring test suites.

**Words you'll meet below**

- **`@SpringBootTest`**: loads the full application context for a test class.
- **`webEnvironment`**: `MOCK` (default), `RANDOM_PORT` (real server) or `NONE`.
- **Context caching**: reusing contexts across test classes with identical configuration.
- **`@MockitoBean` / `@MockitoSpyBean`**: replace or spy on a bean (Spring Framework 6.2; replaces `@MockBean`).
- **`@DynamicPropertySource`**: register properties computed at runtime (container URLs).
- **`@DirtiesContext`**: discard the cached context after a test (expensive).
- **`@TestConfiguration`**: extra beans for tests.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Spring's TestContext framework has cached contexts since Spring 2.5; Boot added slices and auto-configuration for tests. Fast integration testing is a major reason Spring Boot teams can rely on integration tests more than the classic pyramid suggests.

**In this track.** Slices are in [web layer tests]({{ site.baseurl }}/test/web-layer-tests/) and [data layer tests]({{ site.baseurl }}/test/data-layer-tests/) (see also [testing slices]({{ site.baseurl }}/boot/testing-slices/)); dependencies come from [Testcontainers]({{ site.baseurl }}/test/testcontainers/); external HTTP calls from [WireMock]({{ site.baseurl }}/test/http-mocking/). Suite speed is part of [tests in CI]({{ site.baseurl }}/test/tests-in-ci/).

**Where it shows up.** `*IT` classes, base test classes shared across the suite, CI time budgets, and "the tests take 25 minutes" complaints.

</details>

## The idea

- **Standardise configuration**: one or a few abstract base classes (or a meta-annotation) with the same containers, properties and mocked beans, so contexts are reused.
- **Avoid per-class `@MockitoBean` variations**; each unique set creates a new context. Prefer fakes registered in a shared test configuration, or WireMock for HTTP dependencies.
- **Avoid `@DirtiesContext`**; clean data between tests instead (truncate tables, unique test data).
- **Transactions in tests**: `@Transactional` on a test rolls back after each test, convenient but hides commit-time behaviour (constraints deferred to commit, `@TransactionalEventListener`, lazy loading outside transactions). For realistic tests, don't wrap them; clean up explicitly.
- **`RANDOM_PORT`** with `TestRestTemplate`, `WebTestClient` or `RestClient` for full HTTP round trips.
- **Watch the log** for "Storing ApplicationContext in cache" vs new context starts.

## In code

```java
// one shared base: same config everywhere, so one cached context
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@ActiveProfiles("test")
@Import({ TestcontainersConfig.class, FakeExternalsConfig.class })
public abstract class IntegrationTest {
    @Autowired protected JdbcTemplate jdbc;
    @AfterEach void cleanDatabase() {
        jdbc.execute("truncate table order_line, purchase_order, outbox restart identity cascade");
    }
}

class CheckoutIT extends IntegrationTest {
    @Autowired TestRestTemplate http;
    @Autowired FakePaymentGateway payments;              // a fake bean from FakeExternalsConfig

    @Test
    void placesAndPaysAnOrder() {
        payments.approveNext();
        var res = http.postForEntity("/api/orders", newOrderRequest(), OrderView.class);
        assertThat(res.getStatusCode()).isEqualTo(HttpStatus.CREATED);
        assertThat(jdbc.queryForObject("select count(*) from outbox where type = 'OrderPlaced'", Integer.class)).isEqualTo(1);
    }
}
```

```properties
# see context cache behaviour in test logs
logging.level.org.springframework.test.context.cache=DEBUG
```

## Pitfalls & production gotchas

- **Dozens of unique contexts** from varied `@MockitoBean`s and properties.
- **`@DirtiesContext` as a fix** for test pollution, multiplying startup time.
- **`@Transactional` tests hiding bugs** that only appear on commit or outside a transaction.
- **Test order dependencies** from leftover data.
- **Full contexts for logic** that a unit test could cover in milliseconds.

## Interview angle

> **How does Spring keep integration tests fast?** It caches application contexts and reuses them across test classes with the same configuration.
>
> **What breaks context caching?** Different properties, profiles, `@MockitoBean` sets, or `@DirtiesContext`, each forcing a new context.
>
> **What's the risk of `@Transactional` on tests?** Rollback hides commit-time behaviour such as deferred constraints, after-commit listeners and lazy-loading errors.

## My notes

<p class="empty">Nothing here yet.</p>

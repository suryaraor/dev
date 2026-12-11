---
layout: concept
track: test
n: 2
slug: junit5
title: "JUnit 5 Essentials"
gist: "The Jupiter API: test lifecycle, assertions, nested and display-named tests, tags, extensions, and parallel execution."
layers: [service]
permalink: /test/junit5/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**JUnit 5** (the Jupiter API) is the standard test framework for Java. A test is a method annotated with `@Test`; JUnit creates a new instance of the test class for each test, runs setup and teardown hooks around it, and reports failures. Spring Boot's test starter includes it, along with AssertJ and Mockito.

Beyond the basics, JUnit 5 has features that make suites easier to read and run: `@DisplayName` and `@Nested` for readable structure, `@ParameterizedTest` for table-driven tests, `@Tag` for selecting groups, **extensions** (how Spring and Mockito plug in), and parallel execution.

**Words you'll meet below**

- **`@Test`**: marks a test method.
- **`@BeforeEach` / `@AfterEach` / `@BeforeAll` / `@AfterAll`**: lifecycle hooks.
- **`@Nested`**: inner classes grouping related tests with shared setup.
- **`@DisplayName`**: a readable name for reports.
- **`@Tag`**: labels for including or excluding tests.
- **Extension**: a plug-in via `@ExtendWith` (Spring, Mockito, Testcontainers use these).
- **JUnit Platform**: the engine that runs tests from Jupiter and other frameworks.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** JUnit (Kent Beck and Erich Gamma, late 1990s) inspired the xUnit family across languages. JUnit 5 (2017) split the platform from the programming model, enabling extensions and other engines; JUnit 6 (2025) raised the baseline to Java 17 and unified versioning, with a largely compatible API.

**In this track.** [Parameterised tests]({{ site.baseurl }}/test/parameterized-tests/), [AssertJ]({{ site.baseurl }}/test/assertj/) assertions and [Mockito]({{ site.baseurl }}/test/mockito/) build on JUnit; Spring's [test support]({{ site.baseurl }}/test/spring-boot-tests/) is a JUnit extension; [CI]({{ site.baseurl }}/test/tests-in-ci/) runs and reports the suite.

**Where it shows up.** Every Java test class, Maven Surefire and Failsafe, IDE test runners, and CI reports.

</details>

## The idea

- **One behaviour per test**, named for the behaviour (`rejectsOrderWithoutLines`), arranged as arrange / act / assert.
- **No shared mutable state** between tests; fresh instances per test are the default.
- **`@Nested` classes** to group scenarios ("when the order is paid...").
- **`assertThrows`** for expected exceptions, checking the message or type details.
- **Tags** to separate slow tests (`@Tag("slow")`) if needed; better to split unit and integration by naming and plugin.
- **Parallel execution** for independent unit tests (`junit.jupiter.execution.parallel.enabled=true`), careful with shared resources.
- **Package-private test classes and methods** are fine (no `public` needed).

## In code

```java
@DisplayName("Order")
class OrderTest {

    private final Clock clock = Clock.fixed(Instant.parse("2026-12-10T10:00:00Z"), ZoneOffset.UTC);

    @Test
    void totalIsSumOfLines() {
        Order order = Order.open("c-42", clock)
                .addLine("TEA-001", 2, new BigDecimal("8.50"))
                .addLine("CUP-003", 1, new BigDecimal("12.00"));
        assertEquals(new BigDecimal("29.00"), order.total());
    }

    @Test
    void cannotPayAnEmptyOrder() {
        Order order = Order.open("c-42", clock);
        var ex = assertThrows(IllegalStateException.class, () -> order.pay(new BigDecimal("0.00")));
        assertTrue(ex.getMessage().contains("no lines"));
    }

    @Nested
    class WhenShipped {
        Order shipped;
        @BeforeEach void setUp() {
            shipped = Order.open("c-42", clock).addLine("TEA-001", 1, new BigDecimal("8.50"));
            shipped.pay(new BigDecimal("8.50"));
            shipped.ship();
        }
        @Test void cannotBeCancelled() { assertThrows(IllegalStateException.class, shipped::cancel); }
        @Test void canBeReturned()     { assertDoesNotThrow(shipped::requestReturn); }
    }
}
```

```properties
# src/test/resources/junit-platform.properties
junit.jupiter.execution.parallel.enabled=true
junit.jupiter.execution.parallel.mode.default=concurrent
junit.jupiter.displayname.generator.default=org.junit.jupiter.api.DisplayNameGenerator$ReplaceUnderscores
```

## Pitfalls & production gotchas

- **Several unrelated behaviours in one test**, so a failure doesn't say what broke.
- **Static mutable state** shared across tests, making order matter.
- **Catching exceptions manually** and forgetting to fail when none is thrown.
- **Mixing JUnit 4 and 5 annotations** (`org.junit.Test` vs `org.junit.jupiter.api.Test`), so tests silently don't run.
- **Parallel execution with shared databases or static fixtures**.

## Interview angle

> **What's the difference between `@BeforeEach` and `@BeforeAll`?** `@BeforeEach` runs before every test on a fresh instance; `@BeforeAll` runs once per class (static by default).
>
> **How do Spring and Mockito integrate with JUnit 5?** Through extensions registered with `@ExtendWith` (or meta-annotations like `@SpringBootTest`).
>
> **How do you test that an exception is thrown?** `assertThrows`, which returns the exception for further assertions.

## My notes

<p class="empty">Nothing here yet.</p>

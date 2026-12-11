---
layout: concept
track: test
n: 7
slug: time-and-randomness
title: "Testing Time, Randomness & Other Non-Determinism"
gist: "Inject a Clock, seed or inject randomness, and avoid sleeps, so tests are deterministic and fast."
layers: [service]
permalink: /test/time-and-randomness/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Code that calls `LocalDate.now()`, `Instant.now()`, `UUID.randomUUID()` or `Math.random()` directly is hard to test. The result depends on when and where the test runs: the "is this order overdue?" test passes in the morning and fails at midnight, or only fails at month-end, or only on the CI server in UTC.

The fix is to treat time and randomness as **dependencies**. Inject a `java.time.Clock` and pass it to `now(clock)`; in tests use `Clock.fixed(...)` or a mutable test clock you can advance. Inject id generators or a seeded `Random`. Replace `Thread.sleep` waits with controllable time or polling assertions. Deterministic tests are fast tests and trustworthy tests.

**Words you'll meet below**

- **`Clock`**: `java.time`'s abstraction of the current instant and time zone.
- **`Clock.fixed` / `Clock.offset`**: a frozen clock / a clock shifted by a duration.
- **Mutable test clock**: a test `Clock` you can advance programmatically.
- **Seeded randomness**: a `Random` with a fixed seed producing the same sequence.
- **Time zone and locale**: environment settings that change results (formatting, day boundaries).
- **Awaitility**: polling assertions for asynchronous outcomes.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Hidden dependencies on global state (time, randomness, environment, network) are the main source of flaky tests in every language. Dependency injection of a clock is a small design change with a large testability payoff.

**In this track.** It's a key technique for [flaky tests]({{ site.baseurl }}/test/flaky-tests/) and works with [fakes]({{ site.baseurl }}/test/test-doubles/). Dates and zones are covered in [Java date-time]({{ site.baseurl }}/java/date-time/); asynchronous waiting in [testing concurrency]({{ site.baseurl }}/conc/testing-concurrency/).

**Where it shows up.** Expiry and due-date logic, scheduled jobs, token lifetimes, report periods, generated ids in assertions, and tests that fail in a different time zone.

</details>

## The idea

- **A `Clock` bean** in production (`Clock.systemUTC()`); every `now()` call takes it.
- **Tests:** `Clock.fixed(instant, zone)`; for scenarios over time, a mutable clock you advance.
- **Zones explicitly**: store and compute in UTC, convert at the edges; set the test JVM's default zone deliberately (`-Duser.timezone=UTC`) or better, never rely on it.
- **Ids:** inject an `IdGenerator` or assert on shape rather than exact values.
- **Random:** inject `RandomGenerator` with a seed in tests.
- **No sleeps:** advance the clock or use Awaitility.

## In code

```java
@Configuration
class TimeConfig {
    @Bean Clock clock() { return Clock.systemUTC(); }
}

@Service
class InvoiceService {
    private final Clock clock;
    InvoiceService(Clock clock) { this.clock = clock; }
    boolean isOverdue(Invoice inv) { return LocalDate.now(clock).isAfter(inv.dueDate()); }
}

// a small mutable clock for tests
public final class MutableClock extends Clock {
    private Instant now; private final ZoneId zone;
    public MutableClock(Instant start) { this(start, ZoneOffset.UTC); }
    private MutableClock(Instant start, ZoneId zone) { this.now = start; this.zone = zone; }
    public void advance(Duration d) { now = now.plus(d); }
    @Override public Instant instant() { return now; }
    @Override public ZoneId getZone() { return zone; }
    @Override public Clock withZone(ZoneId z) { return new MutableClock(now, z); }
}

@Test
void overdueTheDayAfterDueDate() {
    var clock = new MutableClock(Instant.parse("2026-12-31T23:59:00Z"));
    var service = new InvoiceService(clock);
    var invoice = new Invoice("inv-1", LocalDate.parse("2026-12-31"));
    assertThat(service.isOverdue(invoice)).isFalse();
    clock.advance(Duration.ofMinutes(2));                 // now 2027-01-01
    assertThat(service.isOverdue(invoice)).isTrue();
}

// in Spring tests, override the bean
@TestConfiguration
static class FixedTime { @Bean @Primary Clock testClock() { return Clock.fixed(Instant.parse("2026-12-10T10:00:00Z"), ZoneOffset.UTC); } }
```

## Pitfalls & production gotchas

- **`LocalDateTime.now()` scattered in code**, impossible to control.
- **Tests depending on the machine's time zone**, failing on CI or for colleagues abroad.
- **Month-end and leap-day bugs** untested; parameterise boundary dates.
- **`Thread.sleep` to "let time pass"**, slow and flaky.
- **Asserting on generated UUIDs** or timestamps exactly.

## Interview angle

> **How do you test code that depends on the current time?** Inject a `java.time.Clock` and use a fixed or controllable clock in tests.
>
> **Why do tests sometimes fail only at night or on CI?** Hidden dependencies on the current time, time zone or locale.
>
> **How do you avoid `Thread.sleep` in tests?** Control time with a test clock, or poll for asynchronous outcomes with Awaitility.

## My notes

<p class="empty">Nothing here yet.</p>

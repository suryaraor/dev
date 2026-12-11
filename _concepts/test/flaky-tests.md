---
layout: concept
track: test
n: 15
slug: flaky-tests
title: "Flaky Tests: Causes & Cures"
gist: "Tests that pass and fail without code changes destroy trust; find the source of non-determinism and remove it rather than retrying."
layers: [service, db]
permalink: /test/flaky-tests/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A **flaky test** passes sometimes and fails sometimes, with no code change. The first time, someone reruns the build. By the tenth time, everyone reruns automatically, and when a real failure appears, nobody believes it. Flaky tests quietly destroy the value of the entire suite.

Flakiness always has a cause: **time** (dates, time zones, timing), **order** (tests depending on data left by others), **concurrency** (asynchronous work not awaited), **shared resources** (ports, files, databases), **external services**, or **randomness**. Finding which one and removing it is the fix. Automatic retries only hide the problem, and sometimes hide real race conditions in production code.

**Words you'll meet below**

- **Flaky test**: non-deterministic pass/fail behaviour.
- **Test pollution**: one test's side effects affecting another.
- **Order dependency**: a test passing only in a particular run order.
- **Quarantine**: temporarily isolating known-flaky tests from blocking builds.
- **Rerun detection**: identifying flakiness by rerunning failures.
- **Hermetic test**: a test with no dependence on external state.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Google has reported that a significant fraction of its tests show some flakiness; large organisations run dedicated flaky-test detection. The causes are universal across languages; asynchronous and UI tests are the most prone.

**In this track.** Causes link to [time and randomness]({{ site.baseurl }}/test/time-and-randomness/), [test data]({{ site.baseurl }}/test/test-data/) isolation, [Spring context state]({{ site.baseurl }}/test/spring-boot-tests/), and asynchronous code ([testing concurrency]({{ site.baseurl }}/conc/testing-concurrency/)). CI handling is in [tests in CI]({{ site.baseurl }}/test/tests-in-ci/).

**Where it shows up.** "Just rerun it" culture, CI dashboards with intermittent reds, end-to-end suites, and tests involving Kafka, schedulers or the current date.

</details>

## The idea

Diagnosis by symptom:

| Symptom | Likely cause | Fix |
|---|---|---|
| Fails at night, month-end, or on CI only | Time, time zone, locale | Inject `Clock`, set zones explicitly |
| Fails when run with others, passes alone | Shared data or static state | Unique data, clean up, no static mutable state |
| Fails under load or randomly | Async work not awaited, races | Awaitility, proper synchronisation, fix the race |
| Fails occasionally on network calls | Real external services | WireMock, containers |
| Fails in parallel runs | Shared ports, files, DB rows | Random ports, temp dirs, isolated data |

Process:

- **Reproduce** by running the test repeatedly (`@RepeatedTest`, IDE "run until failure") and with different orders (`junit.jupiter.testmethod.order.default=...Random`).
- **Quarantine** with an owner and deadline if it blocks others; don't leave it there.
- **Fix the cause**; treat flakiness in concurrency tests as a possible production bug.

## In code

```java
// flaky: async listener, fixed sleep
orderService.place(cmd);
Thread.sleep(500);
assertThat(outbox.count()).isEqualTo(1);

// stable: wait for the condition, up to a limit
orderService.place(cmd);
await().atMost(Duration.ofSeconds(5)).untilAsserted(() -> assertThat(outbox.count()).isEqualTo(1));

// flaky: depends on today's date
assertThat(invoice.isOverdue()).isTrue();
// stable: fixed clock
assertThat(new InvoiceService(Clock.fixed(Instant.parse("2027-01-15T00:00:00Z"), UTC)).isOverdue(invoice)).isTrue();
```

```properties
# surface order dependencies by randomising method and class order
junit.jupiter.testmethod.order.default=org.junit.jupiter.api.MethodOrderer$Random
junit.jupiter.testclass.order.default=org.junit.jupiter.api.ClassOrderer$Random
```

## Pitfalls & production gotchas

- **Automatic retries** in CI hiding flakiness indefinitely.
- **Longer sleeps** as the fix.
- **Ignoring flaky concurrency tests**, which are often real bugs.
- **Quarantine without an owner**, becoming a graveyard of disabled tests.

## Interview angle

> **What causes flaky tests?** Non-determinism: time, ordering and shared state, asynchronous timing, external services, randomness and resource contention.
>
> **How do you deal with a flaky test?** Reproduce it (repeat, randomise order), find the non-deterministic input, remove it; quarantine briefly only with an owner.
>
> **Why are automatic retries a bad fix?** They hide the cause, erode trust, slow builds, and can mask real race conditions in production code.

## My notes

<p class="empty">Nothing here yet.</p>

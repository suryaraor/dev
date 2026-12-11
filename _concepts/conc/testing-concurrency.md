---
layout: concept
track: conc
n: 20
slug: testing-concurrency
title: "Testing Concurrent Code"
gist: "Make concurrency testable by design, wait for async results properly, stress for races, and use jcstress for low-level correctness."
layers: [service]
permalink: /conc/testing-concurrency/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Concurrency bugs are timing bugs, and timing is exactly what ordinary unit tests don't vary. A test passes a thousand times, then fails once in CI and never again. Adding `Thread.sleep(500)` "to let the async work finish" makes tests slow and still flaky.

Testing concurrent code well combines several habits: design code so the concurrent part is small and separated from the logic; test the logic single-threaded; wait for asynchronous results with **Awaitility** instead of sleeping; run **stress tests** that hammer shared state from many threads; and, for low-level primitives, use **jcstress**, the OpenJDK tool that explores memory-model outcomes.

**Words you'll meet below**

- **Flaky test**: a test that passes or fails without code changes.
- **Awaitility**: a library for asserting that a condition becomes true within a time limit.
- **Stress test**: many threads repeatedly exercising shared code to expose races.
- **jcstress**: the Java Concurrency Stress harness for testing memory-model behaviour.
- **Deterministic executor**: an executor that runs tasks on the calling thread in tests.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Concurrency testing is hard in every language. Go has a race detector, C++ has ThreadSanitizer, and model checkers like TLA+ verify designs before code exists. In Java, design for testability plus targeted stress testing covers most needs; the same [testing](https://suryarao.in/msds/ds/testing/) principles apply, with time as an extra input.

**In this track.** It checks what the rest of the track builds: [race conditions]({{ site.baseurl }}/conc/race-conditions/), [memory-model]({{ site.baseurl }}/conc/memory-model/) visibility, [deadlocks]({{ site.baseurl }}/conc/deadlocks/) and [thread-safe designs]({{ site.baseurl }}/conc/thread-safe-design/). Injecting [executors]({{ site.baseurl }}/conc/executors/) is what makes code testable.

**Where it shows up.** Tests for `@Async` and event listeners (see [events]({{ site.baseurl }}/boot/events/)), Kafka consumers, schedulers, caches and rate limiters, and CI suites slowed down by sleeps.

</details>

## The idea

- **Inject executors and clocks**, so tests can run tasks synchronously (`Runnable::run` as the executor) or control time.
- **Separate logic from threading:** the pure logic gets fast unit tests; the concurrent wrapper gets a few focused tests.
- **Await, don't sleep:** `await().atMost(5, SECONDS).until(...)` returns as soon as the condition holds.
- **Stress:** start N threads on a `CountDownLatch`, release them together, repeat many times, then check invariants (counts add up, no duplicates).
- **jcstress** for lock-free code and visibility questions; overkill for ordinary services.
- **Check for deadlocks** in stress tests with a timeout and a thread dump on failure.

## In code

```java
@Test
void listenerEventuallyPublishes() {
    orderService.place(cmd);
    await().atMost(Duration.ofSeconds(5)).untilAsserted(() ->
            assertThat(outbox.findAll()).hasSize(1));             // no Thread.sleep
}

@RepeatedTest(50)
void concurrentReservationsNeverOversell() throws Exception {
    int threads = 32;
    var start = new CountDownLatch(1);
    var pool = Executors.newFixedThreadPool(threads);
    List<Future<Boolean>> results = new ArrayList<>();
    for (int i = 0; i < threads; i++)
        results.add(pool.submit(() -> { start.await(); return stock.reserve("SKU-1", 1); }));
    start.countDown();                                           // release all at once
    long ok = 0; for (var f : results) if (f.get(5, TimeUnit.SECONDS)) ok++;
    pool.shutdown();
    assertThat(ok).isEqualTo(10);                                // only 10 in stock
    assertThat(stock.available("SKU-1")).isZero();
}

// deterministic: run async work inline in a unit test
var service = new NotificationService(Runnable::run, mailer);
```

## Pitfalls & production gotchas

- **`Thread.sleep` in tests** makes suites slow and still flaky on loaded CI agents.
- **Stress tests that can't fail** because the machine has few cores or the critical section is too fast; repeat enough and check invariants.
- **Ignoring flaky tests.** A flaky concurrency test is often a real production race; investigate before quarantining.
- **Testing with a different executor than production** can hide context-propagation bugs; have at least one integration test with the real setup.

## Interview angle

> **How do you test asynchronous code without sleeps?** Awaitility (poll a condition with a timeout), or inject a synchronous executor.
>
> **How would you test that a counter is thread-safe?** Release many threads at once with a latch, increment many times, and check the total; repeat the test many times.
>
> **What is jcstress for?** Exploring possible outcomes of concurrent code under the Java memory model, for low-level and lock-free code.

## My notes

<p class="empty">Nothing here yet.</p>

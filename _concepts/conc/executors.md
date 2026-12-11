---
layout: concept
track: conc
n: 8
slug: executors
title: "Executors & Thread Pools"
gist: "Submit tasks to an ExecutorService instead of creating threads; it reuses threads, bounds concurrency and returns Futures."
layers: [service]
permalink: /conc/executors/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Creating a thread for every task is expensive and dangerous: a traffic spike creates thousands of threads and the server falls over. An **executor** separates *what* to run (a task) from *how* to run it (which thread, when). You submit tasks; a **thread pool** keeps a set of worker threads and a queue of waiting tasks.

`ExecutorService` gives you a `Future` for each submitted task to get its result or cancel it, and a clean way to shut everything down. In Spring, the `TaskExecutor` beans behind `@Async` and scheduling are executors with friendly configuration.

**Words you'll meet below**

- **Task**: a `Runnable` (no result) or `Callable<T>` (returns a result, may throw).
- **`ExecutorService`**: an executor with lifecycle management and futures.
- **Thread pool**: worker threads plus a task queue.
- **`Future<T>`**: a handle to a pending result: `get`, `cancel`, `isDone`.
- **Core / max pool size**: threads kept alive / the upper bound when the queue is full.
- **Rejection policy**: what happens when the pool and queue are both full.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Thread pools are a standard server pattern (worker pools in nginx, Go's worker goroutines, .NET's `ThreadPool`). In Java 21, [virtual threads]({{ site.baseurl }}/conc/virtual-threads/) change the calculation: for I/O-bound tasks, a thread per task becomes cheap again, and pools are used mainly to *limit* concurrency.

**In this track.** Pools hand tasks to threads through [blocking queues]({{ site.baseurl }}/conc/concurrent-collections/); sizing them is [its own topic]({{ site.baseurl }}/conc/pool-sizing/). [`CompletableFuture`]({{ site.baseurl }}/conc/completable-future/) runs on executors, and the [fork-join pool]({{ site.baseurl }}/conc/fork-join/) is a special executor for divide-and-conquer.

**Where it shows up.** Spring's `@Async` executor and `ThreadPoolTaskExecutor` (see [async & scheduling]({{ site.baseurl }}/boot/async-scheduling/)), Tomcat's request thread pool, batch processing fan-out, and outages caused by unbounded queues or forgotten `shutdown()`.

</details>

## The idea

- Prefer **`ThreadPoolExecutor` with explicit settings** over `Executors.newFixedThreadPool` / `newCachedThreadPool`: the fixed pool has an unbounded queue; the cached pool has unbounded threads.
- How `ThreadPoolExecutor` grows: up to core size, then the queue fills, then threads grow to max size, then tasks are rejected. (Many expect it to grow threads before queueing; it doesn't.)
- **Name your threads** with a `ThreadFactory` so thread dumps make sense.
- **Shut down** executors you create: `shutdown()`, `awaitTermination`, then `shutdownNow()`. With Java 19+, `ExecutorService` is `AutoCloseable`.
- Exceptions in `submit()`ted tasks are captured in the `Future`; if nobody calls `get()`, they vanish.

## In code

```java
ThreadPoolExecutor pool = new ThreadPoolExecutor(
        8, 16,                                      // core, max
        60, TimeUnit.SECONDS,                       // idle time for threads above core
        new ArrayBlockingQueue<>(500),              // bounded queue
        Thread.ofPlatform().name("pricing-", 0).factory(),
        new ThreadPoolExecutor.CallerRunsPolicy()); // when full: the caller runs the task (backpressure)

List<Callable<Quote>> calls = carriers.stream().<Callable<Quote>>map(c -> () -> c.quote(shipment)).toList();
List<Future<Quote>> results = pool.invokeAll(calls, 3, TimeUnit.SECONDS);   // tasks still running at 3 s are cancelled

for (Future<Quote> f : results) {
    try { best = cheaper(best, f.get()); }
    catch (CancellationException | ExecutionException e) { log.warn("carrier failed", e); }
}

// Java 21: one virtual thread per task, closed automatically
try (var exec = Executors.newVirtualThreadPerTaskExecutor()) {
    carriers.forEach(c -> exec.submit(() -> c.quote(shipment)));
}
```

## Pitfalls & production gotchas

- **`Executors.newFixedThreadPool`** hides an unbounded `LinkedBlockingQueue`: overload becomes memory growth.
- **`newCachedThreadPool`** under load creates thousands of threads.
- **Lost exceptions** from `submit` without `get`; use `execute` (exceptions reach the uncaught handler) or check futures.
- **Executors created per request** and never shut down leak threads until the JVM can't create more.
- **Context loss:** `ThreadLocal` data (security context, MDC, transactions) doesn't follow tasks into the pool.
- **Blocking `get()` with no timeout** ties up the caller forever if a task hangs.

## Interview angle

> **Why use a thread pool instead of creating threads?** Reuse (thread creation is costly), bounded concurrency, queuing and lifecycle management.
>
> **In what order does `ThreadPoolExecutor` add threads and queue tasks?** Core threads first, then queue, then extra threads up to max, then rejection.
>
> **What's wrong with `Executors.newFixedThreadPool` in a server?** Its queue is unbounded, so overload turns into unbounded memory use and latency instead of backpressure.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: boot
n: 15
slug: async-scheduling
title: "\"@Async, @Scheduled & Virtual Threads\""
gist: "Run work off the request thread or on a timer, with bounded executors and, on Java 21, virtual threads."
layers: [service]
permalink: /boot/async-scheduling/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Some work shouldn't make the user wait: generating a PDF, sending a batch of emails, calling a slow partner API. Other work should happen on a clock: a nightly cleanup, a report every hour.

Spring handles both with annotations. `@Async` runs a method on a background thread and returns immediately. `@Scheduled` runs a method on a timer. And since Java 21, **virtual threads** make it cheap to have thousands of threads waiting on I/O, which changes how much of this you need at all.

**Words you'll meet below**

- **Executor / thread pool**: a set of worker threads plus a queue of tasks waiting for them.
- **`@Async`**: run this method on an executor and return immediately (or return a `CompletableFuture`).
- **`@Scheduled`**: run this method on a fixed rate, fixed delay or cron expression.
- **Virtual thread**: a lightweight thread managed by the JVM; blocking one costs almost nothing.
- **ShedLock**: a library that stops a scheduled job from running on every instance at once.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Concurrency has moved from hand-built thread pools (Java 5's `ExecutorService`) to `CompletableFuture`, to reactive streams, and now to virtual threads (Project Loom), which let ordinary blocking code scale like async code. Job scheduling at scale moves to external schedulers (Kubernetes CronJobs, Quartz clusters) and message queues.

**In this track.** `@Async` and `@Scheduled` are [AOP proxies]({{ site.baseurl }}/boot/aop-proxies/), with the same self-invocation trap. `@Async` pairs naturally with [application events]({{ site.baseurl }}/boot/events/). The executor's task queue is a plain [queue](https://suryarao.in/msds/ds/queues/), and its size is a production setting like any other [externalized config]({{ site.baseurl }}/boot/externalized-config/).

**Where it shows up.** Background jobs, fan-out calls to several services, scheduled reports and cleanups, and the classic outage where an unbounded queue quietly fills the heap.

</details>

## The idea

- Enable with `@EnableAsync` and `@EnableScheduling`.
- Boot auto-configures a `ThreadPoolTaskExecutor` for `@Async` (`spring.task.execution.*`) and a scheduler (`spring.task.scheduling.*`).
- With `spring.threads.virtual.enabled=true` (Java 21), Boot uses virtual threads for request handling, `@Async` and scheduled tasks.
- `@Async` methods return `void` or `CompletableFuture<T>`. Exceptions from `void` methods go to an `AsyncUncaughtExceptionHandler`, which by default just logs them.
- In a cluster, every instance runs every `@Scheduled` job unless you add a lock.

## In code

```java
@Configuration
@EnableAsync
@EnableScheduling
class AsyncConfig { }

@Service
class QuoteService {
    @Async
    public CompletableFuture<Quote> fetch(String carrier) {
        return CompletableFuture.completedFuture(client.quote(carrier));   // runs on the executor
    }
}

// caller: fan out, then wait for all
List<CompletableFuture<Quote>> calls = carriers.stream().map(quotes::fetch).toList();
CompletableFuture.allOf(calls.toArray(CompletableFuture[]::new)).join();

@Component
class Cleanup {
    @Scheduled(cron = "0 0 3 * * *", zone = "America/Chicago")
    @SchedulerLock(name = "purgeExpiredCarts", lockAtMostFor = "PT30M")    // ShedLock
    void purge() { carts.deleteExpired(); }
}
```

```yaml
spring:
  task:
    execution:
      pool:
        core-size: 8
        max-size: 16
        queue-capacity: 500      # bounded!
```

## Pitfalls & production gotchas

- **Self-invocation** skips the proxy, so the method runs synchronously.
- **Unbounded queues.** A pool whose queue never fills never grows past its core size, and tasks pile up in memory. Bound the queue and choose a rejection policy.
- **Lost context.** `ThreadLocal`s (security context, MDC, tenant) don't follow the task to another thread; use a `TaskDecorator` or context propagation.
- **Duplicate scheduled jobs** on every pod. Use ShedLock, a single-replica deployment or a Kubernetes CronJob.
- **Virtual threads and `synchronized`.** Before Java 24, blocking inside a `synchronized` block pins the carrier thread; prefer `ReentrantLock` in hot paths.

## Interview angle

> **How does `@Async` work?** A proxy submits the call to a `TaskExecutor` and returns immediately or with a `CompletableFuture`.
>
> **`fixedRate` vs `fixedDelay`?** Rate: every N ms from each start. Delay: N ms after the previous run finishes.
>
> **What do virtual threads change for a Spring MVC app?** Blocking I/O no longer ties up an expensive OS thread, so thread-per-request scales to many more concurrent requests without going reactive.

## My notes

<p class="empty">Nothing here yet.</p>

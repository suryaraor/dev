---
layout: concept
track: conc
n: 12
slug: virtual-threads
title: "Virtual Threads"
gist: "Millions of cheap threads scheduled by the JVM, so plain blocking code scales like async code."
layers: [service, controller]
permalink: /conc/virtual-threads/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Platform threads are expensive: each one is an operating-system thread with a large stack, so a server can afford a few hundred to a few thousand. With one thread per request, a service that spends most of its time *waiting* (on the database, on other services) runs out of threads long before it runs out of CPU. That's why reactive frameworks were invented.

**Virtual threads** (Java 21) are threads managed by the JVM, not the OS. They're cheap enough to have millions. When one blocks on I/O, the JVM unmounts it from its **carrier** thread and runs another virtual thread there. You keep writing simple blocking code, one thread per task, and it scales.

**Words you'll meet below**

- **Virtual thread**: a lightweight thread scheduled by the JVM onto a small pool of carrier threads.
- **Carrier thread**: a platform thread that runs virtual threads.
- **Mount / unmount**: attaching a virtual thread to a carrier / detaching it while it waits.
- **Pinning**: a virtual thread unable to unmount while blocked (inside `synchronized` before Java 24, or native code).
- **Thread-per-request**: the classic server model of one thread handling each request from start to finish.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Lightweight threads are how Go (goroutines) and Erlang handle huge concurrency. Java's Project Loom brought the idea to the JVM without changing the programming model, which is a big shift away from reactive programming for typical I/O-bound services. Structured concurrency and scoped values are the companion features.

**In this track.** They change [pool sizing]({{ site.baseurl }}/conc/pool-sizing/) (threads stop being the scarce resource) and make [`CompletableFuture`]({{ site.baseurl }}/conc/completable-future/) chains less necessary. Pinning involves [`synchronized`]({{ site.baseurl }}/conc/synchronized/); [`ThreadLocal`]({{ site.baseurl }}/conc/scoped-values/) usage needs rethinking; [structured concurrency]({{ site.baseurl }}/conc/structured-concurrency/) organises them. The scheduler is a [fork-join pool]({{ site.baseurl }}/conc/fork-join/).

**Where it shows up.** One property in Spring Boot (`spring.threads.virtual.enabled=true`) switches Tomcat, `@Async` and scheduling to virtual threads (see [request lifecycle]({{ site.baseurl }}/boot/dispatcher-servlet/)). JDBC, HTTP clients and most libraries work unchanged.

</details>

## The idea

- Create with `Thread.ofVirtual().start(...)` or `Executors.newVirtualThreadPerTaskExecutor()`.
- **Don't pool them.** Create one per task; pooling defeats the point.
- **They help I/O-bound work**, not CPU-bound work: the number of carriers equals the cores.
- **Limit concurrency against scarce resources** with semaphores or connection pools: a million virtual threads can't share 10 database connections any faster.
- **Pinning:** on Java 21 to 23, blocking inside `synchronized` or native frames pins the carrier; use `ReentrantLock` in hot paths, and detect with `-Djdk.tracePinnedThreads=full` (21) or JFR's `jdk.VirtualThreadPinned` event. Java 24 removed pinning for `synchronized`.
- **`ThreadLocal`s** still work but cost memory with millions of threads; prefer [scoped values]({{ site.baseurl }}/conc/scoped-values/) for new code.

## In code

```yaml
spring:
  threads:
    virtual:
      enabled: true          # Tomcat request handling, @Async, @Scheduled, and more
```

```java
try (var exec = Executors.newVirtualThreadPerTaskExecutor()) {
    List<Future<Invoice>> futures = customerIds.stream()
            .map(id -> exec.submit(() -> billing.invoiceFor(id)))      // 10,000 concurrent blocking calls: fine
            .toList();
    for (var f : futures) save(f.get());
}

// still protect the scarce resource
private final Semaphore partnerLimit = new Semaphore(50);
Quote quote(Shipment s) throws InterruptedException {
    partnerLimit.acquire();
    try { return partner.quote(s); } finally { partnerLimit.release(); }
}
```

## Pitfalls & production gotchas

- **Moving the bottleneck.** Unlimited request threads now pile onto the connection pool; watch Hikari's pending-connections metric and set timeouts.
- **Pinning on Java 21** in libraries that block inside `synchronized` (some older JDBC drivers and clients); upgrade libraries or the JDK.
- **CPU-heavy tasks** on virtual threads gain nothing and can hog carriers.
- **Huge `ThreadLocal` caches** (per-thread `SimpleDateFormat`, buffers) multiply by millions of threads.
- **Thread dumps** need the JSON format to show virtual threads (see [thread dumps]({{ site.baseurl }}/jvm/thread-dumps/)).

## Interview angle

> **What problem do virtual threads solve?** Thread-per-request code running out of OS threads while mostly waiting on I/O; they make blocking cheap.
>
> **Should you pool virtual threads?** No; create one per task and limit concurrency with semaphores where resources are scarce.
>
> **What is pinning?** A virtual thread that can't unmount from its carrier while blocking (inside `synchronized` before Java 24, or in native code), which reduces scalability.

## My notes

<p class="empty">Nothing here yet.</p>

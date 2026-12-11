---
layout: concept
track: conc
n: 1
slug: threads
title: "Threads & Their Lifecycle"
gist: "A thread is an independent path of execution sharing the process's memory; creating, starting, joining and interrupting them correctly is the foundation."
layers: [service]
permalink: /conc/threads/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A program normally does one thing at a time. A **thread** lets it do several: one thread handles a web request while another sends an email and a third refreshes a cache. All threads in a JVM share the same heap, which makes passing data between them easy and getting it right hard.

In a Spring application you rarely create threads yourself; Tomcat, executors and schedulers do it. But every concurrency problem (races, deadlocks, pool exhaustion) is about threads, so it pays to know what a thread is, what states it moves through, and how to stop one politely.

**Words you'll meet below**

- **Thread**: an independent sequence of execution with its own stack, sharing the heap.
- **Platform thread**: a Java thread backed one-to-one by an operating-system thread.
- **`start()` vs `run()`**: begin a new thread / just call the method on the current thread.
- **`join()`**: wait for a thread to finish.
- **Interruption**: a cooperative request asking a thread to stop what it's doing.
- **Daemon thread**: a background thread that doesn't keep the JVM alive.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Threads are the classic unit of concurrency in operating systems and in Java, C#, C++ and Python. Alternatives include event loops (Node.js), goroutines (Go) and async/await. Java 21's [virtual threads]({{ site.baseurl }}/conc/virtual-threads/) keep the thread model but make threads cheap.

**In this track.** Everything else builds on this: shared memory brings [race conditions]({{ site.baseurl }}/conc/race-conditions/) and the [memory model]({{ site.baseurl }}/conc/memory-model/); [executors]({{ site.baseurl }}/conc/executors/) manage threads for you; [virtual threads]({{ site.baseurl }}/conc/virtual-threads/) change their cost. Thread states are exactly what [thread dumps]({{ site.baseurl }}/jvm/thread-dumps/) show.

**Where it shows up.** Tomcat's request threads (see [request lifecycle]({{ site.baseurl }}/boot/dispatcher-servlet/)), `@Async` executors, scheduled jobs, Kafka consumer threads, and every "why won't my app shut down?" caused by a non-daemon thread.

</details>

## The idea

- States: `NEW`, `RUNNABLE`, `BLOCKED`, `WAITING`, `TIMED_WAITING`, `TERMINATED`.
- `Thread.ofPlatform()` and `Thread.ofVirtual()` builders (Java 21) replace `new Thread(...)` for clarity; prefer executors in application code.
- **Interruption is cooperative:** `t.interrupt()` sets a flag; blocking methods (`sleep`, `wait`, `BlockingQueue.take`, `Future.get`) throw `InterruptedException`. Your code should stop and restore the flag if it can't propagate the exception.
- Uncaught exceptions kill the thread and go to its `UncaughtExceptionHandler` (by default printed to stderr, easy to miss).
- The JVM exits when only daemon threads remain.

## In code

```java
Thread worker = Thread.ofPlatform().name("importer").start(() -> {
    while (!Thread.currentThread().isInterrupted()) {
        try {
            Batch b = queue.take();                        // blocks; throws if interrupted
            process(b);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();            // restore the flag, then exit the loop
            return;
        }
    }
});

worker.interrupt();                                         // ask it to stop
worker.join(Duration.ofSeconds(5));                         // wait up to 5 seconds
```

## Pitfalls & production gotchas

- **Swallowing `InterruptedException`** (`catch (InterruptedException e) {}`) makes threads impossible to stop and breaks graceful shutdown.
- **Calling `run()` instead of `start()`** runs the code on the current thread.
- **Raw `new Thread` per task** in server code creates unbounded threads; use a pool or virtual threads.
- **Silent thread death.** An exception kills a background thread and nobody notices; set an `UncaughtExceptionHandler` or use executors that surface failures.
- **`Thread.stop()`** is deprecated and dangerous (it releases locks mid-update); there is no safe forced stop.

## Interview angle

> **What's the difference between `start()` and `run()`?** `start()` creates a new thread that calls `run()`; calling `run()` directly executes on the current thread.
>
> **How do you stop a thread?** Cooperatively: interrupt it and have its code check the flag or handle `InterruptedException`.
>
> **What should you do when you catch `InterruptedException`?** Propagate it, or restore the interrupt flag with `Thread.currentThread().interrupt()` and exit.

## My notes

<p class="empty">Nothing here yet.</p>

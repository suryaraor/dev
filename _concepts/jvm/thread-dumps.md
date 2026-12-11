---
layout: concept
track: jvm
n: 14
slug: thread-dumps
title: "Thread Dumps & Thread States"
gist: "A snapshot of every thread's stack shows what the app is doing right now: blocked, waiting, deadlocked or burning CPU."
layers: [container, service]
permalink: /jvm/thread-dumps/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Your service is "hung": requests time out, CPU is low, nothing in the logs. Or CPU is pegged at 100% and nobody knows why. A **thread dump** shows exactly what every thread is doing at this instant: the method it's in, the full call stack, and what it's waiting for.

It's quick, safe to take in production, and often solves the mystery in minutes: 200 request threads all waiting on the same lock, or all stuck reading from a downstream service with no timeout. Take three dumps a few seconds apart and compare them to see what's stuck versus what's moving.

**Words you'll meet below**

- **Thread dump**: the stack trace of every thread in the JVM at one moment.
- **`RUNNABLE`**: running or ready to run (including blocked in native I/O).
- **`BLOCKED`**: waiting to enter a `synchronized` block held by another thread.
- **`WAITING` / `TIMED_WAITING`**: parked or sleeping, waiting for a signal or a timeout.
- **Deadlock**: threads each holding a lock the other needs, so none can proceed.
- **Carrier thread**: a platform thread running virtual threads.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Stack snapshots are the oldest and cheapest diagnostic tool: `py-spy dump` for Python, goroutine dumps in Go, `dotnet-stack` for .NET. Combined with CPU sampling, they become profiling. Concurrency gets a full track on the roadmap.

**In this track.** Thread dumps complement [heap dumps]({{ site.baseurl }}/jvm/heap-dumps/) (memory) with a view of execution. Repeated dumps are a poor man's [profiler]({{ site.baseurl }}/jvm/profiling/); [JFR]({{ site.baseurl }}/jvm/jfr/) records lock contention continuously. Too many threads can cause [OutOfMemoryError]({{ site.baseurl }}/jvm/oom-errors/).

**Where it shows up.** Hung services, exhausted Tomcat or connection pools (see [request lifecycle]({{ site.baseurl }}/boot/dispatcher-servlet/)), deadlocks from [pessimistic locking]({{ site.baseurl }}/jpa/pessimistic-locking/) or `synchronized` code, and runaway CPU loops.

</details>

## The idea

- Take dumps with `jcmd <pid> Thread.print` (or `jstack`, or `kill -3`, which prints to stdout). Safe in production; a brief safepoint.
- Take **three, five to ten seconds apart**. A thread in the same place each time is stuck; different places mean progress.
- The JVM detects and reports **monitor deadlocks** at the end of the dump.
- **High CPU:** find the busy OS thread (`top -H`), convert its id to hex, and match `nid=0x...` in the dump. Or use a profiler.
- **Virtual threads** don't appear in the classic dump; use `jcmd <pid> Thread.dump_to_file -format=json out.json`.

## In code

```bash
jcmd <pid> Thread.print > dump1.txt; sleep 5; jcmd <pid> Thread.print > dump2.txt
grep -c 'java.lang.Thread.State: BLOCKED' dump1.txt
jcmd <pid> Thread.dump_to_file -format=json /tmp/threads.json      # includes virtual threads
```

```text
"http-nio-8080-exec-37" #92 daemon prio=5 tid=0x... nid=0x5f waiting on condition
   java.lang.Thread.State: TIMED_WAITING (parking)
        at jdk.internal.misc.Unsafe.park(Native Method)
        at com.zaxxer.hikari.pool.HikariPool.getConnection(HikariPool.java:181)
        at org.springframework.jdbc.datasource.DataSourceUtils.getConnection(...)
        at com.acme.order.OrderService.place(OrderService.java:58)
```

Two hundred threads looking like this means the connection pool is exhausted: look for transactions that hold connections too long.

## Pitfalls & production gotchas

- **One dump isn't enough** to tell stuck from busy.
- **`RUNNABLE` in socket read** isn't using CPU; it's waiting on the network, usually a missing timeout.
- **Thread names matter.** Name your pools (`ThreadFactory` or `TaskExecutor` prefix) so dumps are readable.
- **Lock-ordering deadlocks** with `ReentrantLock` aren't always reported; look for threads waiting on each other's locks.
- **Huge dumps** with thousands of threads point to a thread leak by themselves.

## Interview angle

> **How do you diagnose a hung Java application?** Take several thread dumps a few seconds apart and look for threads stuck in the same frames: locks, pool waits, network reads.
>
> **`BLOCKED` vs `WAITING`?** `BLOCKED` is waiting to acquire a monitor; `WAITING` is parked or in `wait()`/`join()` until signalled.
>
> **How do you find which thread is using CPU?** `top -H` for the native thread id, convert to hex, and match `nid` in a thread dump; or use a sampling profiler.

## My notes

<p class="empty">Nothing here yet.</p>

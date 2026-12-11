---
layout: concept
track: jvm
n: 13
slug: oom-errors
title: "The Kinds of OutOfMemoryError"
gist: "The message after \"OutOfMemoryError:\" tells you which memory area ran out, and therefore where to look."
layers: [container]
permalink: /jvm/oom-errors/
---

<div class="intro" markdown="1">

**New to this? Start here.**

`OutOfMemoryError` sounds like one problem, but the text after the colon tells you which of several memory areas ran out, and each has a different cause and fix. "Java heap space" points at objects; "Metaspace" at classes; "unable to create native thread" at threads or OS limits; "Direct buffer memory" at off-heap buffers.

And sometimes there's no Java error at all: the container just disappears with exit code 137, because the operating system killed it for exceeding its memory limit. Telling these cases apart is the first step in any memory incident.

**Words you'll meet below**

- **`OutOfMemoryError`**: an `Error` thrown when the JVM can't satisfy an allocation.
- **GC overhead limit**: the JVM gave up because it spent over 98% of time collecting for little gain.
- **Native thread**: an OS thread backing a platform Java thread.
- **OOM killer**: the Linux kernel mechanism that kills processes exceeding memory limits.
- **Exit code 137**: a process killed by `SIGKILL`, usually the OOM killer in containers.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Memory exhaustion is one of the most common causes of service crashes in any language. Containers add a second layer of limits outside the runtime's control, which is why JVM container awareness and careful sizing matter so much in cloud deployments.

**In this track.** Each message maps to an area from [memory areas]({{ site.baseurl }}/jvm/memory-areas/). Heap exhaustion usually means a [leak]({{ site.baseurl }}/jvm/memory-leaks/) or too small a heap, found with a [heap dump]({{ site.baseurl }}/jvm/heap-dumps/). Exit 137 is a [container sizing]({{ site.baseurl }}/jvm/containers/) problem.

**Where it shows up.** Incident tickets, Kubernetes pod restarts with reason `OOMKilled`, and batch jobs that load whole tables into memory.

</details>

## The idea

| Message | Area | Typical causes | First steps |
|---|---|---|---|
| `Java heap space` | Heap | Leak, huge query result, too small `-Xmx` | Heap dump; check post-GC trend |
| `GC overhead limit exceeded` | Heap | Heap almost full of live data | Same as above |
| `Metaspace` | Class metadata | Class-loader leak, runtime class generation | Class loader stats; cap metaspace |
| `unable to create native thread` | OS threads | Thread leak, unbounded pools, `ulimit`/pid limits | Thread dump; count threads |
| `Direct buffer memory` | Off-heap NIO | Netty or NIO buffers not released | Buffer pool metrics; leak detector |
| `Requested array size exceeds VM limit` | Heap | Allocating an array near 2^31 elements | Fix the code |
| *(no error, exit 137)* | Whole process | Heap plus native memory over the container limit | Lower heap %, NMT |

After an `OutOfMemoryError`, the JVM is in an unknown state; prefer `-XX:+ExitOnOutOfMemoryError` and let the orchestrator restart it.

## In code

```bash
java -XX:MaxRAMPercentage=75 \
     -XX:MaxMetaspaceSize=256m \
     -XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/dumps \
     -XX:+ExitOnOutOfMemoryError -jar app.jar

kubectl describe pod shop-7d9f | grep -A3 "Last State"     # Reason: OOMKilled, Exit Code: 137
jcmd <pid> Thread.print | grep -c '^"'                       # how many threads?
```

A common heap killer, and its fix:

```java
List<Order> all = orders.findAll();                       // 4 million rows into memory
// instead: page or stream
try (Stream<Order> s = orders.streamAllBy()) { s.forEach(this::export); }   // with fetch size + clear()
```

## Pitfalls & production gotchas

- **Catching `OutOfMemoryError`** and carrying on leaves the app half-broken; exit and restart.
- **Raising `-Xmx` first.** If it's a leak, a bigger heap only delays the crash.
- **Exit 137 with a heap dump setting** produces no dump, because the kernel kills the process; look at native memory and the heap percentage instead.
- **Thread OOMs** often come from creating a new `ExecutorService` per request and never shutting it down.

## Interview angle

> **What's the difference between "Java heap space" and "Metaspace" OOMs?** The first is too many live objects; the second too much class metadata, often a class-loader leak.
>
> **A pod restarts with exit code 137 and no Java error. What happened?** The kernel OOM-killed it for exceeding the container memory limit; total JVM memory, not just heap, is too high.
>
> **What should a JVM do after an `OutOfMemoryError`?** Write a heap dump and exit, so it restarts cleanly.

## My notes

<p class="empty">Nothing here yet.</p>

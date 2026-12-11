---
layout: concept
track: jvm
n: 7
slug: zgc
title: "ZGC & Low-Latency Collectors"
gist: "Concurrent compaction keeps pauses under a millisecond regardless of heap size, at some cost in CPU and memory."
layers: [container]
permalink: /jvm/zgc/
---

<div class="intro" markdown="1">

**New to this? Start here.**

For most services, G1's pauses of tens of milliseconds are fine. For some they aren't: trading systems, real-time bidding, APIs with strict p99 latency targets, or services with huge heaps where even G1's pauses grow.

**ZGC** does almost all of its work concurrently, *including moving objects*, so pauses stay below a millisecond whether the heap is 1 GB or 1 TB. Since Java 21 it's **generational** too, which fixes its earlier weakness with high allocation rates. **Shenandoah** (in Red Hat and some other builds) takes a similar approach.

**Words you'll meet below**

- **Concurrent compaction**: moving live objects while the application is running.
- **Load barrier**: a small check on every reference load that lets the application cooperate with the moving GC.
- **Colored pointers**: ZGC's use of spare bits in references to track GC state.
- **Generational ZGC**: ZGC with young and old generations (Java 21, the only mode from Java 23).
- **Allocation stall**: the application waiting because the GC can't free memory fast enough.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Pause-less collection used to require specialist JVMs (Azul's C4). ZGC and Shenandoah brought it to OpenJDK, part of a broad shift: Go, .NET and the JVM all now treat latency as the main GC metric for servers. The cost moves from pauses to barriers and extra CPU.

**In this track.** It builds on [GC fundamentals]({{ site.baseurl }}/jvm/gc-basics/) and is the main alternative to [G1]({{ site.baseurl }}/jvm/g1/); choosing between them is the first decision in [GC tuning]({{ site.baseurl }}/jvm/gc-tuning/). It needs headroom in [container memory]({{ site.baseurl }}/jvm/containers/).

**Where it shows up.** Latency-sensitive APIs, large in-memory caches and data grids, and any service whose p99 latency graph shows spikes that line up with GC pauses.

</details>

## The idea

- Enable with `-XX:+UseZGC` (plus `-XX:+ZGenerational` on Java 21 and 22; generational is the default and only mode from 23).
- Pauses are short and constant because only root scanning happens with threads stopped; marking, relocation and reference fixing are concurrent.
- **Trade-offs:** a few percent more CPU from barriers, and the heap needs headroom so the GC can keep up; if it can't, threads stall on allocation instead of pausing.
- Size the heap generously (`-Xmx`), and optionally `-XX:SoftMaxHeapSize` so ZGC tries to stay below a soft limit.

## In code

```bash
java -XX:+UseZGC -XX:+ZGenerational -Xmx8g -Xlog:gc:file=gc.log -jar app.jar   # Java 21
```

```text
[gc] GC(42) Major Collection (Proactive) 3210M(39%)->1480M(18%) 0.412s
[gc,phases] GC(42) Y: Pause Mark Start 0.021ms
[gc,phases] GC(42) Y: Pause Mark End 0.034ms
[gc,phases] GC(42) Y: Pause Relocate Start 0.018ms
```

The collection takes 0.4 seconds, but the application is only paused for a few hundredths of a millisecond at a time.

## Pitfalls & production gotchas

- **Allocation stalls** (`Allocation Stall` in logs) mean the heap is too small for the allocation rate; give it more memory.
- **Non-generational ZGC on Java 21** (the default there) struggles with high allocation rates; turn on generational mode.
- **Expecting throughput gains.** ZGC trades some throughput for latency; batch jobs usually do better on G1 or Parallel.
- **Small containers.** With a 512 MB heap and 1 CPU, ZGC's concurrent threads compete with the application; G1 is usually the better choice.

## Interview angle

> **How does ZGC keep pauses under a millisecond?** It does marking and relocation concurrently, using load barriers and colored pointers to let threads handle moved objects.
>
> **When would you choose ZGC over G1?** When tail latency matters more than raw throughput, or heaps are very large.
>
> **What's the cost?** Some extra CPU and memory headroom; if the collector falls behind, allocation stalls.

## My notes

<p class="empty">Nothing here yet.</p>

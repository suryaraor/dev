---
layout: concept
track: jvm
n: 5
slug: gc-basics
title: "Garbage Collection Fundamentals"
gist: "The GC finds objects no longer reachable from the roots and reclaims them; most objects die young, so the heap is split by age."
layers: [container]
permalink: /jvm/gc-basics/
---

<div class="intro" markdown="1">

**New to this? Start here.**

In Java you create objects with `new` but never delete them. The **garbage collector** does that: it periodically works out which objects can no longer be reached from your running code, and frees their memory.

The key insight behind modern collectors is that **most objects die young**: request objects, temporary strings, iterator objects live for milliseconds. So the heap is split into a **young** area, collected often and cheaply, and an **old** area for long-lived objects, collected rarely. The trade-offs every collector juggles are throughput, pause times and memory overhead.

**Words you'll meet below**

- **Reachability**: an object is live if a chain of references leads to it from a GC root.
- **GC roots**: starting points such as thread stacks, static fields and JNI references.
- **Generational hypothesis**: most objects die young.
- **Minor / major / full GC**: collecting the young generation / the old generation / everything.
- **Stop-the-world pause**: a period when all application threads are halted for the GC.
- **Throughput vs latency**: the share of time spent running your code vs the length of pauses.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Garbage collection dates back to Lisp (1959) and is now standard in Java, C#, Go, JavaScript and Python. Each runtime picks different trade-offs: Go optimises for short pauses, the JVM offers several collectors to choose from. The algorithms rest on [graph](https://suryarao.in/msds/ds/graphs/) traversal from the roots, the same [BFS/DFS](https://suryarao.in/msds/ds/bfs-dfs/) ideas applied to the object graph.

**In this track.** The concrete collectors are [G1]({{ site.baseurl }}/jvm/g1/) (the default) and [ZGC]({{ site.baseurl }}/jvm/zgc/); [tuning]({{ site.baseurl }}/jvm/gc-tuning/) is mostly choosing and sizing. When objects stay reachable by mistake, you have a [memory leak]({{ site.baseurl }}/jvm/memory-leaks/). The heap layout is in [memory areas]({{ site.baseurl }}/jvm/memory-areas/).

**Where it shows up.** Latency spikes (p99 response times), CPU spent in GC, heap usage graphs with a sawtooth pattern, and `OutOfMemoryError: GC overhead limit exceeded`.

</details>

## The idea

- **Mark:** trace from the roots and mark everything reachable.
- **Sweep or copy:** reclaim unmarked memory. Copying collectors move live objects into a fresh area, which also **compacts** (no fragmentation) and makes allocation a fast pointer bump.
- **Young collection:** new objects go to *eden*; survivors are copied to *survivor* spaces and, after enough collections, **promoted** to the old generation. Because few objects survive, young GCs are cheap.
- **Old collection:** larger, done concurrently (mostly alongside the application) by modern collectors.
- **Write barriers / remembered sets** track old-to-young references so the young generation can be collected without scanning the old.

Collectors in the JDK: **Serial** (single thread, small heaps), **Parallel** (max throughput, longer pauses), **G1** (default, balanced), **ZGC** (sub-millisecond pauses), **Shenandoah** (low pause, in some builds).

## In code

```bash
java -Xlog:gc:file=gc.log:time,uptime,level,tags -jar app.jar    # unified GC logging (Java 9+)
jcmd <pid> GC.run                # request a full GC (diagnostics only)
jstat -gc <pid> 1s
```

```text
[12.345s][info][gc] GC(41) Pause Young (Normal) (G1 Evacuation Pause) 512M->140M(1024M) 8.213ms
[55.210s][info][gc] GC(97) Pause Young (Concurrent Start) (G1 Humongous Allocation) 860M->420M(1024M) 14.9ms
```

Read it as: before → after (heap size), and the pause length.

## Pitfalls & production gotchas

- **`System.gc()` calls** in code or libraries trigger full collections; disable with `-XX:+DisableExplicitGC` if a library abuses it.
- **High allocation rates** (millions of short-lived objects per second) cost CPU even when pauses are short; reduce allocation in hot paths.
- **Large objects** (big arrays, huge strings) bypass the young generation in G1 as "humongous" objects and can fragment the heap.
- **Tuning by folklore.** Old flags copied from blog posts (`-XX:NewRatio`, CMS options) often hurt modern collectors.
- **Finalizers** delay collection and are deprecated for removal; use `Cleaner` or try-with-resources.

## Interview angle

> **How does the GC decide an object is garbage?** It's unreachable from any GC root (thread stacks, statics, JNI handles).
>
> **Why is the heap generational?** Most objects die young, so frequent cheap young collections reclaim most garbage while rarely touching long-lived data.
>
> **What is a stop-the-world pause?** A phase where all application threads are suspended so the collector can work safely.

## My notes

<p class="empty">Nothing here yet.</p>

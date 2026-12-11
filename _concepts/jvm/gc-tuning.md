---
layout: concept
track: jvm
n: 8
slug: gc-tuning
title: "GC Tuning & Reading GC Logs"
gist: "Pick a collector, size the heap from the live set, read the logs, and change one thing at a time."
layers: [container]
permalink: /jvm/gc-tuning/
---

<div class="intro" markdown="1">

**New to this? Start here.**

GC tuning has a reputation for black magic: dozens of flags, conflicting advice. In practice, modern collectors tune themselves well, and most improvements come from three decisions: **which collector**, **how big the heap**, and **how much garbage your code creates**.

The method matters more than the flags. Turn on GC logging, look at pause times, frequency and how much memory is still live after collections, form a hypothesis, change one setting, and measure again under realistic load.

**Words you'll meet below**

- **Live set**: memory still in use after a full collection; the real data your app holds.
- **Allocation rate**: how fast the app creates new objects (MB per second).
- **GC overhead**: the share of CPU time spent in garbage collection.
- **Promotion rate**: how fast objects move from young to old generation.
- **Heap headroom**: free space beyond the live set that lets the GC work efficiently.
- **GCeasy / GCViewer**: tools that analyse GC logs.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Performance tuning everywhere follows the same loop: measure, hypothesise, change one variable, measure again. For the JVM, the classic mistake is cargo-culting flags from old blog posts written for collectors that no longer exist (CMS was removed in Java 14).

**In this track.** It applies [GC fundamentals]({{ site.baseurl }}/jvm/gc-basics/) to [G1]({{ site.baseurl }}/jvm/g1/) and [ZGC]({{ site.baseurl }}/jvm/zgc/). Allocation comes from your code and [object layout]({{ site.baseurl }}/jvm/object-layout/); a growing live set means a possible [memory leak]({{ site.baseurl }}/jvm/memory-leaks/). In containers, heap sizing interacts with [memory limits]({{ site.baseurl }}/jvm/containers/).

**Where it shows up.** p99 latency investigations, cost reduction (smaller instances), and capacity planning for a service whose traffic is about to double.

</details>

## The idea

1. **Choose:** G1 by default; ZGC for strict latency or very large heaps; Parallel for batch throughput; Serial for tiny containers (one CPU, under about 1 GB).
2. **Size the heap:** roughly 3 to 4 times the live set for G1. Set `-Xms` equal to `-Xmx` (or use `MaxRAMPercentage` and `InitialRAMPercentage`) for stable services.
3. **Measure:** pause time distribution, GC frequency, live set after old collections, GC CPU overhead (aim for under 5%).
4. **Fix the cause:** too much allocation (reduce it in hot code), too much live data (smaller caches, streaming), or too small a heap.
5. **Only then** consider collector-specific flags like `MaxGCPauseMillis`.

Expose GC metrics through Micrometer (`jvm.gc.pause`, `jvm.memory.used`) so dashboards show them next to latency.

## In code

```bash
java -XX:MaxRAMPercentage=75 -XX:InitialRAMPercentage=75 \
     -Xlog:gc*,safepoint:file=/logs/gc-%p.log:time,uptime,level,tags:filecount=5,filesize=20m \
     -jar app.jar
```

```text
symptom                                  likely cause                   first fix
frequent young GCs, short pauses         high allocation rate           reduce allocation; larger young gen (more heap)
old gen grows steadily, never drops      leak or growing cache          heap dump, find retainers
periodic long full GCs                   live set near heap size        more heap or less live data
long pauses with small heap changes      safepoint or humongous issues  check safepoint logs, large arrays
```

## Pitfalls & production gotchas

- **Tuning without load.** GC behaviour on an idle staging box says nothing about production; replay realistic traffic.
- **Changing many flags at once** makes it impossible to know what helped.
- **Ignoring safepoint time.** Pauses can come from non-GC safepoints (biased-lock revocation in old JDKs, thread dumps, deoptimisation); log `safepoint` too.
- **Heap too large "just in case"** makes each collection more expensive for some collectors and wastes money.
- **Not logging GC in production.** Logging is cheap; turn it on before you need it.

## Interview angle

> **How would you approach a GC-related latency problem?** Enable GC logs, correlate pauses with latency spikes, check live set and allocation rate, then size the heap or reduce allocation, and consider ZGC if pauses must be tiny.
>
> **What heap size should a service have?** Enough for the live set with headroom (3 to 4 times for G1), within the container limit minus native memory.
>
> **Why set `-Xms` equal to `-Xmx`?** Avoids heap resizing pauses and makes memory use predictable in containers.

## My notes

<p class="empty">Nothing here yet.</p>

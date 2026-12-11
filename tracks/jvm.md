---
layout: track
slug: jvm
title: "JVM Internals & Performance"
permalink: /jvm/
---

## Why this track

Most of the time the JVM just works, and that's exactly why it's hard when it doesn't. A pod is OOM-killed with plenty of heap free, p99 latency spikes every few minutes, CPU sits at 100% with nothing in the logs, the first requests after a deploy are slow. This track explains what the JVM is doing under your code (class loading, memory, garbage collection, the JIT) and gives you the tools to see it: GC logs, heap and thread dumps, Flight Recorder, async-profiler, JMH and `jcmd`.

### At a glance

| | |
|---|---|
| Version | HotSpot, Java 21 (G1 default, generational ZGC available) |
| Prerequisites | The [Modern Java](../java/) track; comfort with a Linux shell |
| Most useful page in an incident | [jcmd & the diagnostic toolbox](diagnostic-tools/) |

### Track map

**1 · How the JVM runs your code**: [Architecture, bytecode & HotSpot](jvm-architecture/) · [Class loading](class-loading/) · [The JIT & warm-up](jit/)

**2 · Memory**: [Heap, stacks & metaspace](memory-areas/) · [Object layout & footprint](object-layout/) · [Reference types](reference-types/)

**3 · Garbage collection**: [GC fundamentals](gc-basics/) · [G1](g1/) · [ZGC](zgc/) · [Tuning & GC logs](gc-tuning/)

**4 · When things go wrong**: [Memory leaks](memory-leaks/) · [Heap dumps](heap-dumps/) · [OutOfMemoryError kinds](oom-errors/) · [Thread dumps](thread-dumps/)

**5 · Measuring & running in production**: [JFR & Mission Control](jfr/) · [Profiling & flame graphs](profiling/) · [JMH benchmarks](benchmarking/) · [The JVM in containers](containers/) · [Startup: CDS, CRaC, native](startup/) · [jcmd toolbox](diagnostic-tools/)

## My notes

<p class="empty">Nothing here yet.</p>

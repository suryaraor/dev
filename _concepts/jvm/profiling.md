---
layout: concept
track: jvm
n: 16
slug: profiling
title: "Profiling with async-profiler & Flame Graphs"
gist: "Sample where CPU time, allocations and lock waits go, and read the result as a flame graph."
layers: [container, service]
permalink: /jvm/profiling/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Guessing where code is slow is usually wrong. A **profiler** measures it: it samples running threads many times per second and records their stacks, so methods that appear in many samples are where the time goes.

**async-profiler** is the most popular profiler for production Java: low overhead, accurate, and able to see native and kernel frames too. Its output is usually a **flame graph**: stacked bars where width is time, so the widest bars at the top are the hot spots. The same tool can profile allocations, lock contention and wall-clock time (including waiting).

**Words you'll meet below**

- **Sampling profiler**: records stacks at intervals instead of instrumenting every call.
- **Flame graph**: a visualisation of sampled stacks; width is proportion of samples.
- **CPU vs wall-clock profiling**: time on CPU / elapsed time including waiting on I/O and locks.
- **Allocation profiling**: sampling where objects are allocated.
- **Safepoint bias**: inaccuracy in profilers that can only sample at JVM safepoints.
- **Continuous profiling**: profiling a fleet all the time at low rates.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Flame graphs (Brendan Gregg, 2011) became the standard visual language for profiles across languages: perf for Linux, py-spy for Python, pprof for Go. Continuous profiling platforms (Pyroscope, Parca, Datadog) now collect them from production all the time.

**In this track.** Profiling is the precise version of repeated [thread dumps]({{ site.baseurl }}/jvm/thread-dumps/), and complements [JFR]({{ site.baseurl }}/jvm/jfr/). Allocation profiles point at code driving [GC]({{ site.baseurl }}/jvm/gc-tuning/) work. To check whether a fix helped, use [benchmarks]({{ site.baseurl }}/jvm/benchmarking/) or load tests.

**Where it shows up.** CPU spikes, slow endpoints, high GC caused by allocation hot spots, and surprises like most of a request's CPU going to JSON serialisation or logging.

</details>

## The idea

- **CPU mode** (`-e cpu`) for "what burns CPU"; **wall mode** (`-e wall`) for "where does a request spend its time", including waiting; **alloc** for allocation hot spots; **lock** for contention.
- Read a flame graph bottom-up: the bottom is the thread entry point, the top frames are where time is actually spent. Look for wide plateaus.
- Profile **under realistic load**; an idle service shows nothing useful.
- In Kubernetes, async-profiler can be run inside the container (it needs the JDK's attach mechanism and sometimes `perf_event` permissions).
- IntelliJ IDEA's profiler uses async-profiler and JFR under the hood for local work.

## In code

```bash
# 30 seconds of CPU profiling, as an interactive HTML flame graph
asprof -d 30 -e cpu -f /tmp/cpu.html <pid>

# where do requests wait? (wall-clock, only request threads)
asprof -d 30 -e wall -t --include 'http-nio-*' -f /tmp/wall.html <pid>

# allocation hot spots
asprof -d 30 -e alloc -f /tmp/alloc.html <pid>
```

```text
reading a CPU flame graph (widths are % of samples):
  OrderController.list .......................................... 100%
    OrderService.search .......................................... 96%
      ObjectMapper.writeValueAsString ............................. 41%   <- serialising huge DTOs
      OrderRepository.findByStatus ................................ 30%
      String.format (in a debug log, level is off) ................ 18%   <- formatting before the level check
```

## Pitfalls & production gotchas

- **Profiling the wrong mode.** CPU mode shows nothing for a request that's slow because it waits on the database; use wall mode.
- **Logging hot spots.** String building for disabled log levels; use parameterised logging (`log.debug("x {}", y)`).
- **Over-optimising cold code.** Only the wide bars matter.
- **Container permissions.** Restricted `perf_event_paranoid` settings limit native stacks; async-profiler falls back to less detailed modes.
- **Profiling a different build** or data volume than production gives misleading results.

## Interview angle

> **How would you find why an endpoint is slow?** Wall-clock profile under load (or traces) to see waiting vs computing, then CPU and allocation profiles for the compute part.
>
> **How do you read a flame graph?** Width is the share of samples; look for wide frames near the top, where time is spent directly.
>
> **What is safepoint bias?** Profilers that sample only at safepoints miss time spent between them; async-profiler and JFR avoid it.

## My notes

<p class="empty">Nothing here yet.</p>

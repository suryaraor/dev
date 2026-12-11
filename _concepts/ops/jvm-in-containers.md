---
layout: concept
track: ops
n: 3
slug: jvm-in-containers
title: "The JVM in Containers: Memory, CPU & Startup"
gist: "The JVM reads cgroup limits; size the heap as a percentage, leave room for non-heap memory, and understand how CPU limits affect GC and thread pools."
layers: [container]
permalink: /ops/jvm-in-containers/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A container with a 1 GB memory limit gets killed by the kernel (**OOMKilled**) the moment its total memory use exceeds 1 GB, with no Java exception and no heap dump. And the JVM uses much more than its heap: metaspace, thread stacks, code cache, direct buffers, GC structures. Set `-Xmx1g` in a 1 GB container and it will eventually be killed.

Modern JVMs are container-aware: they read cgroup limits for memory and CPU. The usual approach is to size the heap as a **percentage** of the container limit (`-XX:MaxRAMPercentage=75`), leaving headroom for everything else. CPU limits matter too: the JVM uses the number of available CPUs to size GC threads, `ForkJoinPool`s and default pools, and Kubernetes CPU throttling can cause latency spikes.

**Words you'll meet below**

- **Container awareness**: the JVM reading cgroup memory and CPU limits (default since JDK 10).
- **`MaxRAMPercentage`**: maximum heap as a percentage of available memory.
- **Non-heap memory**: metaspace, code cache, thread stacks, direct and mapped buffers, GC overhead.
- **OOMKilled**: the kernel killing a container that exceeds its memory limit.
- **CPU throttling**: a container paused when it exceeds its CPU quota within a period.
- **`activeProcessorCount`**: the CPU count the JVM believes it has.
- **Native Memory Tracking (NMT)**: JVM feature reporting non-heap memory use.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Early JVMs ignored cgroups and sized themselves for the whole host, causing many OOMKills; JDK 8u191 and JDK 10 fixed this. Startup time and memory have become competitive concerns in containers, driving GraalVM native images, CRaC and Project Leyden's AOT cache.

**In this track.** Limits are set in [Kubernetes resources]({{ site.baseurl }}/ops/resources-autoscaling/); probes must tolerate JVM [startup time]({{ site.baseurl }}/ops/probes/); images come from [building images]({{ site.baseurl }}/ops/dockerfile-java/). Background is in the JVM track: [the JVM in containers]({{ site.baseurl }}/jvm/containers/), [memory areas]({{ site.baseurl }}/jvm/memory-areas/), [GC tuning]({{ site.baseurl }}/jvm/gc-tuning/) and [startup]({{ site.baseurl }}/jvm/startup/).

**Where it shows up.** OOMKilled pods with no Java error, p99 spikes from CPU throttling, slow startup failing liveness probes, and right-sizing for cloud cost.

</details>

## The idea

- **Heap as a percentage**: `-XX:MaxRAMPercentage=70..80` for typical services; lower if you use lots of threads, direct buffers or off-heap caches.
- **Measure non-heap** with NMT (`-XX:NativeMemoryTracking=summary`, `jcmd <pid> VM.native_memory`) and container metrics.
- **Memory request = limit** for JVM services (predictable, avoids being killed under node pressure).
- **CPU:** avoid very low CPU limits (below 1–2 cores) for JVMs; GC and JIT need CPU at startup. Many teams set CPU requests but no CPU limit to avoid throttling.
- **GC choice:** G1 by default; with under 2 CPUs and small heaps the JVM may pick Serial GC, fine for small services.
- **Startup:** CDS / AOT cache, lazy initialisation where sensible, and a startup probe so Kubernetes waits.
- **Heap dumps on OOM** to a mounted volume for diagnosis (`-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/dumps`).

## In code

```yaml
# Kubernetes container spec
resources:
  requests: { memory: "1Gi", cpu: "1" }
  limits:   { memory: "1Gi" }             # no CPU limit: avoid throttling; memory limit = request
env:
  - name: JAVA_TOOL_OPTIONS
    value: >-
      -XX:MaxRAMPercentage=75
      -XX:+ExitOnOutOfMemoryError
      -XX:NativeMemoryTracking=summary
      -Xss512k
```

```bash
# inside the container: what does the JVM think it has?
java -XX:+PrintFlagsFinal -version | grep -E 'MaxHeapSize|ActiveProcessorCount|UseG1GC|UseSerialGC'
jcmd 1 VM.native_memory summary          # heap vs non-heap breakdown
cat /sys/fs/cgroup/memory.max            # the cgroup v2 limit
cat /sys/fs/cgroup/cpu.stat              # nr_throttled / throttled_usec
```

## Pitfalls & production gotchas

- **`-Xmx` equal to the container limit**, guaranteeing OOMKills.
- **Thousands of platform threads** each with a 1 MB stack, eating non-heap memory.
- **Tiny CPU limits** making startup take minutes and causing GC pauses under throttling.
- **No heap dump path** on a writable volume, so OOM diagnosis is impossible.
- **Liveness probes killing slow-starting JVMs** in a restart loop.

## Interview angle

> **Why does a Java container get OOMKilled without an OutOfMemoryError?** Total process memory (heap plus metaspace, stacks, buffers, code cache) exceeded the container limit, and the kernel killed it.
>
> **How do you size the JVM heap in a container?** As a percentage of the container memory limit (for example 75%), leaving room for non-heap memory, verified with NMT and metrics.
>
> **How do CPU limits affect Java services?** They cap CPU per period; throttling causes latency spikes and slow startup, and the JVM sizes GC and thread pools from the CPU count it sees.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: jvm
n: 17
slug: containers
title: "The JVM in Containers"
gist: "Container-aware heap and CPU sizing, the headroom native memory needs, and how CPU limits slow the GC and JIT."
layers: [container]
permalink: /jvm/containers/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Older JVMs looked at the host machine to decide heap size and thread counts, so a JVM in a 1 GB container on a 64 GB server would happily plan for a 16 GB heap and get killed. Modern JVMs (Java 10+, backported to 8u191) are **container-aware**: they read the container's memory and CPU limits.

Even so, the defaults are conservative (a quarter of memory for the heap) and CPU limits have side effects: fewer GC and JIT threads, throttling, slower warm-up. A few settings make Java behave well in Kubernetes.

**Words you'll meet below**

- **cgroups**: the Linux feature containers use to limit memory and CPU.
- **`MaxRAMPercentage`**: heap size as a percentage of the container memory limit.
- **`ActiveProcessorCount`**: how many CPUs the JVM believes it has.
- **CPU throttling**: the kernel pausing a container that used up its CPU quota for the period.
- **Requests vs limits**: Kubernetes' guaranteed resources vs the maximum allowed.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Containers changed the deployment unit from a big VM to many small processes with hard limits. Every runtime had to adapt (Go's `GOMAXPROCS`, .NET's container awareness). The JVM's adaptive machinery (GC threads, JIT threads, heap sizing) depends on knowing its real resources.

**In this track.** Sizing must account for all [memory areas]({{ site.baseurl }}/jvm/memory-areas/), not just the heap, or you get [exit 137]({{ site.baseurl }}/jvm/oom-errors/). CPU limits affect [GC]({{ site.baseurl }}/jvm/gc-tuning/) threads and [JIT]({{ site.baseurl }}/jvm/jit/) warm-up, and therefore [startup]({{ site.baseurl }}/jvm/startup/).

**Where it shows up.** Kubernetes manifests, OOMKilled pods, slow startup on 0.5-CPU pods, and latency spikes caused by CFS throttling rather than the application. See also [packaging]({{ site.baseurl }}/boot/packaging-startup/) for images.

</details>

## The idea

- **Memory:** set `-XX:MaxRAMPercentage=70` to `75` (and `InitialRAMPercentage` to the same for stable services), leaving the rest for non-heap memory. Don't hard-code `-Xmx` in images that run with different limits.
- **CPU:** the JVM derives its processor count from the CPU limit (or quota). With under 2 CPUs, it picks the Serial GC; give services at least 2 CPUs or set the GC explicitly.
- **Throttling:** a 1-CPU limit with a burst of GC and JIT threads gets throttled in 100 ms periods, causing latency spikes. Many teams set CPU *requests* but no CPU *limits* for JVM services.
- **Base images:** use a JRE image (`eclipse-temurin:21-jre`), run as non-root, and put options in `JAVA_TOOL_OPTIONS` so they're picked up regardless of the entrypoint.

## In code

```yaml
# Kubernetes deployment excerpt
resources:
  requests: { cpu: "1",   memory: "1Gi" }
  limits:   {             memory: "1Gi" }     # no CPU limit: avoid throttling
env:
  - name: JAVA_TOOL_OPTIONS
    value: >-
      -XX:MaxRAMPercentage=75 -XX:InitialRAMPercentage=75
      -XX:+ExitOnOutOfMemoryError -XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/dumps
```

```bash
# what does the JVM think it has?
kubectl exec shop-7d9f -- java -XX:+PrintFlagsFinal -version | grep -E 'MaxHeapSize|ActiveProcessorCount|Use.*GC '
kubectl exec shop-7d9f -- cat /sys/fs/cgroup/cpu.stat     # nr_throttled > 0 means CPU throttling
```

## Pitfalls & production gotchas

- **`-Xmx` equal to the limit** gets the pod OOM-killed.
- **Serial GC surprise** in small pods: one CPU makes the JVM choose Serial; fine for tiny services, bad for latency-sensitive ones.
- **Throttling looks like slowness** in the app; check `nr_throttled` before blaming code.
- **Old JDK 8 builds** before 8u191 ignore container limits.
- **Memory requests below limits** let the scheduler overpack nodes; for JVMs, set memory request equal to limit.

## Interview angle

> **How do you size a JVM heap in a container?** As a percentage of the container limit (`MaxRAMPercentage` around 75), leaving room for metaspace, stacks, code cache and direct memory.
>
> **Why can CPU limits hurt Java services?** The JVM sizes GC and JIT threads from them, and CFS throttling pauses the whole process when the quota is used.
>
> **Why does a JVM in a one-CPU container use the Serial GC?** Ergonomics treat machines with under 2 CPUs or under about 1.8 GB as clients and pick Serial.

## My notes

<p class="empty">Nothing here yet.</p>

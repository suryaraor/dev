---
layout: concept
track: jvm
n: 20
slug: diagnostic-tools
title: "jcmd & the JDK Diagnostic Toolbox"
gist: "One command-line tool to inspect a running JVM: flags, heap, threads, GC, JFR, native memory and more."
layers: [container]
permalink: /jvm/diagnostic-tools/
---

<div class="intro" markdown="1">

**New to this? Start here.**

When a production JVM misbehaves, you need answers without restarting it. The JDK ships a set of command-line tools for this, and **`jcmd`** is the Swiss Army knife: it attaches to a running Java process and can print its flags, system properties, thread dump, heap histogram, native memory use, start or dump a flight recording, and more.

Knowing a dozen `jcmd` commands, plus `jstat` for live GC numbers, gets you through most incidents. In containers you run them with `kubectl exec`, which is one reason some teams ship a JDK (not just a JRE) or attach a debug sidecar.

**Words you'll meet below**

- **`jcmd`**: sends diagnostic commands to a running JVM.
- **`jstat`**: prints GC and class-loading statistics at intervals.
- **Attach API**: the mechanism tools use to connect to a running JVM (same user, same namespace).
- **`jps`**: lists Java processes on the machine.
- **Ephemeral container**: a temporary debug container added to a running Kubernetes pod.
- **JMX**: Java Management Extensions, the older remote management interface.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Every runtime has an operator's toolkit: `dotnet-counters` and `dotnet-dump` for .NET, `pprof` for Go, `perf` and `strace` for Linux generally. In the cloud these increasingly feed observability platforms, but direct inspection is still the fastest way to answer "what is this process doing right now?".

**In this track.** `jcmd` is the front door to [thread dumps]({{ site.baseurl }}/jvm/thread-dumps/), [heap dumps]({{ site.baseurl }}/jvm/heap-dumps/), [JFR]({{ site.baseurl }}/jvm/jfr/), native memory for [memory areas]({{ site.baseurl }}/jvm/memory-areas/), and the flags that [GC tuning]({{ site.baseurl }}/jvm/gc-tuning/) and [containers]({{ site.baseurl }}/jvm/containers/) depend on.

**Where it shows up.** Every Java production incident, and runbooks: "if latency spikes, run these three commands". Actuator exposes some of the same data over HTTP (see [Actuator]({{ site.baseurl }}/boot/actuator/)).

</details>

## The idea

The commands worth memorising:

| Command | Shows |
|---|---|
| `jcmd` | Java processes and their ids |
| `jcmd <pid> help` | Commands this JVM supports |
| `jcmd <pid> VM.flags` / `VM.system_properties` | Effective flags / properties |
| `jcmd <pid> VM.uptime`, `VM.version` | Basics |
| `jcmd <pid> Thread.print` | Thread dump |
| `jcmd <pid> GC.heap_info`, `GC.class_histogram` | Heap layout / objects per class |
| `jcmd <pid> GC.heap_dump <file>` | Heap dump |
| `jcmd <pid> JFR.start`, `JFR.dump`, `JFR.stop` | Flight recordings |
| `jcmd <pid> VM.native_memory summary` | Native memory (needs NMT enabled) |
| `jcmd <pid> Compiler.codecache` | JIT code cache |
| `jstat -gcutil <pid> 1s` | GC occupancy every second |

## In code

```bash
# in Kubernetes, the JVM is usually pid 1
kubectl exec -it shop-7d9f -- jcmd 1 VM.flags
kubectl exec -it shop-7d9f -- jcmd 1 GC.class_histogram | head -20
kubectl exec -it shop-7d9f -- jstat -gcutil 1 1000 10

# JRE-only image? attach a debug container that shares the process namespace
kubectl debug -it shop-7d9f --image=eclipse-temurin:21-jdk --target=shop -- jcmd 1 Thread.print
```

```text
  S0     S1     E      O      M     CCS    YGC   YGCT    FGC  FGCT   CGC  CGCT     GCT
  0.00 100.00  62.15  71.40  96.51  93.10   412  3.981    0  0.000   18 0.211  4.192
```

Old generation at 71% and no full GCs: healthy. Old at 98% with FGC climbing: trouble.

## Pitfalls & production gotchas

- **Attach fails** when the tool runs as a different user or in a different container namespace than the JVM; use `kubectl debug --target` or run as the same user.
- **`/tmp` cleaners** removing the attach socket files (`.java_pid*`) break attach on long-running JVMs.
- **`-XX:+DisableAttachMechanism`** (some hardened images) blocks all of this; decide deliberately.
- **Heavy commands** (`GC.heap_dump`, `GC.class_histogram`) pause the JVM; use them on a pod out of rotation when possible.
- **JMX open to the network** without authentication is a remote-code-execution risk; keep it local or secured.

## Interview angle

> **Which JDK tool would you use to inspect a running JVM?** `jcmd`: flags, thread and heap dumps, JFR, native memory and more.
>
> **How do you take a thread dump in Kubernetes when the image has no JDK?** An ephemeral debug container with a JDK targeting the app container, or `kill -3` to print to stdout.
>
> **What does `jstat -gcutil` tell you?** Occupancy of each generation and GC counts and times, at intervals.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: obs
n: 17
slug: continuous-profiling
title: "Continuous Profiling in Production"
gist: "Always-on, low-overhead CPU and allocation profiles from every instance, so you can see which code burns resources, at any point in time."
layers: [service, container]
permalink: /obs/continuous-profiling/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Metrics say the service uses 80% CPU; traces say a span took 400 ms. Neither says which *lines of code* were responsible. A **profiler** does, by sampling stack traces. Traditionally you ran a profiler locally or attached one in an emergency.

**Continuous profiling** runs a low-overhead profiler on every production instance all the time, uploading profiles to a backend (Grafana Pyroscope, Datadog, Elastic, Parca). You can then ask "what was using CPU in the orders service at 14:05?" or "what changed in allocation between yesterday's and today's version?", and see a **flame graph**. For Java, **JFR** and **async-profiler** provide the data with around 1–2% overhead.

**Words you'll meet below**

- **Sampling profiler**: periodically records stack traces of running threads.
- **Flame graph**: visualisation of aggregated stacks; width shows time or allocation share.
- **CPU, wall-clock, allocation, lock profiles**: different measurement types.
- **async-profiler**: low-overhead Java profiler using OS and JVM APIs.
- **JFR**: JDK Flight Recorder, built-in event recording.
- **Diff view**: comparing profiles between versions or time ranges.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Google's always-on profiling (Google-Wide Profiling, 2010) showed the value; open-source backends and eBPF made it mainstream. OpenTelemetry is adding profiles as a fourth signal, linking stacks to traces.

**In this track.** Profiling completes [metrics]({{ site.baseurl }}/obs/jvm-metrics/) and [traces]({{ site.baseurl }}/obs/distributed-tracing/). Profiler details are in the JVM track: [profiling]({{ site.baseurl }}/jvm/profiling/) and [JFR]({{ site.baseurl }}/jvm/jfr/). Load tests ([performance testing]({{ site.baseurl }}/test/performance-testing/)) plus profiles find bottlenecks before release.

**Where it shows up.** CPU cost reduction projects, regressions after releases, mysterious GC pressure from allocations, and lock contention under load.

</details>

## The idea

- **Run continuously** at low sample rates on all instances; tag profiles with service, version and pod.
- **Look at CPU and allocation** first; wall-clock for threads waiting; lock profiles for contention.
- **Compare versions** after deployments to catch regressions.
- **Link to traces** where supported (span profiles) for "why was this request slow in code?".
- **Keep overhead measured**; most setups stay around 1–2% CPU.

## In code

```yaml
# Pyroscope Java agent (wraps async-profiler) via environment
env:
  - name: JAVA_TOOL_OPTIONS
    value: "-javaagent:/pyroscope/pyroscope.jar"
  - { name: PYROSCOPE_APPLICATION_NAME, value: orders }
  - { name: PYROSCOPE_SERVER_ADDRESS, value: "http://pyroscope.monitoring:4040" }
  - { name: PYROSCOPE_PROFILER_EVENT, value: itimer }
  - { name: PYROSCOPE_PROFILER_ALLOC, value: "512k" }
  - { name: PYROSCOPE_LABELS, value: "version=3f9a2c1,env=prod" }
```

```text
Flame graph reading (CPU, orders, 14:00-14:10)
  38%  com.fasterxml.jackson...ObjectMapper.writeValueAsString   <- serialising full order graph for an audit log
  21%  org.hibernate...  (N+1 loads in OrderView mapping)
  12%  java.util.regex.Pattern.matcher  <- Pattern.compile inside a loop
```

## Pitfalls & production gotchas

- **Profiling only during incidents**, without a baseline to compare.
- **Reading flame graph height** as importance (width is what matters).
- **Wall-clock profiles mistaken for CPU** (waiting threads look busy).
- **Untagged profiles**, impossible to compare between versions.

## Interview angle

> **What is continuous profiling?** Always-on, low-overhead sampling of stack traces in production, stored so you can analyse resource use by code at any time.
>
> **How do you read a flame graph?** Each box is a function; its width is the share of samples (time or allocations) in it and its children.
>
> **Which Java tools support low-overhead profiling?** JFR and async-profiler, often used through continuous profiling agents.

## My notes

<p class="empty">Nothing here yet.</p>

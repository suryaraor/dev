---
layout: concept
track: obs
n: 8
slug: jvm-metrics
title: "JVM & Runtime Metrics in Production"
gist: "Watch heap after GC, GC pause time, allocation rate, threads, pools and CPU throttling: the early warnings before OutOfMemoryErrors and latency spikes."
layers: [container]
permalink: /obs/jvm-metrics/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Many production problems in Java services announce themselves in runtime metrics long before users notice: heap usage after GC creeping up day by day (a leak), GC pauses growing, the connection pool constantly at its maximum, platform threads piling up behind a slow dependency, the container being CPU-throttled.

Spring Boot with Micrometer exposes these automatically: JVM memory and GC, threads, class loading, CPU, Hikari, Tomcat or Jetty, executors, and Kafka clients. The skill is knowing which ones to watch and alert on, and how to read them together.

**Words you'll meet below**

- **Heap after GC**: live data size, the best leak indicator.
- **GC pause time**: how long application threads were stopped.
- **Allocation rate**: bytes allocated per second, driving GC frequency.
- **Thread states**: runnable, blocked, waiting counts.
- **Pool metrics**: active, idle, pending for connection and thread pools.
- **CPU throttling**: time a container was paused by its CPU quota.
- **JFR**: JDK Flight Recorder, low-overhead runtime event recording.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** JVM metrics come from JMX MXBeans and JFR events; Micrometer's JVM binders and OpenTelemetry's runtime instrumentation expose them uniformly. Container metrics (cAdvisor, kubelet) complete the picture from outside the JVM.

**In this track.** Built-in meters come from [Micrometer]({{ site.baseurl }}/obs/micrometer/) and follow the USE side of [metric design]({{ site.baseurl }}/obs/metric-design/). Deep diagnosis is in the JVM track: [GC basics]({{ site.baseurl }}/jvm/gc-basics/), [memory leaks]({{ site.baseurl }}/jvm/memory-leaks/), [JFR]({{ site.baseurl }}/jvm/jfr/), [thread dumps]({{ site.baseurl }}/jvm/thread-dumps/). Container sizing is in [the JVM in containers]({{ site.baseurl }}/ops/jvm-in-containers/). Continuous profiling is in [profiling in production]({{ site.baseurl }}/obs/continuous-profiling/).

**Where it shows up.** Service dashboards' "runtime" row, OOMKilled investigations, latency spikes correlated with GC, and capacity planning.

</details>

## The idea

Key series and what they tell you:

- **Heap used after GC** (or old-gen after major GC) trending up across days: leak or growing cache.
- **GC pause time and count** (`jvm_gc_pause_seconds`): latency contribution; correlate with p99.
- **Allocation rate** (`jvm_gc_memory_allocated_bytes_total`): high churn drives GC.
- **Container memory working set** vs limit: non-heap growth and OOMKill risk.
- **Threads** live and by state: blocked threads point to lock contention; growing counts to leaks.
- **Hikari** active/max and pending: database bottleneck.
- **Tomcat** busy threads vs max: request saturation (less relevant with virtual threads).
- **CPU usage and throttling** (`container_cpu_cfs_throttled_periods_total`): latency spikes under quota.

## In code

```text
# heap used after GC trending (old gen), per pod, over a week view
max by (pod) (jvm_memory_used_bytes{application="orders", area="heap", id=~".*Old Gen"})

# time spent in GC pauses per second (0.05 = 5% of wall time)
sum by (pod) (rate(jvm_gc_pause_seconds_sum{application="orders"}[5m]))

# container memory vs limit
max by (pod) (container_memory_working_set_bytes{namespace="shop", container="orders"})
  / max by (pod) (kube_pod_container_resource_limits{namespace="shop", container="orders", resource="memory"})

# CPU throttling ratio
sum by (pod) (rate(container_cpu_cfs_throttled_periods_total{namespace="shop", container="orders"}[5m]))
  / sum by (pod) (rate(container_cpu_cfs_periods_total{namespace="shop", container="orders"}[5m]))
```

```bash
# when metrics point to the JVM: grab evidence from the pod
kubectl -n shop exec orders-7c9d8-abcde -- jcmd 1 JFR.start duration=60s filename=/tmp/rec.jfr
kubectl -n shop exec orders-7c9d8-abcde -- jcmd 1 Thread.print > threads.txt
```

## Pitfalls & production gotchas

- **Alerting on raw heap usage** (it saw-tooths normally) instead of heap after GC.
- **Ignoring non-heap growth**, then puzzling over OOMKills.
- **Not watching throttling**, blaming GC or the database for CPU-quota pauses.
- **Pool metrics missing** because pools were created outside Spring.
- **Only per-instance views**, missing that one pod behaves differently.

## Interview angle

> **Which JVM metric best indicates a memory leak?** Heap used after garbage collection trending upward over time.
>
> **How can you tell GC is hurting latency?** Correlate GC pause time and frequency with latency percentiles, and check allocation rate.
>
> **A Java service has latency spikes but low average CPU. What might it be?** CPU throttling under a container quota, GC pauses, pool exhaustion or lock contention; check throttling, GC and pool metrics.

## My notes

<p class="empty">Nothing here yet.</p>

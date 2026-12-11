---
layout: concept
track: obs
n: 15
slug: dashboards
title: "Dashboards That Answer Questions"
gist: "A small hierarchy of dashboards: service health at a glance, drill-downs per dependency, and business views, built from templates rather than by hand."
layers: [container]
permalink: /obs/dashboards/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Many teams have hundreds of dashboards, most built during one incident and never opened again. During the next incident nobody knows which one to look at.

Useful dashboards are designed around **questions**: "Is the service healthy right now?", "If not, which part?", "Is it our code, a dependency, or the platform?". A good structure is a hierarchy: an **overview** with SLOs and RED metrics per service, **drill-down** dashboards per component (JVM, database, Kafka consumers), and **business** dashboards for product people. Build them from templates and keep them in version control.

**Words you'll meet below**

- **Overview dashboard**: SLOs and RED metrics for a service or journey.
- **Drill-down**: detailed panels for one component.
- **Template variable**: a dashboard selector (service, environment, pod).
- **Annotations**: events like deployments marked on graphs.
- **Dashboards as code**: dashboards stored and generated in Git (Grafonnet, Terraform, JSON provisioning).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Grafana is the most common open dashboarding tool; vendors provide similar features. The trend is towards fewer, templated dashboards plus ad-hoc exploration (Grafana Explore, trace and log search).

**In this track.** Dashboards visualise [metric design]({{ site.baseurl }}/obs/metric-design/) patterns from [Prometheus]({{ site.baseurl }}/obs/prometheus-grafana/), show [SLOs]({{ site.baseurl }}/obs/slos/), include [JVM metrics]({{ site.baseurl }}/obs/jvm-metrics/), and link from [alerts]({{ site.baseurl }}/obs/alerting/).

**Where it shows up.** Team wall screens, incident channels, dashboards folders in Git, and weekly reliability reviews.

</details>

## The idea

- **Top row answers "are users OK?"**: SLO status, error budget remaining, request rate, error ratio, p95/p99 latency.
- **Second level: dependencies**: database pool and query latency, downstream HTTP calls, Kafka lag.
- **Third level: runtime**: JVM memory and GC, threads, CPU and throttling, pod restarts.
- **Deployment annotations** to correlate changes.
- **Template variables** for environment, service and instance; one dashboard serves all services.
- **Link out**: to traces, logs, runbooks.
- **Dashboards as code**, reviewed like any change.

## In code

```text
Orders service overview (Grafana)
Row 1  Users       [Checkout SLO 99.62% / 99.5%] [Budget left 41%] [Req/s] [5xx ratio] [p95 / p99 latency + exemplars]
Row 2  Endpoints   [Top routes by latency] [Error ratio by route]
Row 3  Deps        [Hikari active/max, pending] [DB query p95] [inventory client p95, errors] [Kafka consumer lag]
Row 4  Runtime     [Heap after GC] [GC pause time] [CPU + throttling] [Pod restarts / OOMKills]
Annotations: deployments (from version label changes), incidents
```

```text
# annotation query: detect deployments by version label change
changes(max by (version) (up{application="orders"})[5m:1m]) > 0
```

## Pitfalls & production gotchas

- **Dashboard sprawl**: hundreds of unowned, stale dashboards.
- **Fifty panels per dashboard**, so nothing stands out.
- **Averages everywhere**.
- **Hand-made, unversioned dashboards** lost when someone edits them.
- **No links** from alerts to the right dashboard.

## Interview angle

> **What belongs on a service overview dashboard?** SLO status and budget, request rate, error ratio and latency percentiles, then key dependencies and saturation.
>
> **How do you keep dashboards useful?** A small hierarchy around questions, templated across services, versioned as code, with deployment annotations and links to traces and logs.
>
> **Why show deployments on graphs?** Most incidents follow changes; markers make correlation immediate.

## My notes

<p class="empty">Nothing here yet.</p>

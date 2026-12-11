---
layout: concept
track: obs
n: 6
slug: metric-design
title: "Designing Metrics: RED, USE & Golden Signals"
gist: "Measure rate, errors and duration for services and utilisation, saturation and errors for resources, with names and labels designed for aggregation."
layers: [service, container]
permalink: /obs/metric-design/
---

<div class="intro" markdown="1">

**New to this? Start here.**

With Micrometer it's easy to emit hundreds of metrics. It's harder to emit the *right* ones, the ones that tell you quickly whether users are affected and where to look. Two simple methods cover most needs.

For anything that serves requests (an HTTP endpoint, a Kafka consumer), use **RED**: **R**ate of requests, **E**rrors, and **D**uration. For resources (CPU, connection pools, thread pools, disks), use **USE**: **U**tilisation, **S**aturation (queueing), and **E**rrors. Google's SRE book frames similar **four golden signals**: latency, traffic, errors and saturation. Add a few **business metrics** (orders per minute, payment success rate) and you can see both technical and business health.

**Words you'll meet below**

- **RED**: rate, errors, duration, for request-driven services.
- **USE**: utilisation, saturation, errors, for resources.
- **Golden signals**: latency, traffic, errors, saturation.
- **Saturation**: how much work is waiting (queue depth, pending connections).
- **Business metric**: a domain measure like checkouts or sign-ups.
- **Histogram buckets**: ranges counting observations, enabling percentiles.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** USE came from Brendan Gregg's performance analysis work, RED from Tom Wilkie at Weaveworks, and the golden signals from Google's *Site Reliability Engineering* book. They're simple on purpose: a consistent set across services makes dashboards and alerts reusable.

**In this track.** Implemented with [Micrometer]({{ site.baseurl }}/obs/micrometer/), queried in [Prometheus & Grafana]({{ site.baseurl }}/obs/prometheus-grafana/), turned into [SLOs]({{ site.baseurl }}/obs/slos/) and [dashboards]({{ site.baseurl }}/obs/dashboards/). Resource metrics include [JVM & runtime metrics]({{ site.baseurl }}/obs/jvm-metrics/) and pools from the DB track ([connection pooling]({{ site.baseurl }}/db/connection-pooling/)).

**Where it shows up.** Service dashboard templates, alert rules, capacity planning, and "which metric tells us users are affected?".

</details>

## The idea

| What | Rate / traffic | Errors | Duration / saturation |
|---|---|---|---|
| HTTP endpoints | requests per second by route | 5xx ratio (and relevant 4xx) | p50, p95, p99 latency |
| Kafka consumers | records per second | failed or DLT-routed records | consumer lag, processing time |
| Connection pool | acquisitions per second | timeouts | active vs max, pending threads |
| Thread pool / executor | tasks per second | rejected tasks | active vs max, queue size |
| JVM | allocation rate | OOM, GC failures | heap after GC, GC pause time |

Design rules:

- **Errors as a ratio** of requests, not just a count.
- **Latency as a histogram**, never only an average.
- **Labels for slicing** you'll actually do: route, method, status class, outcome; keep them bounded.
- **Business metrics** for the few outcomes the business cares about.
- **Consistent names** across services so dashboards and alerts are templates.

## In code

```text
# PromQL: RED for the orders service from Spring's built-in http.server.requests timer
# Rate
sum by (uri) (rate(http_server_requests_seconds_count{application="orders"}[5m]))
# Errors (ratio of 5xx)
sum(rate(http_server_requests_seconds_count{application="orders", status=~"5.."}[5m]))
  / sum(rate(http_server_requests_seconds_count{application="orders"}[5m]))
# Duration (p99 from histogram buckets, across all instances)
histogram_quantile(0.99, sum by (le, uri) (rate(http_server_requests_seconds_bucket{application="orders"}[5m])))

# USE for the Hikari pool
hikaricp_connections_active{application="orders"} / hikaricp_connections_max{application="orders"}   # utilisation
hikaricp_connections_pending{application="orders"}                                                 # saturation
rate(hikaricp_connections_timeout_total{application="orders"}[5m])                                 # errors
```

## Pitfalls & production gotchas

- **Average latency** hiding slow tails.
- **Error counts without the request rate**, so a traffic increase looks like an incident.
- **Missing saturation metrics**: pools and queues fill up before latency shows it.
- **Every team naming metrics differently**, defeating shared dashboards.
- **4xx counted as service errors** when clients send bad requests (or ignored when they signal your bug).

## Interview angle

> **What is the RED method?** For each service, track request rate, error rate and duration distribution.
>
> **What is the USE method?** For each resource, track utilisation, saturation (queued work) and errors.
>
> **Why measure saturation?** It shows resources running out (queues growing, pools waiting) before latency and errors become visible to users.

## My notes

<p class="empty">Nothing here yet.</p>

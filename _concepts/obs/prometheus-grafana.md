---
layout: concept
track: obs
n: 7
slug: prometheus-grafana
title: "Prometheus & Grafana"
gist: "Prometheus scrapes and stores time series and evaluates queries and alert rules; Grafana visualises them alongside logs and traces."
layers: [container]
permalink: /obs/prometheus-grafana/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**Prometheus** is the most widely used metrics system for cloud-native applications. It periodically **scrapes** HTTP endpoints like Spring Boot's `/actuator/prometheus`, stores the samples as **time series** identified by a metric name and labels, and lets you query them with **PromQL**. It also evaluates **alerting rules** and forwards alerts to Alertmanager.

**Grafana** is the visualisation layer: dashboards over Prometheus (and Loki logs, Tempo traces, databases and more), with links between them. In Kubernetes, the **Prometheus Operator** discovers pods via `ServiceMonitor` or `PodMonitor` objects. For long-term storage and multi-cluster views, teams add Thanos, Grafana Mimir or a managed Prometheus service.

**Words you'll meet below**

- **Scrape**: Prometheus pulling metrics from a target endpoint.
- **Time series**: a metric name plus label set, with timestamped samples.
- **PromQL**: Prometheus' query language (`rate`, `sum by`, `histogram_quantile`).
- **Recording rule**: a precomputed query stored as a new series.
- **ServiceMonitor**: Prometheus Operator object defining scrape targets.
- **Remote write**: sending samples to long-term storage.
- **Exemplar**: a sample linked to a trace id.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Prometheus (SoundCloud, 2012; CNCF graduated 2018) set the model for cloud-native metrics; its exposition format influenced OpenMetrics. Many vendors accept Prometheus remote write or scrape directly, and OpenTelemetry metrics interoperate with it.

**In this track.** It stores what [Micrometer]({{ site.baseurl }}/obs/micrometer/) produces, following [metric design]({{ site.baseurl }}/obs/metric-design/) patterns; it powers [dashboards]({{ site.baseurl }}/obs/dashboards/), [SLO]({{ site.baseurl }}/obs/slos/) calculations and [alerting]({{ site.baseurl }}/obs/alerting/). Deployment uses Kubernetes from [the ops track]({{ site.baseurl }}/ops/kubernetes-basics/).

**Where it shows up.** Grafana dashboards, PromQL in alert rules, `ServiceMonitor` YAML in Helm charts, and slow queries over high-cardinality metrics.

</details>

## The idea

- **`rate()` on counters** over a window at least four times the scrape interval; never graph raw counters.
- **Aggregate before quantiles**: `histogram_quantile(0.99, sum by (le) (rate(..._bucket[5m])))`.
- **Recording rules** for expensive or frequently used queries (SLO error ratios).
- **Scrape config via ServiceMonitor** on the management port.
- **Watch cardinality**: `count by (__name__)` to find the biggest metrics.
- **Long-term storage** separate from the local Prometheus (Mimir, Thanos or managed).

## In code

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata: { name: orders, namespace: shop }
spec:
  selector: { matchLabels: { app: orders } }
  endpoints:
    - port: mgmt
      path: /actuator/prometheus
      interval: 15s
---
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata: { name: orders-recording, namespace: shop }
spec:
  groups:
    - name: orders.rules
      rules:
        - record: orders:http_requests:rate5m
          expr: sum by (uri, status) (rate(http_server_requests_seconds_count{application="orders"}[5m]))
        - record: orders:http_5xx_ratio:rate5m
          expr: |
            sum(rate(http_server_requests_seconds_count{application="orders",status=~"5.."}[5m]))
            / sum(rate(http_server_requests_seconds_count{application="orders"}[5m]))
```

```text
# find cardinality hogs
topk(10, count by (__name__) ({__name__=~".+"}))
# JVM heap after GC as a share of max, per pod
max by (pod) (jvm_memory_used_bytes{area="heap", application="orders"}) / max by (pod) (jvm_memory_max_bytes{area="heap", application="orders"})
```

## Pitfalls & production gotchas

- **Averaging percentiles** across instances (mathematically wrong).
- **`rate()` windows too short**, producing gaps and noise.
- **Cardinality explosions** taking Prometheus down.
- **Single Prometheus** as the only copy of important history.
- **Dashboards with dozens of slow ad-hoc queries** instead of recording rules.

## Interview angle

> **Pull vs push metrics?** Prometheus pulls (scrapes) targets, which simplifies discovery and health detection; push suits short-lived jobs (via a gateway) or OTLP pipelines.
>
> **Why use `rate()` on a counter?** Counters only increase and reset on restart; `rate()` gives the per-second increase and handles resets.
>
> **How do you compute p99 latency across pods in Prometheus?** Sum histogram bucket rates by `le` across pods, then apply `histogram_quantile`.

## My notes

<p class="empty">Nothing here yet.</p>

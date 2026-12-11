---
layout: concept
track: obs
n: 12
slug: correlating-signals
title: "Correlating Logs, Metrics & Traces"
gist: "Jump from a metric spike to an example trace to the exact log lines, using trace ids, exemplars and shared resource attributes."
layers: [container]
permalink: /obs/correlating-signals/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Three signals in three separate tools, with no links between them, means investigations are slow: you see a latency spike, then search traces by time range, then guess which logs belong to which trace. **Correlation** wires them together.

The glue: every log line carries `trace_id` and `span_id`; metrics carry **exemplars** (sample trace ids attached to histogram buckets); and all signals share resource attributes like `service.name`, `service.version` and environment. In Grafana or a vendor UI you click a point on the latency graph, open the example trace, click a span, and see its logs.

**Words you'll meet below**

- **Exemplar**: a trace id attached to a metric sample.
- **Trace-to-logs**: navigating from a span to log lines with the same trace id.
- **Logs-to-trace**: a link from a log line's trace id to the trace view.
- **Resource attributes**: shared identity labels across signals.
- **Derived fields**: backend config that turns a log field into a link.
- **Service map**: dependencies generated from traces.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Unified observability platforms (Grafana's LGTM stack, Elastic, Datadog, Honeycomb) all build on this correlation. OpenTelemetry's shared resource model makes it consistent across signals.

**In this track.** It combines [structured logging]({{ site.baseurl }}/obs/structured-logging/), [Micrometer]({{ site.baseurl }}/obs/micrometer/) metrics with [Prometheus]({{ site.baseurl }}/obs/prometheus-grafana/) exemplars, and [distributed tracing]({{ site.baseurl }}/obs/distributed-tracing/), all held together by [context propagation]({{ site.baseurl }}/obs/context-propagation/). It speeds up [incident response]({{ site.baseurl }}/obs/incident-response/).

**Where it shows up.** Grafana data source settings, exemplar dots on latency panels, "View logs" buttons on spans, and mean time to resolve.

</details>

## The idea

- **Same `service.name`** and environment labels in logs, metrics and traces.
- **Trace ids in every log line** (Spring Boot does this automatically when tracing is on).
- **Exemplars on latency histograms**: Micrometer attaches the current trace id; Prometheus stores them when enabled.
- **Backend links**: configure trace-to-logs (Tempo to Loki), logs-to-trace (derived field), metrics-to-trace (exemplars).
- **Deploy markers**: annotate dashboards with deployments (version labels) to spot regressions.

## In code

```properties
# expose exemplars with Prometheus (OpenMetrics format) and enable histograms
management.prometheus.metrics.export.enabled=true
management.metrics.distribution.percentiles-histogram.http.server.requests=true
```

```yaml
# Grafana data source provisioning (excerpt)
datasources:
  - name: Tempo
    type: tempo
    jsonData:
      tracesToLogsV2:
        datasourceUid: loki
        filterByTraceID: true
        tags: [{ key: service.name, value: app }]
  - name: Loki
    type: loki
    jsonData:
      derivedFields:
        - name: TraceID
          matcherRegex: '"trace.id":"(\w+)"'
          datasourceUid: tempo
          url: "$${__value.raw}"
  - name: Prometheus
    type: prometheus
    jsonData:
      exemplarTraceIdDestinations: [{ name: trace_id, datasourceUid: tempo }]
```

## Pitfalls & production gotchas

- **Inconsistent service names** ("orders", "order-service", "orders-api").
- **Logs without trace ids** from code outside the instrumented path.
- **Exemplars disabled** in Prometheus (`--enable-feature=exemplar-storage` on older versions) or not scraped in OpenMetrics format.
- **Sampled-out traces** behind exemplars or log ids, so links lead nowhere.

## Interview angle

> **How do you link a log line to its trace?** Include the trace and span ids in structured logs, and configure the backend to link that field to the trace view.
>
> **What is an exemplar?** A sample trace id attached to a metric observation, letting you jump from a metric spike to a concrete trace.
>
> **Why do consistent resource attributes matter?** They let tools join signals by service, version and environment.

## My notes

<p class="empty">Nothing here yet.</p>

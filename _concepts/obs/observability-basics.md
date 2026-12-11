---
layout: concept
track: obs
n: 1
slug: observability-basics
title: "Observability: Logs, Metrics & Traces"
gist: "Understand what your system is doing from the outside, using three complementary signals tied together by shared context."
layers: [client, controller, service, repository, db, container]
permalink: /obs/observability-basics/
---

<div class="intro" markdown="1">

**New to this? Start here.**

In a single application on one server, you could attach a debugger or read one log file. In production, with twenty services, many replicas each, Kafka in between and a managed database, you can't. When a customer says "checkout was slow at 14:05", you need to answer from data the system already emitted: which request, which service, which query, why.

**Observability** is how well you can answer new questions about a system's behaviour from its outputs, without shipping new code. The three main signals are **logs** (detailed events), **metrics** (cheap numeric aggregates over time) and **traces** (the path of one request across services). Each answers different questions; the real power comes from **correlating** them through shared ids and labels.

**Words you'll meet below**

- **Monitoring vs observability**: watching known failure modes / exploring unknown ones.
- **Log**: a timestamped record of a discrete event.
- **Metric**: a numeric measurement aggregated over time (counter, gauge, histogram).
- **Trace / span**: the end-to-end journey of a request / one timed operation within it.
- **Telemetry**: the data a system emits about itself.
- **Cardinality**: the number of distinct label combinations in metrics.
- **Correlation**: linking signals by trace id, service name and other shared attributes.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The term came from control theory; in software it grew with microservices and was popularised by Honeycomb, Charity Majors and Google's SRE practices. OpenTelemetry has become the vendor-neutral standard for producing telemetry, and backends (Prometheus, Grafana, Elastic, Datadog, Honeycomb and others) store and query it.

**In this track.** Each signal gets its own pages: [structured logging]({{ site.baseurl }}/obs/structured-logging/), [Micrometer metrics]({{ site.baseurl }}/obs/micrometer/), [distributed tracing]({{ site.baseurl }}/obs/distributed-tracing/) with [OpenTelemetry]({{ site.baseurl }}/obs/opentelemetry/). Then come [correlating signals]({{ site.baseurl }}/obs/correlating-signals/), [SLOs]({{ site.baseurl }}/obs/slos/), [alerting]({{ site.baseurl }}/obs/alerting/) and [incident response]({{ site.baseurl }}/obs/incident-response/). Spring's entry point is [Actuator]({{ site.baseurl }}/boot/actuator/).

**Where it shows up.** On-call rotations, dashboards on office screens, post-incident reviews, performance work, and the question "is it us or the database?".

</details>

## The idea

| Signal | Answers | Cost profile | Example |
|---|---|---|---|
| Metrics | Is something wrong? How much, since when? | Cheap per event, aggregated | p99 latency of `POST /orders` rose to 2 s at 14:02 |
| Traces | Where in the request path is time spent or the error raised? | Moderate, usually sampled | 1.8 s of 2 s spent in `inventory` calling PostgreSQL |
| Logs | What exactly happened in this case? | Expensive at volume | `stock check timed out for sku TEA-001 after 1500 ms` |
| Profiles | Which code consumes CPU or memory? | Low with continuous profilers | 40% CPU in JSON serialisation |

A typical investigation goes **metrics → traces → logs**: an alert on a metric, an exemplar or query leading to slow traces, then the logs of the guilty span.

Principles:

- **Instrument once with standards** (Micrometer, OpenTelemetry), choose backends separately.
- **Consistent resource attributes**: `service.name`, `service.version`, `deployment.environment` on every signal.
- **Propagate context** (trace ids) across HTTP and messaging.
- **Design for questions you'll ask**: business identifiers (order id, tenant) in logs and spans, not in metric labels.

## In code

```yaml
# Spring Boot 3.4: the three signals, consistently labelled
spring:
  application:
    name: orders
management:
  observations:
    key-values:
      deployment.environment: prod
  tracing:
    sampling:
      probability: 0.1
  otlp:
    tracing:
      endpoint: http://otel-collector:4318/v1/traces
  endpoints:
    web:
      exposure:
        include: health,info,prometheus
logging:
  structured:
    format:
      console: ecs        # JSON logs with trace and span ids
```

## Pitfalls & production gotchas

- **Logs only**, so every question means grepping terabytes.
- **Metrics with user ids as labels**, exploding cardinality and cost.
- **Traces that stop at service boundaries** because context isn't propagated over Kafka.
- **Different service names** in logs, metrics and traces, making correlation impossible.
- **Dashboards nobody looks at** until an incident.

## Interview angle

> **What are the three pillars of observability?** Logs, metrics and traces: detailed events, cheap aggregates over time, and request paths across services.
>
> **Monitoring vs observability?** Monitoring checks predefined conditions; observability lets you ask new questions about unexpected behaviour from the telemetry you already have.
>
> **How would you investigate a latency spike?** Confirm and scope it with metrics, find slow example traces to locate the slow span, then read that span's logs for details.

## My notes

<p class="empty">Nothing here yet.</p>

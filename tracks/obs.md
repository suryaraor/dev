---
layout: track
slug: obs
title: "Observability"
permalink: /obs/
---

## Why this track

Once a system is spread across services, queues and managed databases, you can't debug it by attaching a debugger or reading one log file. You need the system to tell you what it's doing: logs you can query, metrics that show trends and saturation, traces that follow one request through every hop, and profiles that point at the code. This track covers producing that telemetry well from Spring Boot (Micrometer, OpenTelemetry, structured logging), storing and querying it (Prometheus, Grafana, Loki, Tempo), and using it: SLOs, alerting people trust, dashboards, incident response and keeping costs under control.

### At a glance

| | |
|---|---|
| Stack | Spring Boot Actuator, Micrometer, OpenTelemetry, Prometheus, Grafana, Loki, Tempo, Pyroscope |
| Prerequisites | [Spring Boot](../boot/); [Containers & Kubernetes](../ops/) for the platform pages |
| The one-sentence summary | Measure what users feel, connect every signal with a trace id, and page only when the error budget is burning |

### Track map

**1 · Signals**: [Logs, metrics & traces](observability-basics/) · [Structured logging](structured-logging/) · [Context propagation](context-propagation/) · [Log pipelines](log-pipelines/)

**2 · Metrics**: [Micrometer](micrometer/) · [RED, USE & golden signals](metric-design/) · [Prometheus & Grafana](prometheus-grafana/) · [JVM & runtime metrics](jvm-metrics/)

**3 · Tracing**: [OpenTelemetry & the Collector](opentelemetry/) · [Distributed tracing](distributed-tracing/) · [Sampling](trace-sampling/) · [Correlating signals](correlating-signals/)

**4 · Reliability practice**: [SLIs, SLOs & error budgets](slos/) · [Alerting](alerting/) · [Dashboards](dashboards/) · [Incident response](incident-response/)

**5 · Beyond the basics**: [Continuous profiling](continuous-profiling/) · [Synthetic checks & RUM](synthetic-rum/) · [Error tracking](error-tracking/) · [Costs & governance](telemetry-costs/)

## My notes

<p class="empty">Nothing here yet.</p>

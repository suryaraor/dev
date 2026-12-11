---
layout: concept
track: obs
n: 9
slug: opentelemetry
title: "OpenTelemetry & the Collector"
gist: "The vendor-neutral standard for traces, metrics and logs: SDKs and agents produce telemetry, OTLP carries it, and the Collector processes and routes it."
layers: [container, service]
permalink: /obs/opentelemetry/
---

<div class="intro" markdown="1">

**New to this? Start here.**

For years each observability vendor had its own agent, SDK and protocol. Switching vendors meant re-instrumenting everything. **OpenTelemetry** (OTel) ended that: one set of APIs and SDKs to produce traces, metrics and logs, a standard wire protocol (**OTLP**), common naming (**semantic conventions**), and a **Collector** that receives, processes and exports telemetry to any backend.

For Java there are two main routes. The **OpenTelemetry Java agent** attaches at startup and instruments hundreds of libraries automatically with no code changes. Or, in Spring Boot, **Micrometer Tracing with the OTel bridge** (or the OpenTelemetry Spring Boot starter) integrates with Spring's own Observation instrumentation. Either way, telemetry usually goes to a **Collector** first, which batches, samples, scrubs and routes it.

**Words you'll meet below**

- **OTLP**: OpenTelemetry Protocol over gRPC or HTTP.
- **SDK / API**: libraries to create telemetry / the stable interfaces instrumentation codes against.
- **Java agent**: automatic bytecode instrumentation for many libraries.
- **Semantic conventions**: standard attribute names (`http.request.method`, `db.system`).
- **Resource**: attributes describing the source (`service.name`, `service.version`).
- **Collector**: a pipeline of receivers, processors and exporters.
- **Agent vs gateway Collector**: per-node or per-pod sidecar / central deployment.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** OpenTelemetry merged OpenTracing and OpenCensus in 2019 and is the second most active CNCF project after Kubernetes. Traces and metrics are stable across major languages, logs are stable in the data model, and profiling is being added as a fourth signal. Most vendors ingest OTLP natively.

**In this track.** OTel carries [distributed traces]({{ site.baseurl }}/obs/distributed-tracing/) with [context propagation]({{ site.baseurl }}/obs/context-propagation/); [Micrometer]({{ site.baseurl }}/obs/micrometer/) can export via OTLP; the Collector can also handle [logs]({{ site.baseurl }}/obs/log-pipelines/) and [sampling]({{ site.baseurl }}/obs/trace-sampling/).

**Where it shows up.** `-javaagent:opentelemetry-javaagent.jar` in JVM options, `OTEL_*` environment variables, Collector config in Helm charts, and vendor migrations that become a config change.

</details>

## The idea

- **Pick one instrumentation route per service**: Java agent (broadest coverage, no code) or Spring's Micrometer Observation with the OTel bridge (Spring-native, fewer moving parts). Avoid double instrumentation.
- **Set resource attributes** consistently via `OTEL_SERVICE_NAME` and `OTEL_RESOURCE_ATTRIBUTES` (or Spring properties).
- **Always send to a Collector**, not directly to vendors: retries, batching, tail sampling, PII scrubbing, and routing live there.
- **Deploy Collectors** as a DaemonSet (agent) plus a gateway deployment for central processing.
- **Follow semantic conventions** so backends recognise attributes.

## In code

```yaml
# Option A: Java agent in the container
env:
  - name: JAVA_TOOL_OPTIONS
    value: "-javaagent:/otel/opentelemetry-javaagent.jar"
  - { name: OTEL_SERVICE_NAME, value: orders }
  - { name: OTEL_RESOURCE_ATTRIBUTES, value: "service.version=3f9a2c1,deployment.environment=prod" }
  - { name: OTEL_EXPORTER_OTLP_ENDPOINT, value: "http://otel-agent.monitoring:4318" }
  - { name: OTEL_TRACES_SAMPLER, value: parentbased_traceidratio }
  - { name: OTEL_TRACES_SAMPLER_ARG, value: "0.1" }
```

```yaml
# Collector gateway (excerpt): receive OTLP, scrub, batch, export
receivers:
  otlp: { protocols: { grpc: {}, http: {} } }
processors:
  memory_limiter: { check_interval: 1s, limit_percentage: 80 }
  attributes/scrub:
    actions:
      - { key: http.request.header.authorization, action: delete }
      - { key: user.email, action: hash }
  batch: {}
exporters:
  otlphttp/tempo: { endpoint: http://tempo.monitoring:4318 }
  prometheusremotewrite: { endpoint: http://mimir.monitoring/api/v1/push }
service:
  pipelines:
    traces:  { receivers: [otlp], processors: [memory_limiter, attributes/scrub, batch], exporters: [otlphttp/tempo] }
    metrics: { receivers: [otlp], processors: [memory_limiter, batch], exporters: [prometheusremotewrite] }
```

## Pitfalls & production gotchas

- **Agent plus Micrometer tracing** both active, producing duplicate or broken spans.
- **Missing `service.name`**, so everything shows up as `unknown_service:java`.
- **Exporting directly to a vendor** from every pod, losing central control.
- **No memory limiter** in the Collector, so it gets OOMKilled under bursts.
- **Sensitive headers and payloads** captured as span attributes without scrubbing.

## Interview angle

> **What is OpenTelemetry?** A vendor-neutral standard and toolkit (APIs, SDKs, agents, OTLP, Collector) for producing and transporting traces, metrics and logs.
>
> **Java agent vs manual instrumentation?** The agent instruments common libraries automatically at startup; manual or framework instrumentation gives finer control and business-specific spans. They're often combined carefully.
>
> **Why run an OpenTelemetry Collector?** To batch, retry, sample, scrub and route telemetry centrally, decoupling applications from backends.

## My notes

<p class="empty">Nothing here yet.</p>

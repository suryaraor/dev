---
layout: concept
track: obs
n: 11
slug: trace-sampling
title: "Trace Sampling"
gist: "Keep tracing affordable by recording a fraction of traces, deciding at the start (head) or after completion (tail) so errors and slow requests are always kept."
layers: [container]
permalink: /obs/trace-sampling/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Tracing every request at high volume is expensive: storage, network and some CPU. **Sampling** keeps a subset. **Head sampling** decides at the start of the trace (say, keep 10%) and passes the decision downstream so traces are complete; it's cheap but blind, because at the start nobody knows whether the request will fail or be slow.

**Tail sampling** buffers all spans of a trace in the Collector and decides after the trace completes: keep all errors, all requests over 1 second, and 5% of the rest. It keeps the interesting traces at the cost of running stateful Collectors.

**Words you'll meet below**

- **Head sampling**: decision at trace start, propagated via the `sampled` flag.
- **Parent-based sampler**: follow the upstream decision.
- **Ratio sampler**: keep a fixed fraction based on the trace id.
- **Tail sampling**: decision after the trace completes, in the Collector.
- **Load-balancing exporter**: routes all spans of one trace to the same Collector instance.
- **Sampling bias**: metrics derived from sampled traces need adjusting.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Early tracing systems sampled tiny fractions (Dapper used 1/1024). Tail sampling in the OpenTelemetry Collector and vendor backends made "keep what matters" practical. Metrics stay unsampled so rates and percentiles remain accurate.

**In this track.** Sampling shapes what [distributed tracing]({{ site.baseurl }}/obs/distributed-tracing/) can show, runs in the [OpenTelemetry Collector]({{ site.baseurl }}/obs/opentelemetry/), and is a main lever on [telemetry costs]({{ site.baseurl }}/obs/telemetry-costs/).

**Where it shows up.** `management.tracing.sampling.probability`, Collector tail-sampling policies, "the trace for that error wasn't sampled" frustrations, and observability bills.

</details>

## The idea

- **Development and staging:** 100%.
- **Production, simple setup:** parent-based ratio sampling (for example 10%), with the edge (gateway) making the decision.
- **Production, better:** services send everything (or a high ratio) to Collectors; tail sampling keeps errors, slow traces, specific routes, and a baseline percentage.
- **Never sample metrics**; use them for rates and percentiles.
- **Route by trace id** to tail-sampling Collectors so complete traces land on one instance.

## In code

```properties
# head sampling in Spring Boot (Micrometer Tracing)
management.tracing.sampling.probability=0.1
```

```yaml
# Collector tail sampling (gateway tier)
processors:
  tail_sampling:
    decision_wait: 10s
    num_traces: 100000
    policies:
      - { name: errors,    type: status_code, status_code: { status_codes: [ERROR] } }
      - { name: slow,      type: latency,     latency: { threshold_ms: 1000 } }
      - { name: checkout,  type: string_attribute, string_attribute: { key: http.route, values: ["/api/orders"] } }
      - { name: baseline,  type: probabilistic, probabilistic: { sampling_percentage: 5 } }
```

## Pitfalls & production gotchas

- **Head sampling at 1%** and wondering why error traces are missing.
- **Inconsistent decisions** across services, producing partial traces.
- **Tail sampling without trace-id routing**, so spans of one trace land on different Collectors.
- **Collector memory** blowing up with long `decision_wait` at high volume.
- **Deriving request counts from sampled traces** without correction.

## Interview angle

> **Head vs tail sampling?** Head decides at the start (cheap, blind to outcome); tail decides after completion (keeps errors and slow traces, needs buffering).
>
> **Why use a parent-based sampler?** So all services follow the root's decision and traces are complete.
>
> **Should metrics be sampled?** No; metrics are already aggregated and must stay accurate for alerting and SLOs.

## My notes

<p class="empty">Nothing here yet.</p>

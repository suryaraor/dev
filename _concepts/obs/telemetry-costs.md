---
layout: concept
track: obs
n: 19
slug: telemetry-costs
title: "Observability Costs & Data Governance"
gist: "Telemetry can cost as much as the system it watches; control volume, cardinality and retention, and keep personal data out."
layers: [container]
permalink: /obs/telemetry-costs/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Observability bills grow quietly: a new label with user ids multiplies metric series, a DEBUG log left on in production doubles ingestion, traces at 100% sampling with full payloads fill storage. Teams have been surprised by observability costs exceeding compute costs.

Cost control is mostly about **volume** (how much you send), **cardinality** (how many unique series), and **retention** (how long you keep it), all decided per signal and per use. Alongside cost comes **governance**: telemetry often contains personal data and secrets by accident, and the same privacy rules apply to it as to your database.

**Words you'll meet below**

- **Ingestion volume**: bytes or events sent per period.
- **Active series**: distinct metric time series currently being updated.
- **Retention tiers**: hot, warm and archive storage with different costs.
- **Downsampling**: reducing resolution of old metrics.
- **PII scrubbing**: removing or hashing personal data in telemetry.
- **Showback / chargeback**: attributing observability costs to teams.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** As telemetry volumes exploded with microservices, cost management became a discipline ("observability FinOps"). OpenTelemetry Collectors and pipeline tools (Cribl, Vector) filter and route data before it reaches expensive backends.

**In this track.** Levers include [log pipeline filtering]({{ site.baseurl }}/obs/log-pipelines/), [trace sampling]({{ site.baseurl }}/obs/trace-sampling/), [metric cardinality]({{ site.baseurl }}/obs/micrometer/), and Collector processing in [OpenTelemetry]({{ site.baseurl }}/obs/opentelemetry/). Privacy overlaps with [structured logging]({{ site.baseurl }}/obs/structured-logging/) rules and the security track.

**Where it shows up.** Monthly vendor invoices, cardinality limits hit in Prometheus, GDPR audits of log stores, and "who added this label?" investigations.

</details>

## The idea

- **Metrics:** bounded labels, drop unused metrics at scrape (`metric_relabel_configs`), recording rules for aggregates, downsample old data.
- **Logs:** INFO by default, drop noise at the agent, sample repetitive messages, tiered retention.
- **Traces:** tail sampling for interesting traces plus a small baseline, limit attribute sizes.
- **Attribute cost to teams** to create ownership.
- **Scrub PII** at the source and in the Collector; define what may be logged.
- **Access control and retention** aligned with data protection rules.

## In code

```yaml
# Prometheus: drop metrics nobody uses and a label that exploded
metric_relabel_configs:
  - source_labels: [__name__]
    regex: "tomcat_sessions_.*|jvm_classes_unloaded_classes_total"
    action: drop
  - regex: "exception_message"
    action: labeldrop
```

```yaml
# OpenTelemetry Collector: truncate attributes, drop health-check spans
processors:
  transform/truncate:
    trace_statements:
      - context: span
        statements: [ 'truncate_all(attributes, 256)' ]
  filter/health:
    traces:
      span:
        - 'attributes["url.path"] == "/actuator/health"'
```

## Pitfalls & production gotchas

- **Unbounded labels** added in a hurry.
- **DEBUG logging forgotten on** in production.
- **Keeping everything forever** "just in case".
- **Personal data in logs and spans**, creating compliance exposure.
- **Cutting telemetry blindly** and losing what incidents need.

## Interview angle

> **What drives observability costs?** Log and trace volume, metric cardinality, and retention.
>
> **How do you reduce costs without losing insight?** Bound labels, filter noise early, tail-sample traces, tier retention, and drop unused telemetry.
>
> **What governance does telemetry need?** Rules on what may be recorded (no secrets, minimal personal data), scrubbing, access control and retention limits.

## My notes

<p class="empty">Nothing here yet.</p>

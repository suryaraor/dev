---
layout: concept
track: obs
n: 4
slug: log-pipelines
title: "Log Collection, Storage & Search"
gist: "Ship container logs through an agent to a backend like Loki or Elasticsearch, with retention tiers and cost controls."
layers: [container]
permalink: /obs/log-pipelines/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Containers write logs to stdout; when a pod is deleted, its logs disappear with it. A **log pipeline** collects them from every node, enriches them with metadata (namespace, pod, service, version), and ships them to a backend where you can search across the whole fleet and history.

Typical pieces: an **agent** on each node (Fluent Bit, Vector, Grafana Alloy or the OpenTelemetry Collector) tails container logs; an optional **aggregation** layer buffers, filters and routes; a **backend** stores and indexes them (**Elasticsearch/OpenSearch** with full-text indexing, **Grafana Loki** indexing only labels for cheaper storage, or a vendor service). Logs are usually the most expensive signal, so retention and filtering matter.

**Words you'll meet below**

- **Log agent / shipper**: collects logs from nodes and forwards them.
- **Enrichment**: adding Kubernetes metadata to each log event.
- **Full-text index vs label index**: Elasticsearch indexes content / Loki indexes only labels and scans content.
- **Retention**: how long logs are kept (often hot, warm and cold tiers).
- **Drop and sample rules**: discarding noise or keeping a fraction.
- **OTLP logs**: sending logs in the OpenTelemetry protocol.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The ELK stack (Elasticsearch, Logstash, Kibana) dominated self-hosted logging; Loki offered a cheaper, label-based model aligned with Prometheus. The OpenTelemetry Collector increasingly handles logs as well as metrics and traces in one pipeline.

**In this track.** The pipeline carries [structured logs]({{ site.baseurl }}/obs/structured-logging/), shares infrastructure with the [OpenTelemetry Collector]({{ site.baseurl }}/obs/opentelemetry/), and feeds [correlation]({{ site.baseurl }}/obs/correlating-signals/). Costs are in [observability costs]({{ site.baseurl }}/obs/telemetry-costs/). Kubernetes basics are in [the ops track]({{ site.baseurl }}/ops/kubernetes-basics/).

**Where it shows up.** DaemonSets in the `logging` namespace, Kibana or Grafana Explore, monthly ingestion bills, and missing logs during node failures.

</details>

## The idea

- **Log JSON to stdout**; let the agent handle files, rotation and shipping.
- **Enrich with Kubernetes metadata** and keep label sets small (namespace, app, environment); high-cardinality values like trace ids belong in the log body, not Loki labels.
- **Filter early**: drop health-check access logs and DEBUG noise at the agent.
- **Retention tiers**: for example 7 days hot and searchable, 30–90 days cheaper, longer only for audit logs in archive storage.
- **Buffering**: agents should buffer to disk to survive backend outages.
- **Separate audit and security logs** with stricter retention and access.

## In code

```yaml
# Fluent Bit (excerpt): tail containers, add metadata, drop health checks, send to Loki
pipeline:
  inputs:
    - name: tail
      path: /var/log/containers/*.log
      parser: cri
      tag: kube.*
  filters:
    - name: kubernetes
      match: kube.*
      merge_log: on                  # parse JSON log body into fields
    - name: grep
      match: kube.*
      exclude: log /actuator/health
  outputs:
    - name: loki
      match: kube.*
      host: loki.monitoring
      labels: job=fluent-bit, namespace=$kubernetes['namespace_name'], app=$kubernetes['labels']['app']
```

```text
# LogQL in Grafana: errors for one trace, then a rate by reason
{namespace="shop", app="orders"} | json | trace_id="4bf92f3577b34da6a3ce929d0e0e4736"
sum by (reason) (rate({app="orders"} | json | message="Payment declined" [5m]))
```

## Pitfalls & production gotchas

- **High-cardinality labels in Loki** (user id, trace id), making it slow and expensive.
- **Unfiltered DEBUG logs** shipped from production.
- **No buffering**, losing logs during backend hiccups exactly when you need them.
- **Unlimited retention** of everything.
- **Parsing failures** leaving JSON logs as single opaque strings.

## Interview angle

> **How do you collect logs from Kubernetes?** Apps log to stdout; a node agent (DaemonSet) tails container logs, enriches them with metadata and ships them to a backend.
>
> **Loki vs Elasticsearch?** Elasticsearch indexes full text for fast arbitrary search at higher cost; Loki indexes only labels and scans content, cheaper but needing good label choices.
>
> **How do you control logging costs?** Log less and better, drop noise at the agent, sample chatty logs, and use retention tiers.

## My notes

<p class="empty">Nothing here yet.</p>

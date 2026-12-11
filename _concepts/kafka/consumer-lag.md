---
layout: concept
track: kafka
n: 19
slug: consumer-lag
title: "Consumer Lag & Monitoring Kafka"
gist: "Lag, the gap between the newest record and a group's position, is the single best health signal for an event-driven system."
layers: [service, container]
permalink: /kafka/consumer-lag/
---

<div class="intro" markdown="1">

**New to this? Start here.**

In an event-driven system, nothing fails loudly when a consumer falls behind. Orders are placed, events are produced, and shipping quietly processes them twenty minutes late. **Consumer lag**, the number of records (or the time) between the end of a partition and the group's committed offset, is how you see it.

Lag that stays near zero means consumers keep up. Lag that grows means they can't, or are stuck on a poison record, or are rebalancing constantly. Alerting on lag (ideally as **time lag**, "how old is the oldest unprocessed record") turns invisible delays into actionable signals, alongside broker health and error rates.

**Words you'll meet below**

- **Offset lag**: log-end offset minus committed offset, per partition.
- **Time lag**: how far behind in time the consumer is.
- **Burrow / Kafka Exporter / Kafka Lag Exporter**: tools that export lag metrics.
- **Under-replicated partitions**: a broker health metric.
- **Request latency / produce errors**: client-side health metrics.
- **Golden signals**: latency, traffic, errors and saturation.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Lag is to event-driven systems what queue depth is to job systems and latency is to APIs. Managed Kafka services expose it in their consoles; on self-managed clusters, Prometheus exporters and Grafana dashboards are standard.

**In this track.** Lag reveals problems in [consumers]({{ site.baseurl }}/kafka/consumers/), [consumer groups]({{ site.baseurl }}/kafka/consumer-groups/) (rebalancing), [error handling]({{ site.baseurl }}/kafka/error-handling/) (stuck records) and [performance]({{ site.baseurl }}/kafka/performance/). Broker health covers [replication]({{ site.baseurl }}/kafka/replication/). Micrometer metrics come through [Actuator]({{ site.baseurl }}/boot/actuator/).

**Where it shows up.** Grafana dashboards per consumer group, alerts that page on growing lag, autoscaling consumers on lag (KEDA), and incident timelines.

</details>

## The idea

- **Alert on time lag or sustained growth**, not on a raw offset number (1,000 records may be seconds or hours depending on the topic).
- **Watch the shape:** steady high lag with steady processing means under-capacity; lag stuck on one partition means a poison record or hot partition; sawtooth lag means rebalances or batch jobs.
- **Autoscale consumers on lag** (KEDA's Kafka scaler) up to the partition count.
- **Broker health:** under-replicated and offline partitions, request latency, disk usage, controller status.
- **Client metrics:** produce error rate, record send rate, consumer poll and commit rates, rebalance counts, DLT rates.

## In code

```bash
kafka-consumer-groups.sh --bootstrap-server kafka:9092 --describe --group shipping
# TOPIC      PARTITION  CURRENT-OFFSET  LOG-END-OFFSET  LAG
# orders.v1  0          182340          182344          4
# orders.v1  3          120011          131998          11987     <- one stuck partition
```

```yaml
# Prometheus alert on lag (metric names from kafka-exporter)
- alert: KafkaConsumerLagGrowing
  expr: sum by (consumergroup, topic) (kafka_consumergroup_lag) > 10000
        and deriv(sum by (consumergroup, topic) (kafka_consumergroup_lag)[10m]) > 0
  for: 10m
  labels: { severity: page }
  annotations:
    summary: "Consumer group is falling behind (see the consumergroup and topic labels)"
```

```yaml
# KEDA: scale the shipping deployment on lag
apiVersion: keda.sh/v1alpha1
kind: ScaledObject
metadata: { name: shipping }
spec:
  scaleTargetRef: { name: shipping }
  minReplicaCount: 2
  maxReplicaCount: 12                  # = partitions
  triggers:
    - type: kafka
      metadata: { bootstrapServers: "kafka:9092", consumerGroup: shipping, topic: orders.v1, lagThreshold: "500" }
```

## Pitfalls & production gotchas

- **No lag monitoring**: delays discovered by customers.
- **Alerting on absolute lag** for bursty topics, causing noise.
- **Autoscaling beyond partitions**, adding idle pods.
- **Lag hidden by offset resets** (a group reset to latest looks healthy while data was skipped).

## Interview angle

> **What is consumer lag and why monitor it?** The gap between the newest records and a group's committed position; it's the main signal that consumers aren't keeping up.
>
> **Lag grows on one partition only. What do you suspect?** A poison record blocking that partition, or a hot partition from key skew.
>
> **How can you scale consumers automatically?** Autoscale on lag (for example with KEDA) up to the number of partitions.

## My notes

<p class="empty">Nothing here yet.</p>

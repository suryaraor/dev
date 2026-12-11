---
layout: concept
track: kafka
n: 15
slug: kafka-streams
title: "Kafka Streams & Stream Processing"
gist: "A Java library for stateful processing of topics: filters, joins, aggregations and windows, with local state backed by Kafka and exactly-once support."
layers: [service]
permalink: /kafka/kafka-streams/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Many event-driven needs are continuous computations: count orders per minute, join payments with orders, keep a running balance per account, flag accounts with five failed logins in ten minutes. You could write consumers that keep state in a database, but you'd be rebuilding partitioning, fault tolerance and exactly-once yourself.

**Kafka Streams** is a Java library (no separate cluster) for exactly this. You describe a topology: read **streams** of events and **tables** of current values, transform, join, aggregate over **windows**, and write results to topics. State lives in local stores backed by compacted changelog topics, so if an instance dies, another rebuilds its state and carries on.

**Words you'll meet below**

- **KStream**: an unbounded stream of events (each record is a new fact).
- **KTable**: a changelog viewed as a table (latest value per key).
- **Topology**: the graph of processing steps.
- **State store**: local key-value storage (RocksDB) for aggregations and joins, backed by a changelog topic.
- **Windowing**: grouping events by time (tumbling, hopping, sliding, session windows).
- **Repartitioning**: re-keying a stream, which writes through an internal topic.
- **Interactive queries**: reading state stores directly from the application.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Stream processing frameworks include Apache Flink (the most powerful, a separate cluster), Kafka Streams (a library), Spark Structured Streaming and streaming databases (ksqlDB, RisingWave, Materialize). Kafka Streams fits naturally into Spring Boot microservices.

**In this track.** It relies on [partitions]({{ site.baseurl }}/kafka/partitions/), [compaction]({{ site.baseurl }}/kafka/retention-compaction/) for changelogs and [exactly-once]({{ site.baseurl }}/kafka/exactly-once/) processing. It's a natural engine for [CQRS]({{ site.baseurl }}/micro/cqrs/) read models and [event sourcing]({{ site.baseurl }}/kafka/event-sourcing/) projections.

**Where it shows up.** Real-time aggregates and dashboards, fraud and anomaly rules, enrichment pipelines, and materialised views served from services.

</details>

## The idea

- **Streams vs tables:** a stream of `PaymentCompleted` events vs a table of the current balance per account.
- **Co-partitioning:** joins need both inputs keyed the same way with the same partition count; re-key with `selectKey` (adds a repartition topic).
- **Windows:** tumbling (fixed, non-overlapping), hopping (overlapping), sliding, session (activity-based); set a grace period for late events.
- **State:** RocksDB locally, changelog topic in Kafka; standby replicas speed up failover.
- **Scaling:** instances share work by partitions, like a consumer group.
- **Processing guarantee:** `exactly_once_v2` for correct aggregates.

## In code

```java
@Configuration
@EnableKafkaStreams
class FraudTopology {
    @Bean
    KStream<String, LoginFailed> failedLogins(StreamsBuilder builder) {
        KStream<String, LoginFailed> failures = builder.stream("auth.login-failed.v1",
                Consumed.with(Serdes.String(), loginFailedSerde));

        failures
            .groupByKey()                                                        // key = account id
            .windowedBy(TimeWindows.ofSizeAndGrace(Duration.ofMinutes(10), Duration.ofMinutes(1)))
            .count(Materialized.as("failed-logins-10m"))
            .toStream()
            .filter((window, count) -> count >= 5)
            .map((window, count) -> KeyValue.pair(window.key(), new AccountFlagged(window.key(), count, window.window().endTime())))
            .to("fraud.account-flagged.v1", Produced.with(Serdes.String(), flaggedSerde));
        return failures;
    }
}
```

```yaml
spring:
  kafka:
    streams:
      application-id: fraud-rules           # also the consumer group and state-store prefix
      properties:
        processing.guarantee: exactly_once_v2
        num.standby.replicas: 1
```

## Pitfalls & production gotchas

- **Unexpected repartition topics** from re-keying, adding latency and storage.
- **Joining non-co-partitioned topics**, which fails at startup or silently misbehaves.
- **Large state** making restarts slow while changelogs restore; use standbys and persistent volumes.
- **Late events dropped** because the grace period was too short.
- **Changing the topology** of a running app, breaking state store compatibility; plan resets.

## Interview angle

> **KStream vs KTable?** A KStream is a sequence of independent events; a KTable is the latest value per key, updated by a changelog.
>
> **How does Kafka Streams handle failures with state?** State stores are backed by compacted changelog topics; another instance restores the state from the changelog and continues.
>
> **What is co-partitioning?** Joined inputs must share key and partition count so matching keys are processed by the same task.

## My notes

<p class="empty">Nothing here yet.</p>

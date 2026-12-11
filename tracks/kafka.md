---
layout: track
slug: kafka
title: "Kafka & Event Streaming"
permalink: /kafka/
---

## Why this track

Kafka looks simple from a Spring service: send with `KafkaTemplate`, receive with `@KafkaListener`. The surprises come later: duplicates after a rebalance, a poison record blocking a partition for hours, events out of order, data lost because of an old `acks` setting, or a consumer twenty minutes behind with no alert. This track builds the mental model (a replicated, partitioned log), then covers producers, consumers and groups, delivery guarantees and ordering, error handling, schemas, operations, and stream processing with Kafka Streams.

### At a glance

| | |
|---|---|
| Stack | Apache Kafka 4.x (KRaft), Spring for Apache Kafka 3.3, Kafka Streams, Schema Registry, Debezium |
| Prerequisites | [Spring Boot](../boot/); the [Microservices](../micro/) track's event pages help |
| The one-sentence summary | Key for ordering, commit after processing, make every consumer idempotent, and watch lag |

### Track map

**1 · The log**: [Kafka in one page](kafka-basics/) · [Partitions & keys](partitions/) · [Replication & durability](replication/) · [Retention & compaction](retention-compaction/)

**2 · Producing & consuming**: [Producers](producers/) · [Consumers & the poll loop](consumers/) · [Consumer groups](consumer-groups/) · [Offsets & commits](offsets/) · [Spring for Apache Kafka](spring-kafka/)

**3 · Guarantees**: [Delivery semantics](delivery-semantics/) · [Ordering](ordering/) · [Error handling & DLTs](error-handling/) · [Exactly-once transactions](exactly-once/) · [Schemas & registry](schemas/)

**4 · Building with streams**: [Kafka Streams](kafka-streams/) · [Event sourcing](event-sourcing/) · [Kafka Connect & CDC](kafka-connect/)

**5 · Running it**: [Throughput & sizing](performance/) · [Consumer lag & monitoring](consumer-lag/) · [Kafka, RabbitMQ or a cloud queue?](choosing-a-broker/)

## My notes

<p class="empty">Nothing here yet.</p>

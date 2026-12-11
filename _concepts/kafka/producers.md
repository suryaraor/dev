---
layout: concept
track: kafka
n: 3
slug: producers
title: "Producers: Acks, Batching & Idempotence"
gist: "How records get from your service to Kafka safely and fast: acknowledgements, retries, the idempotent producer, batching and compression."
layers: [service]
permalink: /kafka/producers/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Sending a record looks simple: `kafkaTemplate.send(topic, key, value)`. Behind it, the producer buffers records, groups them into **batches** per partition, compresses them, sends them to the partition's leader broker, and waits for an **acknowledgement**. Settings decide the trade-off between speed and safety.

The key one is `acks`. With `acks=all`, the leader confirms only once all in-sync replicas have the record, so a broker crash can't lose it. The **idempotent producer** (on by default in modern clients) adds sequence numbers so retries after a network error don't write duplicates. Together they make "sent" mean "safely stored".

**Words you'll meet below**

- **`acks`**: 0 (don't wait), 1 (leader wrote it), `all` (all in-sync replicas have it).
- **Idempotent producer**: deduplicates retried sends using a producer id and sequence numbers.
- **`linger.ms` / `batch.size`**: how long to wait to fill a batch / maximum batch size.
- **Compression**: `lz4`, `zstd`, `snappy` or `gzip` applied per batch.
- **`delivery.timeout.ms`**: the upper bound for a send, including retries.
- **Send callback / future**: how you learn whether a record was stored.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Since Kafka 3.0, producers default to `acks=all` and `enable.idempotence=true`, closing the most common data-loss and duplication gaps. Batching and compression are why Kafka can handle huge volumes on modest hardware.

**In this track.** Producer durability depends on topic [replication]({{ site.baseurl }}/kafka/replication/) settings (`min.insync.replicas`); idempotence is the base for [exactly-once]({{ site.baseurl }}/kafka/exactly-once/) transactions; ordering guarantees are in [ordering]({{ site.baseurl }}/kafka/ordering/). In Spring, see [Spring for Apache Kafka]({{ site.baseurl }}/kafka/spring-kafka/). Reliable publishing from a database uses the [outbox]({{ site.baseurl }}/micro/outbox/).

**Where it shows up.** `spring.kafka.producer.*` settings, lost events after broker restarts on old configs, throughput tuning, and send failures logged (or not) by callbacks.

</details>

## The idea

- **Keep the safe defaults**: `acks=all`, idempotence on, `retries` high, bounded by `delivery.timeout.ms` (2 minutes default).
- **Handle the result**: `send` is asynchronous; check the returned future or callback, and decide what to do on failure (retry later, outbox, alert). Fire-and-forget loses data silently.
- **Throughput:** `linger.ms` of 5 to 20 ms and `compression.type=zstd` or `lz4` greatly increase batch efficiency at slight latency cost.
- **Ordering with retries:** idempotence keeps order with up to 5 in-flight requests per connection.
- **Record size:** default max is about 1 MB; large payloads belong in object storage with a reference in the event.
- **Close or reuse producers**: one producer per application is normal; they're thread-safe.

## In code

```yaml
spring:
  kafka:
    bootstrap-servers: kafka-0:9092,kafka-1:9092,kafka-2:9092
    producer:
      acks: all
      key-serializer: org.apache.kafka.common.serialization.StringSerializer
      value-serializer: org.springframework.kafka.support.serializer.JsonSerializer
      compression-type: zstd
      properties:
        enable.idempotence: true
        linger.ms: 10
        delivery.timeout.ms: 120000
```

```java
// wait for the broker's ack where it matters (for example in an outbox relay)
SendResult<String, OrderPlaced> r = kafka.send("orders.v1", id, event).get(10, TimeUnit.SECONDS);
log.debug("stored at {}-{}@{}", r.getRecordMetadata().topic(), r.getRecordMetadata().partition(), r.getRecordMetadata().offset());

// or asynchronously, never ignoring failures
kafka.send("audit.v1", id, event).whenComplete((res, ex) -> {
    if (ex != null) { metrics.counter("audit.send.failed").increment(); log.error("audit event lost for {}", id, ex); }
});
```

## Pitfalls & production gotchas

- **`acks=1` or `0`** (from old configs or blog posts) losing records when a leader fails.
- **Ignoring send results**, so failures vanish.
- **Sending inside a database transaction** without an outbox (the dual-write problem).
- **Huge records** rejected with `RecordTooLargeException`, or slowing everything.
- **Creating a producer per request**, wasting connections and losing batching.

## Interview angle

> **What does `acks=all` mean?** The leader acknowledges only after all in-sync replicas have the record, so it survives a broker failure (with `min.insync.replicas` of at least 2).
>
> **What does the idempotent producer prevent?** Duplicate records in a partition caused by retrying a send whose acknowledgement was lost.
>
> **How do you increase producer throughput?** Larger batches via `linger.ms` and `batch.size`, compression, and enough partitions to parallelise.

## My notes

<p class="empty">Nothing here yet.</p>

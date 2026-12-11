---
layout: concept
track: kafka
n: 18
slug: performance
title: "Throughput, Latency & Sizing"
gist: "Batching, compression, partition counts and consumer parallelism decide how fast data flows; measure end-to-end latency, not just broker metrics."
layers: [service, container]
permalink: /kafka/performance/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Kafka can move enormous volumes, but a given pipeline is only as fast as its slowest part: a producer sending one record at a time, too few partitions to parallelise consumers, a consumer doing a database round trip per record, or a broker short on disk throughput.

Performance tuning is mostly about the ends, not the middle. Producers should **batch** and **compress**. Topics need enough **partitions** for the consumer parallelism you need. Consumers should process in **batches** where possible and avoid blocking calls. And you should measure **end-to-end latency** (from event creation to processing), because that's what users experience.

**Words you'll meet below**

- **Throughput**: records or bytes per second.
- **End-to-end latency**: time from produce to consumer processing.
- **Batching**: grouping records into fewer requests (producer) or fewer database writes (consumer).
- **Compression ratio**: how much batching plus compression shrinks data.
- **Fetch settings**: `fetch.min.bytes`, `fetch.max.wait.ms`, `max.partition.fetch.bytes`.
- **Back-of-the-envelope sizing**: estimating partitions and brokers from expected volume.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Kafka's performance comes from sequential I/O, the OS page cache and batching; brokers rarely bottleneck before networks and disks do. Benchmark tools (`kafka-producer-perf-test`, OpenMessaging Benchmark) help set expectations for your hardware.

**In this track.** Tuning touches [producers]({{ site.baseurl }}/kafka/producers/), [consumers]({{ site.baseurl }}/kafka/consumers/), [partitions]({{ site.baseurl }}/kafka/partitions/) and [replication]({{ site.baseurl }}/kafka/replication/); the effect shows in [consumer lag]({{ site.baseurl }}/kafka/consumer-lag/). Consumer bulk writes use [JPA batching]({{ site.baseurl }}/jpa/batching/) or JDBC.

**Where it shows up.** Capacity planning for new topics, backlogs during traffic peaks, "Kafka is slow" tickets that turn out to be the consumer, and cloud bills for over-provisioned clusters.

</details>

## The idea

- **Producer:** `linger.ms` 5 to 20, `batch.size` 64 to 256 KB, `compression.type=zstd` or `lz4`; avoid synchronous `send().get()` per record on hot paths.
- **Partitions:** target throughput ÷ per-consumer throughput, with headroom; consumer processing speed is usually the limit.
- **Consumer:** batch listeners plus bulk inserts; parallelism across partitions (and pods); avoid per-record remote calls, or make them concurrent per key.
- **Fetch tuning:** larger `fetch.min.bytes` for throughput, smaller for latency.
- **Measure:** produce rate, consume rate, lag, end-to-end latency (timestamp in the record vs processing time), broker CPU, disk and network.
- **Sizing example:** 20 MB/s in, RF 3, 7 days retention needs about 20 × 3 × 604,800 s ≈ 36 TB of broker storage before compression.

## In code

```bash
# quick producer benchmark against a test topic
kafka-producer-perf-test.sh --topic perf-test --num-records 5000000 --record-size 512 \
  --throughput -1 --producer-props bootstrap.servers=kafka:9092 acks=all linger.ms=10 compression.type=zstd

# consumer side
kafka-consumer-perf-test.sh --bootstrap-server kafka:9092 --topic perf-test --messages 5000000 --group perf
```

```java
// measure end-to-end latency in the consumer
@KafkaListener(topics = "orders.v1", groupId = "shipping")
void on(ConsumerRecord<String, OrderPlaced> rec) {
    meterRegistry.timer("kafka.e2e.latency", "topic", rec.topic())
                 .record(Duration.ofMillis(System.currentTimeMillis() - rec.timestamp()));
    shipments.prepare(rec.value().orderId());
}
```

## Pitfalls & production gotchas

- **Per-record database round trips** in consumers limiting throughput to a few hundred per second.
- **`send().get()` for every record**, turning batching off in practice.
- **Too many partitions** for small topics, wasting broker resources.
- **Benchmarking with tiny records or no replication**, giving unrealistic numbers.
- **Ignoring disk and network limits** in cloud instance choices.

## Interview angle

> **How do you increase Kafka throughput?** Producer batching and compression, more partitions with more consumers, consumer-side batching, and removing per-record blocking calls.
>
> **What usually limits a Kafka pipeline?** Consumer processing (database writes, remote calls) far more often than the brokers.
>
> **How would you estimate storage for a topic?** Ingest rate × replication factor × retention period, adjusted for compression.

## My notes

<p class="empty">Nothing here yet.</p>

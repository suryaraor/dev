---
layout: concept
track: kafka
n: 14
slug: retention-compaction
title: "Retention & Log Compaction"
gist: "Delete old segments by time or size, or compact a topic to keep the latest value per key, turning it into a durable changelog."
layers: [container]
permalink: /kafka/retention-compaction/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Kafka doesn't delete records when they're read. It removes them according to the topic's **cleanup policy**. With **delete** (the default), whole log segments older than the retention time (7 days by default) or beyond a size limit are removed. That's right for event streams where old events eventually stop mattering.

With **compact**, Kafka keeps at least the **latest record for every key** and gradually removes older ones. A compacted topic becomes a durable table of current values: the latest price per product, the current profile per customer. A record with a null value (a **tombstone**) deletes the key. New consumers can rebuild the full current state by reading the topic from the beginning.

**Words you'll meet below**

- **Cleanup policy**: `delete`, `compact`, or both.
- **`retention.ms` / `retention.bytes`**: how long / how much to keep under `delete`.
- **Segment**: a file of the partition log; deletion and compaction work per segment.
- **Log compaction**: keeping only the latest value per key.
- **Tombstone**: a record with a null value, marking a key as deleted.
- **Tiered storage**: moving older segments to object storage (Kafka 3.6+ / 4.x).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Compacted topics are how Kafka stores its own consumer offsets and how Kafka Streams backs its state stores (changelogs). Tiered storage makes long retention affordable, so topics can serve as long-term event history.

**In this track.** Compacted topics feed [Kafka Streams]({{ site.baseurl }}/kafka/kafka-streams/) tables and [Kafka Connect]({{ site.baseurl }}/kafka/kafka-connect/) CDC; long retention enables [event sourcing]({{ site.baseurl }}/kafka/event-sourcing/) and replay of [offsets]({{ site.baseurl }}/kafka/offsets/). Retention must exceed the worst consumer lag ([consumer lag]({{ site.baseurl }}/kafka/consumer-lag/)).

**Where it shows up.** Topic configs per use case, reference-data topics, GDPR deletion with tombstones, and disk-usage alarms on brokers.

</details>

## The idea

- **Event streams:** `delete` with retention longer than your longest plausible consumer outage plus replay needs (7 to 30 days is common, longer with tiered storage).
- **Current-state topics:** `compact`, keyed by entity id; consumers bootstrap by reading from the start.
- **`compact,delete`** keeps latest values but also drops keys older than retention.
- **Tombstones** are kept for `delete.retention.ms` (1 day default) so consumers can see deletions; consumers offline longer may miss them.
- **Compaction isn't immediate:** the active segment is never compacted; duplicates per key can exist for a while.
- **Personal data:** compaction plus tombstones can implement deletion; encrypting per-user data and discarding keys (crypto-shredding) works for immutable streams.

## In code

```bash
# event stream: 14 days
kafka-configs.sh --bootstrap-server kafka:9092 --alter --entity-type topics --entity-name orders.v1 \
  --add-config retention.ms=1209600000

# current state per product: compacted
kafka-topics.sh --bootstrap-server kafka:9092 --create --topic product-prices.v1 --partitions 6 --replication-factor 3 \
  --config cleanup.policy=compact --config min.compaction.lag.ms=60000 --config segment.ms=3600000
```

```java
// upsert and delete in a compacted topic
kafka.send("product-prices.v1", "TEA-001", new Price("TEA-001", new BigDecimal("8.50")));
kafka.send("product-prices.v1", "TEA-002", null);          // tombstone: TEA-002 is gone
```

## Pitfalls & production gotchas

- **Retention shorter than consumer downtime**, so a consumer returning from a long outage finds its offset deleted (and resets according to `auto.offset.reset`).
- **Compacting a topic without keys** (fails) or with unstable keys.
- **Expecting compaction to deduplicate immediately**.
- **Infinite retention without tiered storage**, filling broker disks.
- **Tombstones expiring** before slow consumers see them, leaving deleted data in their stores.

## Interview angle

> **What is log compaction?** A cleanup policy that keeps at least the latest record per key, turning a topic into a durable table of current values.
>
> **What is a tombstone?** A record with a key and null value that marks the key as deleted in a compacted topic.
>
> **How should you choose retention for an event topic?** Longer than the worst-case consumer outage and replay window, balanced against storage cost.

## My notes

<p class="empty">Nothing here yet.</p>

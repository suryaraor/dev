---
layout: concept
track: kafka
n: 1
slug: kafka-basics
title: "Kafka in One Page: The Distributed Log"
gist: "Kafka stores events in durable, append-only, partitioned logs that many consumers read independently at their own pace."
layers: [service, container]
permalink: /kafka/kafka-basics/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Most message brokers are like a post office: a message is delivered to a recipient and then it's gone. **Kafka** is more like a shared, append-only notebook. Producers write records at the end of a **topic**; Kafka keeps them for a configured time (days, weeks, forever); and any number of consumers read the notebook from wherever they like, each tracking its own position.

That one design choice explains Kafka's strengths: many independent consumers of the same data, replay from the past, very high throughput through sequential disk writes, and durability through replication across **brokers**. It also explains what it isn't: a task queue with per-message acknowledgements and routing rules.

**Words you'll meet below**

- **Record (message, event)**: a key, a value, headers and a timestamp.
- **Topic**: a named stream of records.
- **Partition**: an ordered, append-only log; a topic is split into partitions.
- **Offset**: a record's position within a partition.
- **Broker**: a Kafka server storing partitions; a **cluster** is several brokers.
- **Producer / consumer**: writes records / reads records.
- **KRaft**: Kafka's built-in consensus (replacing ZooKeeper since Kafka 4.0).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Kafka was built at LinkedIn around 2010 and open-sourced through Apache. It became the backbone of event-driven architectures and data pipelines; managed versions include Confluent Cloud, Amazon MSK and Aiven, and compatible implementations include Redpanda and WarpStream. The log abstraction is described in Jay Kreps' essay "The Log".

**In this track.** Next come [partitions]({{ site.baseurl }}/kafka/partitions/), [producers]({{ site.baseurl }}/kafka/producers/), [consumers]({{ site.baseurl }}/kafka/consumers/) and [consumer groups]({{ site.baseurl }}/kafka/consumer-groups/), then delivery guarantees, schemas, operations and stream processing. It's the transport for the [event-driven architecture]({{ site.baseurl }}/micro/event-driven/) patterns.

**Where it shows up.** Service events (`orders.v1`), change data capture from databases, log and metrics pipelines, clickstreams, and feeding analytics and ML platforms.

</details>

## The idea

- **Write once, read many:** each consumer group reads the whole topic independently; adding a consumer doesn't affect others.
- **Retention, not deletion on read:** records stay until the retention time or size is exceeded (or forever with [compaction]({{ site.baseurl }}/kafka/retention-compaction/)).
- **Replay:** reset a consumer group's offsets to reprocess history after fixing a bug or to build a new service's state.
- **Throughput:** sequential appends, batching, compression and zero-copy reads give hundreds of MB/s per broker.
- **Durability:** each partition is replicated to several brokers.
- **Not a database or a task queue:** no queries by field, no per-message routing, no individual delays (though Kafka 4's share groups add queue-like consumption).

## In code

```text
Topic orders.v1 (3 partitions)
partition 0: [0 OrderPlaced#12][1 OrderPaid#12][2 OrderPlaced#15] ...  -> appends at the end
partition 1: [0 OrderPlaced#7 ][1 OrderShipped#7] ...
partition 2: [0 OrderPlaced#9 ] ...

consumer group "shipping"  reads p0@2, p1@1, p2@0   (its own offsets)
consumer group "analytics" reads p0@0, p1@0, p2@0   (replaying from the start)
```

```bash
# local Kafka (KRaft) and a quick tour with the CLI tools
docker run -d --name kafka -p 9092:9092 apache/kafka:4.1.0
kafka-topics.sh --bootstrap-server localhost:9092 --create --topic orders.v1 --partitions 3 --replication-factor 1
kafka-console-producer.sh --bootstrap-server localhost:9092 --topic orders.v1 --property parse.key=true --property key.separator=:
kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic orders.v1 --from-beginning --group demo
```

## Pitfalls & production gotchas

- **Using Kafka as a job queue** with long, uneven tasks: one slow message blocks its partition.
- **Expecting global ordering** across a topic; order exists only within a partition.
- **Short retention** removing data a lagging consumer hasn't read yet.
- **Treating topics as private implementation details** when other teams depend on them; they're contracts.

## Interview angle

> **How is Kafka different from a traditional message queue?** It's a durable, replicated log: messages aren't removed when read, many consumer groups read independently, and consumers can replay.
>
> **What is an offset?** A record's position in a partition; consumers track the offset they've processed up to.
>
> **Why is Kafka so fast?** Sequential disk appends, batching, compression, page-cache use and zero-copy transfer to consumers.

## My notes

<p class="empty">Nothing here yet.</p>

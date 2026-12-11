---
layout: concept
track: kafka
n: 2
slug: partitions
title: "Partitions & Keys"
gist: "Partitions are Kafka's unit of parallelism and ordering; the record key decides the partition, so it decides what stays in order."
layers: [service, container]
permalink: /kafka/partitions/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A topic is split into **partitions**, each an independent ordered log stored on a broker. Partitions are how Kafka scales: different partitions live on different brokers, producers write to them in parallel, and different consumers in a group read different partitions at the same time.

Which partition does a record go to? By default, the **hash of its key**. All records with the same key (say, the same order id) land in the same partition, so they're read in the order they were written. Choosing keys and the number of partitions are the most consequential decisions in a Kafka design.

**Words you'll meet below**

- **Partition count**: how many partitions a topic has; sets maximum consumer parallelism.
- **Partition key**: the record key hashed to choose a partition.
- **Default partitioner**: murmur2 hash of the key modulo partitions; keyless records are spread in sticky batches.
- **Hot partition**: one partition receiving far more traffic than others (a skewed key).
- **Leader / follower**: the broker serving a partition and the brokers replicating it.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Partitioning by key is the same idea as [hash tables](https://suryarao.in/msds/ds/hash-tables/) and database sharding: a deterministic function spreads data and keeps related items together. Changing the number of buckets reshuffles keys, which is why increasing partitions later breaks key-to-partition mapping.

**In this track.** Partitions set [consumer group]({{ site.baseurl }}/kafka/consumer-groups/) parallelism and per-key [ordering]({{ site.baseurl }}/kafka/ordering/); they're replicated for [durability]({{ site.baseurl }}/kafka/replication/); their count is a [performance]({{ site.baseurl }}/kafka/performance/) decision. Keys usually are aggregate ids from [event-driven]({{ site.baseurl }}/micro/event-driven/) designs.

**Where it shows up.** Topic creation in infrastructure code, consumer scaling limits ("we added pods but lag didn't drop"), and hot-partition incidents from a single huge customer.

</details>

## The idea

- **Key by the entity whose events must stay in order**: order id, account id, device id.
- **Partition count:** enough for the consumer parallelism you'll need in a couple of years (and throughput per partition, often a few MB/s to tens of MB/s); common choices are 6, 12, 24 or 48. Too many partitions cost memory, file handles and failover time.
- **Adding partitions later** changes which partition each key maps to, so new records for a key may go elsewhere than old ones: ordering breaks across the change. Plan, or migrate to a new topic.
- **Skew:** a few dominant keys create hot partitions; consider composite keys (for example customer id plus order id) if per-customer ordering isn't needed.
- **Null keys** spread load evenly but give no ordering.

## In code

```java
// key = order id: all events of an order go to one partition, in order
kafka.send("orders.v1", order.id().toString(), new OrderPlaced(order.id(), order.total()));

// topic definition as code (Spring creates it at startup if missing; often managed by platform tooling instead)
@Bean
NewTopic ordersTopic() {
    return TopicBuilder.name("orders.v1").partitions(12).replicas(3)
            .config(TopicConfig.MIN_IN_SYNC_REPLICAS_CONFIG, "2")
            .config(TopicConfig.RETENTION_MS_CONFIG, String.valueOf(Duration.ofDays(7).toMillis()))
            .build();
}
```

```bash
# where do my keys land? per-partition sizes reveal hot partitions
kafka-log-dirs.sh --bootstrap-server kafka:9092 --describe --topic-list orders.v1
```

## Pitfalls & production gotchas

- **Too few partitions**: you can't run more active consumers in a group than partitions.
- **Increasing partitions on a keyed topic** and breaking per-key ordering.
- **Keying by a low-cardinality value** (country, status) creating a few giant partitions.
- **Thousands of tiny topics and partitions** stressing the cluster.

## Interview angle

> **What determines which partition a record goes to?** The partitioner, by default a hash of the key modulo the partition count; keyless records are spread across partitions.
>
> **How do you choose the number of partitions?** From required consumer parallelism and throughput, with headroom, since increasing later breaks key mapping.
>
> **What is a hot partition and how do you fix it?** A partition receiving disproportionate traffic due to skewed keys; choose a higher-cardinality key or split heavy keys.

## My notes

<p class="empty">Nothing here yet.</p>

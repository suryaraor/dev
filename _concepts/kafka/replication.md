---
layout: concept
track: kafka
n: 13
slug: replication
title: "Replication, ISR & Durability"
gist: "Each partition has a leader and followers; acks=all with min.insync.replicas=2 and replication factor 3 is the standard for not losing data."
layers: [container]
permalink: /kafka/replication/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Kafka keeps each partition on several brokers: one **leader** handles reads and writes, and **followers** copy its log. Followers that are fully caught up form the **in-sync replica set** (ISR). If the leader fails, a follower from the ISR becomes the new leader, with no data loss.

Whether you can lose data depends on three settings working together: the topic's **replication factor**, its **`min.insync.replicas`**, and the producer's **`acks`**. The widely used combination (3, 2, `all`) means every acknowledged write is on at least two brokers, and the cluster tolerates one broker down without stopping writes.

**Words you'll meet below**

- **Replication factor (RF)**: how many copies of each partition exist.
- **Leader / follower**: the replica serving clients / replicas copying from the leader.
- **ISR**: in-sync replicas, those caught up with the leader.
- **`min.insync.replicas`**: the minimum ISR size for `acks=all` writes to succeed.
- **Unclean leader election**: allowing an out-of-sync replica to become leader (possible data loss).
- **Rack awareness**: spreading replicas across racks or availability zones.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Leader-follower replication with a quorum-like rule is a standard distributed-storage design (compare database [replication]({{ site.baseurl }}/db/replication/)). Kafka's KRaft controller quorum (Raft-based) manages metadata and leader elections since ZooKeeper's removal. Multi-region setups use MirrorMaker 2 or cluster linking.

**In this track.** Durability completes the [producer]({{ site.baseurl }}/kafka/producers/) side of [delivery semantics]({{ site.baseurl }}/kafka/delivery-semantics/); partition leadership spreads load as in [partitions]({{ site.baseurl }}/kafka/partitions/); broker health is part of [performance]({{ site.baseurl }}/kafka/performance/) and monitoring.

**Where it shows up.** Topic defaults in infrastructure code, `NotEnoughReplicasException` during broker maintenance, availability-zone outages, and managed-service settings.

</details>

## The idea

- **RF 3, `min.insync.replicas` 2, `acks=all`**: survives one broker failure without losing acknowledged data or availability.
- **RF 3 with min ISR 3** halts writes when any broker is down; **min ISR 1** with `acks=all` can lose data if the only in-sync replica dies.
- **Keep unclean leader election disabled** (default) unless availability matters more than data.
- **Spread replicas across zones** with `broker.rack` and rack-aware placement.
- **Under-replicated partitions** are the key health metric: replicas falling behind mean reduced durability.
- **Rolling restarts** one broker at a time, waiting for ISR to recover.

## In code

```properties
# broker defaults (server.properties)
default.replication.factor=3
min.insync.replicas=2
unclean.leader.election.enable=false
broker.rack=us-east-1a
```

```bash
kafka-topics.sh --bootstrap-server kafka:9092 --describe --topic orders.v1
# Topic: orders.v1  Partition: 0  Leader: 2  Replicas: 2,0,1  Isr: 2,0,1
# Topic: orders.v1  Partition: 1  Leader: 0  Replicas: 0,1,2  Isr: 0,1      <- broker 2 behind on p1

kafka-topics.sh --bootstrap-server kafka:9092 --describe --under-replicated-partitions
```

## Pitfalls & production gotchas

- **RF 1 in production** (dev defaults leaking), so one disk failure loses data.
- **`acks=all` with `min.insync.replicas=1`**, which acknowledges after one copy when followers lag.
- **All replicas in one zone**, lost together in a zone outage.
- **Restarting brokers too quickly** during upgrades, taking partitions below min ISR and failing producers.

## Interview angle

> **How does Kafka avoid data loss when a broker fails?** Partitions are replicated; with `acks=all` and `min.insync.replicas` of 2, acknowledged writes exist on at least two brokers and a caught-up follower becomes leader.
>
> **What is the ISR?** The set of replicas fully caught up with the leader; only they're eligible for clean leader election.
>
> **What happens if the ISR drops below `min.insync.replicas`?** Producers using `acks=all` get errors (`NotEnoughReplicas`) until replicas catch up; reads continue.

## My notes

<p class="empty">Nothing here yet.</p>

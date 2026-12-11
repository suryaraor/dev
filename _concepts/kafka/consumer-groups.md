---
layout: concept
track: kafka
n: 5
slug: consumer-groups
title: "Consumer Groups & Rebalancing"
gist: "Consumers sharing a group id split a topic's partitions between them; rebalances reassign partitions when members join or leave."
layers: [service, container]
permalink: /kafka/consumer-groups/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A **consumer group** is a set of consumers sharing a `group.id`. Kafka assigns each partition of the subscribed topics to exactly one consumer in the group, so the group processes the topic in parallel without two members handling the same record. Different groups are independent: the shipping group and the analytics group each read every record.

When a consumer joins, leaves, crashes or is too slow, the group **rebalances**: partitions are reassigned. Rebalances are necessary but disruptive: processing pauses, and records not yet committed get reprocessed. Kafka's newer protocols and Spring's settings aim to make them rare and cheap.

**Words you'll meet below**

- **`group.id`**: the identity shared by a group's members.
- **Assignment**: which partitions each member owns.
- **Group coordinator**: the broker managing a group's membership and offsets.
- **Rebalance**: reassigning partitions after membership changes.
- **Cooperative / incremental rebalancing**: moving only the partitions that need to move.
- **Static membership**: `group.instance.id`, letting a restarting member reclaim its partitions without a rebalance.
- **Share group**: Kafka 4's queue-style groups where several consumers can share a partition's records.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Group membership is a classic distributed-systems coordination problem. Kafka moved from "stop the world" eager rebalancing to cooperative rebalancing (Kafka 2.4) and then to the broker-driven consumer protocol (KIP-848, generally available in Kafka 4.0), which removes most global pauses.

**In this track.** Groups distribute [partitions]({{ site.baseurl }}/kafka/partitions/) among [consumers]({{ site.baseurl }}/kafka/consumers/), store [offsets]({{ site.baseurl }}/kafka/offsets/) per group, and their health is visible as [consumer lag]({{ site.baseurl }}/kafka/consumer-lag/). Rebalance duplicates are why consumers must be [idempotent]({{ site.baseurl }}/micro/idempotent-consumers/).

**Where it shows up.** Kubernetes deployments scaling consumers, rolling restarts causing rebalance storms, and "one pod is idle" questions.

</details>

## The idea

- **One group per logical application** (all instances of the shipping service share `shipping`); a new application gets a new group and reads independently.
- **Max useful members = partitions**; extra members sit idle as hot standbys.
- **Minimise rebalances:** use the new consumer protocol (`group.protocol=consumer`) on Kafka 4 clients and brokers, or cooperative sticky assignment on older setups; static membership for stateful consumers; keep processing under the poll interval.
- **Rolling deploys** cause several rebalances; static membership and the new protocol reduce the impact.
- **Commit before losing partitions**: Spring's container commits pending offsets on revocation.

## In code

```yaml
spring:
  kafka:
    consumer:
      group-id: shipping
      properties:
        group.protocol: consumer                 # KIP-848, Kafka 4.x brokers and clients
        # older clusters instead:
        # partition.assignment.strategy: org.apache.kafka.clients.consumer.CooperativeStickyAssignor
        # group.instance.id: ${HOSTNAME}         # static membership in a StatefulSet
```

```bash
kafka-consumer-groups.sh --bootstrap-server kafka:9092 --describe --group shipping
# GROUP     TOPIC      PARTITION  CURRENT-OFFSET  LOG-END-OFFSET  LAG   CONSUMER-ID       HOST
# shipping  orders.v1  0          18234           18240           6     consumer-1-a1...  /10.0.3.17
# shipping  orders.v1  1          17990           17990           0     consumer-1-b7...  /10.0.4.22
```

## Pitfalls & production gotchas

- **Two different services accidentally sharing a group id**, each getting only half the records.
- **Scaling pods beyond partitions** and expecting more throughput.
- **Rebalance storms** from slow handlers or frequent restarts, with lag growing during each pause.
- **Changing `group.id`** on deploy (for example including a version), restarting from `auto.offset.reset` and reprocessing or skipping data.

## Interview angle

> **What is a consumer group?** Consumers sharing a group id; each partition is assigned to one member, so the group processes the topic in parallel, independently of other groups.
>
> **What triggers a rebalance?** Members joining, leaving, crashing, missing heartbeats or exceeding the poll interval, and subscription or partition changes.
>
> **How do you reduce rebalance impact?** The new consumer group protocol or cooperative assignment, static membership, and keeping processing within the poll interval.

## My notes

<p class="empty">Nothing here yet.</p>

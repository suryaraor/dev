---
layout: concept
track: kafka
n: 10
slug: exactly-once
title: "Kafka Transactions & Exactly-Once Processing"
gist: "Atomically consume, produce and commit offsets, so a Kafka-to-Kafka pipeline neither loses nor duplicates results."
layers: [service]
permalink: /kafka/exactly-once/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A typical stream job reads a record, computes something, writes a result to another topic, and commits its offset. If it crashes after writing the result but before committing, the record is processed again and the result is written twice. For a running total or a billing pipeline, that's a wrong number.

**Kafka transactions** make the whole step atomic: the output records and the consumer's offset commit are written in one transaction. Either all become visible, or none do. Consumers reading the output with `isolation.level=read_committed` never see results from aborted transactions. This is what Kafka calls **exactly-once semantics**, and it applies as long as both input and output are Kafka.

**Words you'll meet below**

- **Transactional producer**: a producer with a `transactional.id`, able to write atomically to several partitions.
- **`sendOffsetsToTransaction`**: committing consumer offsets as part of a producer transaction.
- **`read_committed` / `read_uncommitted`**: consumer isolation levels for transactional data.
- **Transaction coordinator**: the broker component managing a transaction's state.
- **Zombie fencing**: preventing an old instance with the same transactional id from writing after a new one takes over.
- **`exactly_once_v2`**: Kafka Streams' processing guarantee setting.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Kafka added idempotent producers and transactions in version 0.11 (2017). Kafka Streams and Flink build exactly-once processing on them. The guarantee stops at Kafka's boundary: writes to databases or calls to APIs need idempotency or their own transactional mechanisms.

**In this track.** Transactions build on the [idempotent producer]({{ site.baseurl }}/kafka/producers/) and [offset commits]({{ site.baseurl }}/kafka/offsets/), complete the picture in [delivery semantics]({{ site.baseurl }}/kafka/delivery-semantics/), and are used by [Kafka Streams]({{ site.baseurl }}/kafka/kafka-streams/). For database side effects, see [idempotent consumers]({{ site.baseurl }}/micro/idempotent-consumers/).

**Where it shows up.** Consume-transform-produce services, Kafka Streams apps, and Spring Kafka's `transaction-id-prefix` setting.

</details>

## The idea

- **Consume-process-produce** in one transaction: begin, send outputs, send the consumed offsets to the transaction, commit.
- **Downstream consumers** must use `isolation.level=read_committed`, or they'll see aborted records.
- **Each producer instance needs a stable, unique `transactional.id`** for fencing; Spring generates them from a prefix.
- **Costs:** extra latency (commits every few hundred ms), more broker work; batch per transaction.
- **Database + Kafka atomically?** Not with Kafka transactions; use the outbox, or database-first with idempotent consumers. Spring's attempts to synchronise a DB and Kafka transaction are best-effort, not atomic.

## In code

```yaml
spring:
  kafka:
    producer:
      transaction-id-prefix: fx-converter-${HOSTNAME}-
    consumer:
      isolation-level: read_committed
      enable-auto-commit: false
```

```java
// with a transaction-id-prefix, the listener container runs each batch in a Kafka transaction:
// outputs and the consumed offsets commit together, or the batch is retried
@KafkaListener(topics = "payments.v1", groupId = "fx-converter")
public void convert(PaymentCompleted p) {
    var usd = fx.toUsd(p.amount(), p.currency());              // pure computation, no external side effects
    kafka.send("payments-usd.v1", p.accountId(), new PaymentInUsd(p.eventId(), p.accountId(), usd));
}

// Kafka Streams equivalent: one setting
// processing.guarantee=exactly_once_v2
```

## Pitfalls & production gotchas

- **Consumers left on `read_uncommitted`** reading aborted output.
- **Side effects inside the transactional handler** (DB writes, HTTP calls) repeated when the Kafka transaction aborts and retries.
- **Long transactions** delaying all `read_committed` consumers of those partitions (they can't read past an open transaction).
- **Unstable transactional ids** across restarts, breaking fencing.

## Interview angle

> **How does Kafka achieve exactly-once processing?** Idempotent producers plus transactions that atomically write output records and consumer offsets; readers use `read_committed`.
>
> **Does exactly-once cover writing to a database?** No; Kafka transactions only cover Kafka. For databases use idempotent handlers or store offsets in the same database transaction.
>
> **What is zombie fencing?** Using the transactional id's epoch so an old producer instance can't commit after a new instance with the same id has started.

## My notes

<p class="empty">Nothing here yet.</p>

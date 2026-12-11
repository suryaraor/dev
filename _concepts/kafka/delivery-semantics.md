---
layout: concept
track: kafka
n: 7
slug: delivery-semantics
title: "Delivery Semantics: At-Most, At-Least & Exactly Once"
gist: "What can be lost or duplicated between producer, broker and consumer, and how to get an exactly-once effect where it matters."
layers: [service]
permalink: /kafka/delivery-semantics/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Messages travel through three hops: the producer sends to the broker, the broker stores and replicates, the consumer reads and processes. Failures can happen at each, and retries to recover from them can cause duplicates. The combination determines your **delivery semantics**.

**At most once**: never duplicated, possibly lost. **At least once**: never lost, possibly duplicated. **Exactly once**: neither. True exactly-once delivery end to end isn't possible over unreliable networks, but an exactly-once *effect* is: at-least-once delivery plus idempotent or transactional processing.

**Words you'll meet below**

- **At-most-once**: no retries, commit before processing; losses possible.
- **At-least-once**: retries, commit after processing; duplicates possible.
- **Exactly-once semantics (EOS)**: Kafka's transactional guarantee for read-process-write within Kafka.
- **Effectively once**: an exactly-once outcome through idempotent processing.
- **End-to-end**: from the original source to the final side effect.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The same trade-offs exist in every messaging system and in [API retries]({{ site.baseurl }}/api/idempotency/). Kafka's EOS (idempotent producers plus transactions) is powerful but limited to Kafka-to-Kafka flows; side effects in databases, emails or external APIs need idempotency.

**In this track.** Producer side: [acks and idempotence]({{ site.baseurl }}/kafka/producers/); consumer side: [offset commits]({{ site.baseurl }}/kafka/offsets/); Kafka-internal: [exactly-once transactions]({{ site.baseurl }}/kafka/exactly-once/); everywhere else: [idempotent consumers]({{ site.baseurl }}/micro/idempotent-consumers/) and the [outbox]({{ site.baseurl }}/micro/outbox/).

**Where it shows up.** Architecture reviews ("what if this message is delivered twice?"), payment and notification flows, and stream-processing jobs computing totals.

</details>

## The idea

| Hop | Risk | Default protection |
|---|---|---|
| Producer to broker | Lost ack, then a retry duplicates | Idempotent producer (on by default) |
| Broker storage | Leader fails before followers copy | `acks=all`, replication factor 3, `min.insync.replicas=2` |
| Database to broker | Crash between commit and send | Transactional outbox |
| Consumer processing | Crash after processing, before commit | Idempotent handler, inbox table |
| Consumer to other systems | Retries repeat side effects | Idempotency keys on external calls |

Rules of thumb:

- **Default to at-least-once + idempotent consumers** for business events.
- **Use Kafka transactions** for consume-transform-produce pipelines within Kafka (Kafka Streams with `exactly_once_v2`).
- **At-most-once** only for data where loss is acceptable and duplicates are worse (some metrics).

## In code

```java
// effectively-once into PostgreSQL: dedupe + business change in one DB transaction
@KafkaListener(topics = "payments.v1", groupId = "ledger")
@Transactional
public void on(PaymentCompleted e) {
    if (!inbox.markProcessed(e.eventId(), "ledger")) return;     // duplicate delivery
    ledger.post(e.accountId(), e.amount(), e.eventId());
}
// the offset commit after this method may fail; the redelivery is then a harmless duplicate
```

## Pitfalls & production gotchas

- **Believing Kafka's EOS covers your database writes**; it doesn't.
- **At-least-once without idempotent handlers**, duplicating emails and charges after every rebalance.
- **Losing events at the source** through dual writes, then blaming Kafka.
- **Mixing semantics** within a flow without documenting which applies where.

## Interview angle

> **What delivery guarantee does Kafka provide?** Configurable: at-least-once by default with retries and commits after processing; exactly-once for Kafka-to-Kafka processing with transactions.
>
> **Is exactly-once delivery possible?** Not end to end over unreliable networks; you achieve exactly-once effects with at-least-once delivery plus idempotent or transactional processing.
>
> **Where can messages be duplicated?** Producer retries, consumer reprocessing after crashes or rebalances, and replays.

## My notes

<p class="empty">Nothing here yet.</p>

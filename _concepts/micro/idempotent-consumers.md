---
layout: concept
track: micro
n: 16
slug: idempotent-consumers
title: "Idempotent Consumers & the Inbox"
gist: "Messages arrive at least once, sometimes out of order; consumers record what they've processed and make every handler safe to repeat."
layers: [service, db]
permalink: /micro/idempotent-consumers/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Brokers and outboxes deliver messages **at least once**: after a consumer crash, a rebalance or a retry, the same message comes again. If the handler charges a card or sends an email, doing it twice is a real problem. Messages may also arrive **out of order**: an `OrderCancelled` before the `OrderPlaced` it refers to.

An **idempotent consumer** makes repeats harmless. The usual way is an **inbox** (or processed-messages) table: in the same transaction as the handler's changes, insert the message id; if it's already there, skip. Combined with naturally idempotent operations (set a status, upsert) and version checks for ordering, the consumer becomes safe however messages arrive.

**Words you'll meet below**

- **Idempotent**: applying the same operation twice has the same effect as once.
- **Inbox / processed messages table**: records ids of handled messages.
- **Deduplication window**: how long ids are remembered.
- **Natural idempotency**: operations that are idempotent by design (set status to `SHIPPED`).
- **Out-of-order delivery**: messages arriving in a different order than sent.
- **Dead-letter topic / queue**: where messages go after repeated processing failures.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** "Exactly-once processing" in distributed systems is at-least-once delivery plus idempotent processing; Kafka's exactly-once semantics only cover Kafka-to-Kafka pipelines, not side effects in your database or other systems. The same discipline applies to [webhooks]({{ site.baseurl }}/api/webhooks/) and [API idempotency keys]({{ site.baseurl }}/api/idempotency/).

**In this track.** It completes the [outbox]({{ site.baseurl }}/micro/outbox/) (at-least-once publishing) and makes [saga]({{ site.baseurl }}/micro/sagas/) steps safe; ordering issues relate to [event-driven]({{ site.baseurl }}/micro/event-driven/) design. Upserts and unique constraints come from [PostgreSQL features]({{ site.baseurl }}/db/postgres-features/).

**Where it shows up.** Every Kafka or RabbitMQ listener, webhook receivers, retry and dead-letter configuration, and duplicate emails or charges in incident reports.

</details>

## The idea

- **Every message carries a unique id** (the outbox row id).
- **Inbox insert in the same transaction** as the handler's database changes; a unique constraint makes duplicates fail or be ignored.
- **Prefer naturally idempotent operations**: set values instead of incrementing; upsert instead of insert.
- **Ordering:** process per key in order (partition by aggregate id); for out-of-order arrivals, carry a version or sequence number and ignore older updates.
- **External side effects** (emails, payment APIs) need their own idempotency keys, derived from the message id.
- **Poison messages**: after a few retries, send to a dead-letter topic and alert, instead of blocking the partition forever.

## In code

```sql
create table inbox (
  message_id  uuid primary key,
  consumer    text not null,
  processed_at timestamptz not null default now()
);
```

```java
@KafkaListener(topics = "payments.v1", groupId = "orders")
@Transactional
public void on(PaymentCompleted e) {
    int fresh = jdbc.update("insert into inbox (message_id, consumer) values (?, 'orders') on conflict do nothing", e.eventId());
    if (fresh == 0) return;                                        // duplicate: already handled

    Order o = orders.findById(e.orderId()).orElseThrow();
    if (e.version() <= o.lastPaymentVersion()) return;             // stale, out-of-order update
    o.markPaid(e.amount(), e.version());                           // sets state, naturally idempotent
    mailer.sendReceipt(o, /* idempotency key */ "receipt-" + e.eventId());
}
```

```java
// retries then dead-letter, instead of blocking the partition forever
@Bean
DefaultErrorHandler errorHandler(KafkaTemplate<Object, Object> template) {
    var recoverer = new DeadLetterPublishingRecoverer(template);            // -> payments.v1-dlt
    var backoff = new ExponentialBackOffWithMaxRetries(4);
    backoff.setInitialInterval(500); backoff.setMultiplier(2);
    return new DefaultErrorHandler(recoverer, backoff);
}
```

## Pitfalls & production gotchas

- **Inbox insert outside the handler's transaction**: the id is recorded but the work rolled back (or vice versa).
- **Incrementing counters** in handlers (`balance = balance + x`) without dedupe.
- **Sending emails inside the transaction**, then rolling back and retrying, sending again.
- **Infinite retry of a poison message**, stalling every later message in the partition.
- **Inbox tables growing forever**; expire ids beyond the redelivery window.

## Interview angle

> **Why must message consumers be idempotent?** Delivery is at least once; redeliveries after crashes, rebalances and retries are normal.
>
> **How do you implement an idempotent consumer?** Record each message id in an inbox table with a unique constraint, in the same transaction as the handler's changes, and skip duplicates.
>
> **How do you handle out-of-order events?** Partition by key for per-entity ordering, and use versions or sequence numbers to ignore stale updates.

## My notes

<p class="empty">Nothing here yet.</p>

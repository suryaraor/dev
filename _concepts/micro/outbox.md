---
layout: concept
track: micro
n: 15
slug: outbox
title: "The Transactional Outbox"
gist: "Write the event to an outbox table in the same transaction as the business change, then relay it to the broker, so events are never lost or invented."
layers: [service, db]
permalink: /micro/outbox/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A service saves an order and must publish `OrderPlaced`. If it sends to Kafka *before* committing, a rollback leaves an event about an order that doesn't exist. If it sends *after* committing, a crash in between loses the event forever. Either way, other services' view of the world silently diverges.

The **transactional outbox** fixes this with the database you already trust. In the same transaction as the business change, insert the event into an **outbox table**. Both commit or neither does. A separate **relay** reads the outbox and publishes to the broker, retrying until it succeeds. Delivery becomes at-least-once, so consumers must handle duplicates.

**Words you'll meet below**

- **Outbox table**: a table holding events to be published, written in the business transaction.
- **Relay / message dispatcher**: the process that publishes outbox rows to the broker.
- **Polling publisher**: a relay that periodically queries for unpublished rows.
- **Transaction log tailing / CDC**: reading the database's WAL to publish rows (Debezium).
- **At-least-once delivery**: events may be published more than once, never zero times.
- **Inbox**: the consumer-side counterpart, recording processed message ids.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The outbox is the standard solution to the dual-write problem, described in Chris Richardson's microservices patterns. Debezium's outbox event router, Spring Modulith's event publication registry and Axon all implement variations. Change data capture from the WAL gives low latency without polling.

**In this track.** It solves the dual write in [distributed transactions]({{ site.baseurl }}/micro/distributed-transactions/), powers [sagas]({{ site.baseurl }}/micro/sagas/) and [event-driven]({{ site.baseurl }}/micro/event-driven/) flows, and requires [idempotent consumers]({{ site.baseurl }}/micro/idempotent-consumers/). The relay's claiming query uses [`SKIP LOCKED`]({{ site.baseurl }}/db/db-locking/).

**Where it shows up.** Any service publishing domain events, Debezium connectors on PostgreSQL, Spring Modulith's externalised events, and [webhook]({{ site.baseurl }}/api/webhooks/) delivery.

</details>

## The idea

1. In the business transaction: change the data **and** insert into `outbox` (topic, key, payload, created_at).
2. A relay publishes unpublished rows in order, then marks them published (or deletes them).
3. Failures are retried; duplicates are possible, so include a unique event id for consumers to dedupe.
4. **Ordering:** publish per aggregate in creation order; use the aggregate id as the message key so the broker keeps them in order per partition.
5. **Clean up** published rows regularly (or partition the table by day and drop old partitions).

Relay options: a polling job (simple, a few hundred milliseconds of latency), or CDC with Debezium (low latency, more infrastructure), or Spring Modulith's event externalisation.

## In code

```sql
create table outbox (
  id            uuid primary key,
  aggregate_id  text        not null,
  topic         text        not null,
  type          text        not null,
  payload       jsonb       not null,
  created_at    timestamptz not null default now(),
  published_at  timestamptz
);
create index outbox_unpublished_ix on outbox (created_at) where published_at is null;
```

```java
@Transactional
public Order place(PlaceOrder cmd) {
    Order o = orders.save(Order.from(cmd));
    outbox.save(new OutboxRow(UUID.randomUUID(), o.id().toString(), "orders.v1", "OrderPlaced", json(OrderPlaced.from(o))));
    return o;                                         // both rows commit together, or neither
}

// polling relay (one active at a time across pods: SKIP LOCKED lets several share the work safely)
@Scheduled(fixedDelay = 500)
@Transactional
public void relay() {
    List<OutboxRow> batch = jdbc.query("""
        select * from outbox where published_at is null
        order by created_at limit 100 for update skip locked""", outboxMapper);
    for (OutboxRow r : batch) {
        kafka.send(r.topic(), r.aggregateId(), r.payload()).join();      // wait for the broker ack
        jdbc.update("update outbox set published_at = now() where id = ?", r.id());
    }
}
```

## Pitfalls & production gotchas

- **Publishing from an `@TransactionalEventListener(AFTER_COMMIT)` directly** to Kafka still loses events on crash; it's not an outbox.
- **Not waiting for the broker acknowledgement** before marking rows published.
- **Several relays** without `SKIP LOCKED` publishing the same rows concurrently (more duplicates and reordering).
- **Unbounded outbox growth**; clean up.
- **Huge payloads** in the outbox and events; include what consumers need, not everything.

## Interview angle

> **What is the transactional outbox pattern?** Writing events to an outbox table in the same transaction as the business data, and relaying them to the broker afterwards, so publication is reliable.
>
> **What delivery guarantee does it give?** At-least-once: events are never lost, but may be published more than once, so consumers must be idempotent.
>
> **Polling vs CDC for the relay?** Polling is simple with some latency and database load; CDC (like Debezium) tails the WAL for low latency at the cost of extra infrastructure.

## My notes

<p class="empty">Nothing here yet.</p>

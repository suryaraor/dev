---
layout: concept
track: micro
n: 13
slug: distributed-transactions
title: "Distributed Transactions, 2PC & Eventual Consistency"
gist: "ACID across services needs two-phase commit, which is slow and fragile; most systems accept eventual consistency and design for it."
layers: [service, db]
permalink: /micro/distributed-transactions/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Inside one database, a transaction makes "debit the account and create the order" all-or-nothing. When the account lives in the payments service and the order in the orders service, each with its own database, there's no single transaction to wrap around both.

The classic answer, **two-phase commit** (2PC), coordinates several databases so they all commit or all roll back. It works, but it's slow, holds locks across the network, and a coordinator failure can leave participants stuck. Most modern systems instead accept **eventual consistency**: each service commits locally, and the system converges through events, with compensations when something fails.

**Words you'll meet below**

- **Two-phase commit (2PC)**: prepare on all participants, then commit on all, coordinated by a transaction manager.
- **XA**: the standard interface for 2PC with databases and brokers (JTA in Java).
- **Eventual consistency**: replicas or services converge to a consistent state over time.
- **Dual write**: writing to two systems (database and broker) without a shared transaction.
- **Compensating action**: a business operation that undoes an earlier step (refund a payment).
- **CAP / PACELC**: trade-offs between consistency, availability and latency in distributed systems.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** 2PC dates from the 1970s and is still used within single products (databases, some brokers). Across microservices it's generally avoided; Pat Helland's "Life beyond Distributed Transactions" describes the alternative: entities with local transactions and messaging between them. Distributed SQL databases (Spanner, CockroachDB) provide transactions across nodes within one system.

**In this track.** Local transactions are [ACID]({{ site.baseurl }}/db/acid-transactions/); the replacements are [sagas]({{ site.baseurl }}/micro/sagas/), the [outbox]({{ site.baseurl }}/micro/outbox/) to avoid dual writes, and [idempotent consumers]({{ site.baseurl }}/micro/idempotent-consumers/). [Database per service]({{ site.baseurl }}/micro/database-per-service/) is what creates the problem.

**Where it shows up.** Order and payment flows, inventory reservations, any "update the database and publish a message" code, and the UI showing "processing" states.

</details>

## The idea

- **Avoid needing them**: draw boundaries so that operations needing atomicity live in one service.
- **No dual writes**: "save to DB, then send to Kafka" loses messages if the process crashes between the two (or sends messages for rolled-back data). Use the [outbox]({{ site.baseurl }}/micro/outbox/).
- **Sagas** for multi-service business processes, with compensations.
- **Design the UX for eventual consistency**: pending states, "we'll email you when confirmed".
- **Reservation pattern**: reserve (with expiry), then confirm or release, instead of locking across services.
- **2PC (JTA/XA)** only within one platform that supports it well, and rarely.

## In code

```java
// the dual-write bug
@Transactional
public void place(PlaceOrder cmd) {
    Order o = orders.save(Order.from(cmd));
    kafka.send("orders.v1", o.id(), new OrderPlaced(o.id()));   // sent before commit; if the commit fails, the event lies
}                                                              // or: commit succeeds, crash before send, event lost

// fix: write the event to an outbox table in the same transaction (see the outbox page)
@Transactional
public void place(PlaceOrder cmd) {
    Order o = orders.save(Order.from(cmd));
    outbox.save(OutboxEvent.of("orders.v1", o.id(), new OrderPlaced(o.id())));
}
```

```text
Reservation instead of a distributed lock
1. orders   -> inventory: reserve 2 x SKU-1 for order 981 (expires in 15 min)
2. orders   -> payments:  charge order 981
3a. success -> inventory: confirm reservation 981
3b. failure -> inventory: release reservation 981     (or let it expire)
```

## Pitfalls & production gotchas

- **Dual writes** everywhere, causing silent inconsistencies.
- **Pretending services are consistent**: reading from two services and assuming they agree right now.
- **XA transactions across services** that hang when a coordinator fails, holding locks.
- **No reconciliation**: even with good design, run periodic checks that totals match across services.

## Interview angle

> **How do you keep data consistent across microservices?** Avoid needing cross-service atomicity where possible; otherwise local transactions plus reliable events (outbox), sagas with compensations, and idempotent consumers, accepting eventual consistency.
>
> **What is two-phase commit and why is it avoided?** A protocol where a coordinator asks all participants to prepare and then commit; it's slow, holds locks across the network and blocks on coordinator failure.
>
> **What is the dual-write problem?** Writing to a database and a message broker separately, so a crash between them leaves them inconsistent.

## My notes

<p class="empty">Nothing here yet.</p>

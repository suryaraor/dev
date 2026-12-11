---
layout: concept
track: micro
n: 18
slug: cqrs
title: "CQRS: Separate Models for Reads and Writes"
gist: "Use one model to enforce business rules on writes and different, denormalised models optimised for each kind of read."
layers: [service, repository, db]
permalink: /micro/cqrs/
---

<div class="intro" markdown="1">

**New to this? Start here.**

The model that's good for enforcing business rules (orders with lines, validation, invariants) is often bad for the screens that read data: a dashboard wants totals per region, a search page wants flattened text, a customer page wants data from three services in one shape.

**CQRS** (command query responsibility segregation) separates the two. **Commands** go to a write model designed for correctness. **Queries** go to read models designed for each use case, built from the write model's changes or events. In its lightest form, that's just using projections and SQL views for reads; in its full form, separate read databases updated asynchronously.

**Words you'll meet below**

- **Command**: a request to change state.
- **Query**: a request for data that changes nothing.
- **Write model**: the domain model enforcing rules (often aggregates).
- **Read model / projection**: a denormalised view built for specific queries.
- **Projector**: code that updates read models from events.
- **Read-your-writes lag**: the delay between a command and its effect in an asynchronous read model.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** CQRS was named by Greg Young, building on Bertrand Meyer's command-query separation principle. It's often paired with event sourcing but doesn't require it. Many teams use a light version naturally (JPA for writes, SQL projections or a search index for reads) without calling it CQRS.

**In this track.** Read models in other services are kept current by [events]({{ site.baseurl }}/micro/event-driven/); [database per service]({{ site.baseurl }}/micro/database-per-service/) makes cross-service read models necessary. Lightweight CQRS within one service uses [JPA projections]({{ site.baseurl }}/jpa/projections/) and [materialised views]({{ site.baseurl }}/db/normalization/).

**Where it shows up.** Dashboards, search indexes fed by events, customer-360 pages combining several services, and high read-to-write ratio systems.

</details>

## The idea

Levels, from light to heavy:

1. **Same database, separate code paths:** rich entities for commands, DTO projections and SQL for queries.
2. **Same database, separate structures:** views or materialised views for queries.
3. **Separate read stores:** search index, cache or reporting database, updated from events (eventual consistency).

Rules:

- **Commands return little** (an id or status); queries never change state.
- **Read models are disposable**: you can rebuild them from the source (events or the write database).
- **Handle lag in the UI**: show the command's result directly, or poll until the read model catches up.
- **Use it where reads and writes genuinely differ**, not everywhere.

## In code

```java
// write side: aggregate with rules
@Transactional
public void ship(long orderId) {
    Order o = orders.findById(orderId).orElseThrow();
    o.ship();                                       // validates state transitions
    outbox.event(new OrderShipped(o.id(), o.customerId(), o.total(), Instant.now()));
}

// read side: a projection table tuned for the customer dashboard
@KafkaListener(topics = "orders.v1", groupId = "customer-dashboard")
@Transactional
void project(OrderEvent e) {
    jdbc.update("""
        insert into customer_dashboard (customer_id, orders, spend, last_order_at) values (?, 1, ?, ?)
        on conflict (customer_id) do update set
          orders = customer_dashboard.orders + 1,
          spend  = customer_dashboard.spend + excluded.spend,
          last_order_at = greatest(customer_dashboard.last_order_at, excluded.last_order_at)""",
        e.customerId(), e.total(), e.at());          // guarded by an inbox check in real code
}

// query side: one cheap lookup
@GetMapping("/customers/{id}/dashboard")
Dashboard dashboard(@PathVariable String id) { return dashboards.find(id).orElse(Dashboard.empty(id)); }
```

## Pitfalls & production gotchas

- **Full CQRS for simple CRUD**, adding infrastructure and lag for no benefit.
- **Read models that can't be rebuilt**, so a projection bug corrupts data permanently.
- **Non-idempotent projectors** double-counting on redelivery.
- **Users confused by lag**: they save and the list doesn't show it yet.

## Interview angle

> **What is CQRS?** Separating the model that handles commands (writes, enforcing rules) from models that serve queries (reads, optimised per use case).
>
> **Does CQRS require event sourcing?** No; read models can be built from database changes, views or ordinary events.
>
> **When is CQRS worth it?** When read and write needs differ sharply (complex reads, high read volume, data from several services), not for simple CRUD.

## My notes

<p class="empty">Nothing here yet.</p>

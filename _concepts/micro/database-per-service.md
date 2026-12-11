---
layout: concept
track: micro
n: 12
slug: database-per-service
title: "Database per Service & Data Ownership"
gist: "Each service owns its data and exposes it only through its API or events; no shared tables, no reaching into another service's database."
layers: [service, repository, db]
permalink: /micro/database-per-service/
---

<div class="intro" markdown="1">

**New to this? Start here.**

The quickest way to undo the benefits of microservices is to let them share a database. If the shipping service reads the orders table directly, then the orders team can't rename a column, change a type or split a table without coordinating with shipping. The services are coupled through the schema, whatever the architecture diagram says.

The rule is **database per service**: each service owns its data, and other services get it only through the owner's **API** or **events**. That doesn't necessarily mean a separate server; separate schemas or databases with separate credentials work. What matters is that no service touches another's tables.

**Words you'll meet below**

- **Data ownership**: one service is the source of truth for a piece of data.
- **Shared database anti-pattern**: several services reading and writing the same tables.
- **Local copy / replica data**: a service keeping its own copy of others' data, updated by events.
- **API composition**: assembling data from several services at query time.
- **Reference data**: slowly changing shared data (countries, currencies).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Data is the hardest part of decomposing systems. The trade-off is explicit: you gain independent evolution and scaling but lose cross-service joins and ACID transactions, which you replace with [sagas]({{ site.baseurl }}/micro/sagas/), events and eventual consistency.

**In this track.** It follows from [bounded contexts]({{ site.baseurl }}/micro/bounded-contexts/); losing transactions leads to [distributed transactions]({{ site.baseurl }}/micro/distributed-transactions/), [sagas]({{ site.baseurl }}/micro/sagas/) and the [outbox]({{ site.baseurl }}/micro/outbox/); local copies are kept fresh by [event-driven]({{ site.baseurl }}/micro/event-driven/) updates; query-side models are [CQRS]({{ site.baseurl }}/micro/cqrs/).

**Where it shows up.** Schema-per-service PostgreSQL setups, Flyway per service (see [migrations]({{ site.baseurl }}/jpa/schema-migrations/)), reports that used to join everything, and "can't we just read their table?" requests.

</details>

## The idea

- **Separate credentials per service**, with grants only on its own schema; make violations impossible, not just discouraged.
- **Need another service's data?** In order of preference:
  - Ask the owner's API at request time (simple, but temporal coupling).
  - Keep a local, read-only copy updated from the owner's events (fast, resilient, eventually consistent).
  - Include the needed data in the event or command itself.
- **Reporting** across services: a separate analytics store fed by events or CDC, not live cross-database joins.
- **Store references by id** to other services' entities; never foreign keys across service databases.

## In code

```sql
-- one PostgreSQL cluster, separate schemas and roles
create schema orders;   create role orders_svc login;   grant usage, create on schema orders to orders_svc;
create schema shipping; create role shipping_svc login; grant usage, create on schema shipping to shipping_svc;
-- shipping_svc has no grants on orders.*: shortcuts fail loudly
```

```java
// shipping keeps the order data it needs, from events
@Entity @Table(schema = "shipping", name = "order_snapshot")
class OrderSnapshot {
    @Id String orderId;
    String customerName;
    String addressLine1, city, postalCode, country;
    int itemCount;
}

@KafkaListener(topics = "orders.v1", groupId = "shipping")
@Transactional
void on(OrderPlaced e) {
    snapshots.save(OrderSnapshot.from(e));     // local copy; no runtime call to the orders service
}
```

## Pitfalls & production gotchas

- **"Temporary" direct reads** of another service's tables that become permanent.
- **Shared library entities** mapping the same table in several services.
- **Stale local copies** without monitoring of event lag.
- **Cross-service joins in Java** (load 10,000 orders, then call the customer service for each) instead of keeping a copy or using a reporting store.
- **Splitting the database before the code** is decoupled.

## Interview angle

> **Why should each microservice own its database?** So services can change their schema and scale independently; a shared database couples them tightly.
>
> **How does a service get data it doesn't own?** Through the owner's API, or by keeping a local copy updated from the owner's events.
>
> **How do you report across services?** Feed events or change data capture into a separate analytics or reporting store.

## My notes

<p class="empty">Nothing here yet.</p>

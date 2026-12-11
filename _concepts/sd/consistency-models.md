---
layout: concept
track: sd
n: 9
slug: consistency-models
title: "Consistency, CAP & PACELC"
gist: "Distributed data forces choices between consistency, availability and latency; decide per operation what guarantees users actually need."
layers: [db, service]
permalink: /sd/consistency-models/
---

<div class="intro" markdown="1">

**New to this? Start here.**

With one database, consistency is simple: once a transaction commits, everyone sees it. Once data is replicated across nodes or regions, you have to choose. The **CAP theorem** says that during a network **partition**, a system must choose between **consistency** (every read sees the latest write, or errors) and **availability** (every request gets a response, possibly stale). **PACELC** adds that even without partitions, there's a trade-off between **latency** and consistency.

In practice, systems offer a spectrum: **strong** (linearisable) consistency, **read-your-writes**, **monotonic reads**, **causal**, and **eventual** consistency. Good designs choose per operation: money movements and inventory reservations need strong guarantees; feeds, counters and recommendations are fine with eventual consistency.

**Words you'll meet below**

- **Linearisability (strong consistency)**: operations appear in a single real-time order.
- **Eventual consistency**: replicas converge if writes stop.
- **Read-your-writes / monotonic reads**: session guarantees for one user.
- **Network partition**: nodes unable to communicate.
- **CAP / PACELC**: frameworks for consistency-availability-latency trade-offs.
- **Quorum**: requiring a majority (or configured count) of replicas to agree.
- **Consensus**: protocols like Raft and Paxos for agreeing on values.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Eric Brewer's CAP conjecture (2000) shaped the NoSQL era; later work clarified it, and Daniel Abadi's PACELC captured the everyday latency trade-off. Systems like Spanner show strong consistency at global scale with specialised infrastructure; Raft-based systems (etcd, CockroachDB, Kafka's KRaft) are common.

**In this track.** Choices here shape [read scaling]({{ site.baseurl }}/sd/read-scaling/), [sharding]({{ site.baseurl }}/sd/sharding/), [async processing]({{ site.baseurl }}/sd/async-queues/) and [multi-region]({{ site.baseurl }}/sd/multi-region/) designs. Foundations are in [isolation levels]({{ site.baseurl }}/db/isolation-levels/), [replication]({{ site.baseurl }}/db/replication/), [distributed transactions]({{ site.baseurl }}/micro/distributed-transactions/) and [sagas]({{ site.baseurl }}/micro/sagas/).

**Where it shows up.** Choosing databases, designing checkout and inventory, multi-region architecture, and bugs where users see "old" data.

</details>

## The idea

| Data / operation | Needed guarantee | Typical approach |
|---|---|---|
| Payment capture, balance changes | Strong, exactly-once effect | Single primary, transactions, idempotency keys |
| Inventory reservation | Strong per item | Conditional updates, single owner per SKU |
| User's own profile after editing | Read-your-writes | Read from primary or session stickiness briefly |
| Product catalogue, search results | Eventual (seconds) | Replicas, caches, async indexing |
| Likes, view counts | Eventual, approximate | Async counters, batching |
| Feed, recommendations | Eventual | Precomputed, async fan-out |

Principles:

- **Decide per operation**, not per system.
- **Make staleness visible** where it matters ("updated 2 minutes ago").
- **Use idempotency and reconciliation** for eventual workflows.
- **Strong consistency across regions costs latency**; keep it to what needs it.

## In code

```sql
-- strong consistency where it matters: conditional update, no oversell
UPDATE inventory SET available = available - 2, version = version + 1
WHERE sku = 'TEA-001' AND available >= 2
RETURNING available;            -- zero rows updated -> out of stock, no race
```

```text
Same feature, different guarantees
  POST /orders        -> primary DB, transaction, idempotency key          (strong)
  GET  /orders/{id}   -> primary for 30 s after the user's write, then replica  (read-your-writes)
  GET  /products      -> CDN + cache + replica                              (eventual, seconds)
  order count badge   -> async counter updated from events                  (eventual)
```

## Pitfalls & production gotchas

- **Eventual consistency everywhere** "for scale", producing oversold stock and double payments.
- **Strong consistency everywhere**, making the system slow and fragile across regions.
- **Ignoring session guarantees**, confusing users who can't see their own changes.
- **Misreading CAP** as "pick two at all times"; the choice applies during partitions.

## Interview angle

> **Explain the CAP theorem.** During a network partition, a distributed system must choose between returning consistent data (possibly refusing requests) and staying available (possibly returning stale data).
>
> **What does PACELC add?** Even without partitions, there's a trade-off between latency and consistency.
>
> **Where would you accept eventual consistency?** For data where brief staleness is harmless, like catalogues, counters and feeds; not for money or inventory reservations.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: sd
n: 7
slug: read-scaling
title: "Scaling Reads: Replicas, Views & Denormalisation"
gist: "Most systems read far more than they write; serve reads from replicas, caches and precomputed views, and accept the staleness that brings."
layers: [repository, db]
permalink: /sd/read-scaling/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Typical applications read ten to a hundred times more than they write. Before splitting data across machines, you can usually go a long way by **scaling reads**: **read replicas** of the primary database, **caches**, and **precomputed views** shaped for specific queries (materialised views, denormalised tables, search indexes, CQRS read models).

Each of these introduces **staleness**: a replica lags behind the primary; a read model updates asynchronously. The design work is deciding which reads must be fresh (a user's own just-placed order) and which tolerate a few seconds of delay (product listings, dashboards), then routing accordingly.

**Words you'll meet below**

- **Read replica**: a copy of the database receiving changes from the primary.
- **Replication lag**: delay between a write on the primary and its appearance on replicas.
- **Read-your-writes**: guarantee that a user sees their own recent writes.
- **Materialised view**: a stored query result refreshed periodically.
- **Denormalisation**: duplicating data to avoid joins at read time.
- **CQRS read model**: a separate, query-optimised representation updated from events.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Read scaling with replicas has been standard since early MySQL web stacks; CQRS and event-driven read models generalise it. Cloud databases make adding replicas easy, while the staleness trade-off remains.

**In this track.** Read scaling combines [caching]({{ site.baseurl }}/sd/caching-strategies/), [consistency]({{ site.baseurl }}/sd/consistency-models/) choices and [search]({{ site.baseurl }}/sd/search-at-scale/). Details are in [replication]({{ site.baseurl }}/db/replication/), [CQRS]({{ site.baseurl }}/micro/cqrs/) and [event-driven architecture]({{ site.baseurl }}/micro/event-driven/).

**Where it shows up.** Dashboards and reports, product catalogues, user profile pages, and "I just saved it but it's not there" bugs.

</details>

## The idea

- **Route reads by freshness need**: replicas for tolerant reads, primary for read-after-write paths.
- **Read-your-writes** via routing a user's reads to the primary for a short time after they write, or checking replica position.
- **Precompute expensive queries** (materialised views, summary tables updated by events).
- **Denormalise deliberately** for hot read paths, with a clear owner of truth and an update mechanism.
- **Search engines** for full-text and faceted queries instead of complex SQL.
- **Monitor replica lag** and fail reads over to the primary when lag is too high.

## In code

```java
// Spring: route read-only transactions to replicas
public class ReadWriteRoutingDataSource extends AbstractRoutingDataSource {
    @Override protected Object determineCurrentLookupKey() {
        return TransactionSynchronizationManager.isCurrentTransactionReadOnly() ? "replica" : "primary";
    }
}

@Service
class CatalogQueries {
    @Transactional(readOnly = true)                  // goes to a replica: a few hundred ms of lag is fine
    public Page<ProductView> browse(String category, Pageable page) { ... }
}

@Service
class OrderQueries {
    @Transactional                                   // primary: user must see the order they just placed
    public OrderView justPlaced(String orderId) { ... }
}
```

```sql
-- precomputed daily sales for dashboards, refreshed every 10 minutes
CREATE MATERIALIZED VIEW daily_sales AS
SELECT date_trunc('day', created_at) AS day, sum(total) AS revenue, count(*) AS orders
FROM purchase_order WHERE status <> 'CANCELLED' GROUP BY 1;
CREATE UNIQUE INDEX ON daily_sales (day);
REFRESH MATERIALIZED VIEW CONCURRENTLY daily_sales;
```

## Pitfalls & production gotchas

- **Read-after-write anomalies** when everything reads from replicas.
- **Replica lag spikes** during heavy writes or long queries on replicas.
- **Denormalised copies drifting** from the source with no repair mechanism.
- **Materialised view refreshes** that lock or take too long.

## Interview angle

> **How do you scale a read-heavy database?** Read replicas, caching, and precomputed or denormalised read models, routing reads by how fresh they must be.
>
> **What is read-your-writes consistency and how do you provide it with replicas?** Users see their own writes; route their reads to the primary briefly after writing, or wait for the replica to catch up.
>
> **What's the cost of denormalisation?** Duplicated data must be kept in sync, adding write complexity and possible inconsistency.

## My notes

<p class="empty">Nothing here yet.</p>

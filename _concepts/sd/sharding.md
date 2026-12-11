---
layout: concept
track: sd
n: 8
slug: sharding
title: "Partitioning & Sharding"
gist: "Split data across machines by a shard key so writes and storage scale out, choosing the key to spread load evenly and keep common queries on one shard."
layers: [repository, db]
permalink: /sd/sharding/
---

<div class="intro" markdown="1">

**New to this? Start here.**

When one database primary can't handle the write load or data volume, even after tuning, partitioning and read scaling, you split the data itself across several machines: **sharding**. Each shard holds a subset of the data, chosen by a **shard key** (customer id, tenant id, region).

The shard key decides almost everything. A good key spreads data and traffic evenly and keeps the most common queries on a single shard. A bad key creates **hot shards** or forces **scatter-gather** queries across all shards. Cross-shard transactions, joins, unique constraints and rebalancing all become application problems. That's why sharding is usually the last resort, not the first.

**Words you'll meet below**

- **Shard / partition**: a subset of data on one node.
- **Shard key**: the attribute deciding which shard holds a row.
- **Hash vs range partitioning**: spread by hash / contiguous key ranges.
- **Hot shard**: a shard receiving disproportionate load.
- **Scatter-gather**: querying all shards and merging results.
- **Rebalancing / resharding**: moving data when adding shards.
- **Directory-based sharding**: a lookup table mapping keys to shards.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Large web companies sharded MySQL by hand; distributed SQL databases (CockroachDB, YugabyteDB, Spanner) and Citus for PostgreSQL automate much of it. NoSQL stores (Cassandra, DynamoDB) partition by design, with the same key-choice trade-offs.

**In this track.** Sharding follows [estimation]({{ site.baseurl }}/sd/estimation/) showing a real need, after [read scaling]({{ site.baseurl }}/sd/read-scaling/) and caching. It changes [consistency]({{ site.baseurl }}/sd/consistency-models/) and needs good [ID generation]({{ site.baseurl }}/sd/id-generation/). Within one PostgreSQL, see [partitioning]({{ site.baseurl }}/db/partitioning/); NoSQL partitioning in [NoSQL]({{ site.baseurl }}/db/nosql/); Kafka uses the same idea in [partitions]({{ site.baseurl }}/kafka/partitions/).

**Where it shows up.** Multi-tenant SaaS (shard by tenant), very large user bases, time-series and event data, and painful resharding projects.

</details>

## The idea

- **Exhaust simpler options first**: query tuning, vertical scaling, table partitioning, replicas, caching, archiving old data.
- **Choose the key by access pattern**: tenant or customer id if most queries are per tenant; avoid keys like creation date that concentrate writes.
- **Hash partitioning** for even spread; **range** when range scans matter (with care for hotspots).
- **Many logical shards on fewer physical nodes** (for example 1,024 logical) so rebalancing moves whole logical shards.
- **Route in one place**: a routing layer or library maps key to shard.
- **Design away cross-shard operations**; where unavoidable, use asynchronous workflows (sagas) or global secondary indexes.
- **Big tenants** may need their own shard.

## In code

```java
// logical shards mapped to physical databases; rebalancing edits the mapping
@Component
class ShardRouter {
    private static final int LOGICAL_SHARDS = 1024;
    private final Map<Integer, DataSource> physicalByLogicalRange;   // loaded from config / directory

    DataSource forTenant(String tenantId) {
        int logical = Math.floorMod(Hashing.murmur3_32_fixed().hashUnencodedChars(tenantId).asInt(), LOGICAL_SHARDS);
        return physicalByLogicalRange.get(logical);
    }
}
```

```sql
-- Citus (distributed PostgreSQL): distribute by tenant, co-locate related tables
SELECT create_distributed_table('purchase_order', 'tenant_id');
SELECT create_distributed_table('order_line', 'tenant_id', colocate_with => 'purchase_order');
-- queries filtered by tenant_id run on one shard; joins on tenant_id stay local
```

## Pitfalls & production gotchas

- **Sharding too early**, paying complexity without need.
- **A shard key that doesn't match queries**, making most queries scatter-gather.
- **Hot keys** (one huge tenant, a celebrity user).
- **Global uniqueness** (emails, order numbers) across shards without a plan.
- **Resharding by modulo of physical nodes**, moving almost all data when adding one node.

## Interview angle

> **How do you choose a shard key?** By the dominant access pattern: even distribution of data and load, with common queries confined to one shard.
>
> **What problems does sharding introduce?** Cross-shard queries and transactions, global constraints, hot shards and rebalancing.
>
> **Why use more logical shards than physical nodes?** So capacity can be added by moving whole logical shards instead of rehashing everything.

## My notes

<p class="empty">Nothing here yet.</p>

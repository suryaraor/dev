---
layout: concept
track: db
n: 16
slug: replication
title: "Replication, Read Replicas, Failover & Sharding"
gist: "Copies of the database for availability and read scaling, the lag that comes with them, and when to split data across servers."
layers: [repository, db]
permalink: /db/replication/
---

<div class="intro" markdown="1">

**New to this? Start here.**

One database server is a single point of failure and has a ceiling on how much it can handle. **Replication** keeps copies (**replicas**) of the primary's data on other servers, by streaming its write-ahead log. If the primary fails, a replica is **promoted**. Read-heavy workloads can send queries to replicas to take load off the primary.

Replication brings a new problem: **lag**. A replica may be milliseconds or seconds behind, so a user who just saved something might not see it if their next read hits a replica. And when one primary can't handle the writes, **sharding** splits data across several primaries, a big step in complexity.

**Words you'll meet below**

- **Primary / replica (standby)**: the server accepting writes / copies following it.
- **Streaming replication**: replicas applying the primary's WAL as it's produced.
- **Synchronous vs asynchronous**: commit waits for a replica to confirm / doesn't wait.
- **Replication lag**: how far a replica is behind.
- **Failover / promotion**: making a replica the new primary.
- **Logical replication**: replicating row changes per table, across versions or to other systems.
- **Sharding**: partitioning data across several independent databases by a key.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Managed services (Amazon RDS and Aurora, Google Cloud SQL, Azure) handle replicas and failover for you; Patroni does it for self-managed PostgreSQL. Distributed SQL databases (CockroachDB, YugabyteDB, Spanner) and Citus for PostgreSQL make sharding more transparent. The CAP theorem and consistency models frame the trade-offs.

**In this track.** Replication is built on the WAL from [ACID durability]({{ site.baseurl }}/db/acid-transactions/); it's part of a [backup and recovery]({{ site.baseurl }}/db/backup-recovery/) strategy; read replicas affect [connection pooling]({{ site.baseurl }}/db/connection-pooling/). Splitting data by service is covered in [database per service]({{ site.baseurl }}/micro/database-per-service/).

**Where it shows up.** Read/write routing in Spring (`AbstractRoutingDataSource`, `@Transactional(readOnly = true)`), reports run against a replica, "I saved it but it disappeared" bugs from lag, and failover drills.

</details>

## The idea

- **Asynchronous replication** is the default: fast commits, but a failover can lose the last few transactions. **Synchronous** to at least one replica prevents loss at a latency cost.
- **Read-your-writes:** after a user writes, route their reads to the primary for a while, or check replica position, or only use replicas for data where staleness is fine (reports, search pages).
- **Failover** is automatic on managed services; applications must reconnect (DNS or a proxy changes), so test it.
- **Logical replication / CDC** (Debezium) streams changes to other databases, search indexes or Kafka.
- **Shard last:** vertical scaling, replicas, caching, partitioning and query tuning go a long way. Sharding complicates joins, transactions, uniqueness and rebalancing.

## In code

```java
// route read-only transactions to a replica
class ReadWriteRoutingDataSource extends AbstractRoutingDataSource {
    @Override protected Object determineCurrentLookupKey() {
        return TransactionSynchronizationManager.isCurrentTransactionReadOnly() ? "replica" : "primary";
    }
}
// wrap in LazyConnectionDataSourceProxy so the decision happens after the transaction starts

@Transactional(readOnly = true)
public Page<OrderView> history(String customerId, Pageable p) { ... }   // goes to the replica
```

```sql
-- on the primary: how far behind is each replica?
select application_name, state, sync_state,
       write_lag, flush_lag, replay_lag
from pg_stat_replication;
```

## Pitfalls & production gotchas

- **Read-after-write inconsistencies** from replica lag, especially right after creating something.
- **Long queries on replicas** conflicting with replication (cancelled queries, or bloat on the primary with `hot_standby_feedback`).
- **Untested failover**: connection pools holding dead connections, DNS caching in the JVM.
- **Assuming replicas are backups**: a mistaken `DELETE` replicates instantly.
- **Sharding too early**, then fighting cross-shard queries for years.

## Interview angle

> **What problems does replication solve and create?** It provides availability and read scaling, but introduces replication lag and failover complexity.
>
> **How do you handle read-your-writes with replicas?** Route a user's reads to the primary shortly after their writes, or only use replicas where staleness is acceptable.
>
> **When would you shard?** When a single primary can't handle the write volume or data size even after tuning, caching, partitioning and vertical scaling.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: db
n: 15
slug: partitioning
title: "Table Partitioning"
gist: "Split one huge table into smaller physical pieces by range, list or hash, so queries, maintenance and data retention stay fast."
layers: [db]
permalink: /db/partitioning/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Some tables grow without end: events, audit logs, measurements, orders over ten years. At hundreds of millions or billions of rows, indexes get deep, vacuum takes hours, and deleting old data means huge, slow `DELETE`s that bloat the table.

**Partitioning** splits a logical table into **partitions**, usually by time (one per month). Queries that filter by the partition key only touch the relevant partitions (**partition pruning**), each partition's indexes and vacuum are small, and dropping a year of old data is an instant `DROP TABLE` instead of a delete.

**Words you'll meet below**

- **Declarative partitioning**: PostgreSQL's built-in partitioned tables (version 10 onwards).
- **Partition key**: the column(s) deciding which partition a row goes to.
- **Range / list / hash partitioning**: by value ranges (dates), explicit lists (regions), or hash buckets.
- **Partition pruning**: skipping partitions that can't contain matching rows.
- **Detach / drop partition**: removing a partition from the table, or deleting it entirely.
- **pg_partman**: an extension that automates creating and dropping partitions.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Partitioning splits data *within one database*; [sharding]({{ site.baseurl }}/db/replication/) splits it *across servers*. Data warehouses partition by date by default. Time-series databases (TimescaleDB, built on PostgreSQL) automate partitioning as "chunks".

**In this track.** Partitioning works with [indexes]({{ site.baseurl }}/db/indexes/) (one per partition) and [BRIN]({{ site.baseurl }}/db/index-types/); it eases [vacuum]({{ site.baseurl }}/db/mvcc/) and [backups]({{ site.baseurl }}/db/backup-recovery/). Hibernate is mostly unaware of it, which is fine (see [entity mapping]({{ site.baseurl }}/jpa/entity-mapping/)).

**Where it shows up.** Event, audit and outbox tables, time-series metrics, retention policies ("keep 13 months"), and multi-tenant tables partitioned by tenant.

</details>

## The idea

- **Only partition big tables** (tens of millions of rows or more) with a clear key that most queries filter on.
- **Choose the key by access pattern and retention:** time for logs and events; tenant (list or hash) for multi-tenant isolation.
- **Queries must include the partition key** to benefit; otherwise every partition is scanned.
- **Primary keys and unique constraints must include the partition key.**
- **Create partitions ahead of time** (pg_partman or a scheduled job), plus a default partition to catch strays.
- **Retention:** `DETACH PARTITION ... CONCURRENTLY` then drop or archive.
- **Don't over-partition**: thousands of partitions slow planning.

## In code

```sql
create table event (
  id          bigint generated always as identity,
  occurred_at timestamptz not null,
  type        text not null,
  payload     jsonb not null,
  primary key (id, occurred_at)                    -- must include the partition key
) partition by range (occurred_at);

create table event_2026_12 partition of event
  for values from ('2026-12-01') to ('2027-01-01');
create table event_2027_01 partition of event
  for values from ('2027-01-01') to ('2027-02-01');
create table event_default partition of event default;

create index on event (type, occurred_at);         -- created on every partition

-- pruning: only event_2026_12 is scanned
explain select count(*) from event where occurred_at >= '2026-12-10' and occurred_at < '2026-12-11';

-- retention: instant, no bloat
alter table event detach partition event_2025_11 concurrently;
drop table event_2025_11;
```

## Pitfalls & production gotchas

- **Queries without the partition key** scan all partitions and get slower, not faster.
- **Missing future partitions** send rows to the default partition (or fail inserts without one).
- **Global uniqueness** across partitions isn't possible without including the key; plan ids accordingly.
- **Converting an existing huge table** requires a migration strategy (new partitioned table, backfill, swap).
- **Partitioning as a substitute for indexing**; it complements indexes, it doesn't replace them.

## Interview angle

> **What is table partitioning and why use it?** Splitting a large table into physical pieces by a key, for partition pruning, smaller indexes and maintenance, and cheap data retention.
>
> **Partitioning vs sharding?** Partitioning splits a table within one database server; sharding distributes data across several servers.
>
> **How do you delete old data from a partitioned table?** Detach and drop (or archive) the old partitions instead of running large deletes.

## My notes

<p class="empty">Nothing here yet.</p>

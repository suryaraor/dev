---
layout: concept
track: db
n: 6
slug: indexes
title: "Indexes: How B-Trees Make Queries Fast"
gist: "A sorted structure on one or more columns that turns full-table scans into a few page reads, at a cost on every write."
layers: [db]
permalink: /db/indexes/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Without an index, finding the orders of customer 42 means reading every row of the orders table: a **sequential scan**. Fine for a thousand rows, painful for a hundred million. An **index** is a separate, sorted structure (usually a **B-tree**) mapping column values to row locations, so the database can jump straight to the matching rows in a handful of page reads.

Indexes are the single most important performance tool in a relational database. They also have costs: every insert and update must maintain them, they take disk and memory, and the wrong index is pure overhead. Choosing them well means understanding how queries use them, especially **composite** (multi-column) indexes.

**Words you'll meet below**

- **B-tree**: a balanced tree keeping keys sorted, supporting equality, range and ordering lookups in logarithmic time.
- **Index scan / index-only scan**: reading rows via the index / answering entirely from the index.
- **Composite index**: an index on several columns, sorted by the first, then the second, and so on.
- **Leftmost prefix rule**: a composite index helps queries that constrain its leading columns.
- **Selectivity**: how few rows a condition matches; selective conditions benefit most from indexes.
- **Write amplification**: extra work every write does to maintain indexes.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** B-trees (1970) power almost every database and file system; the theory is in [balanced trees](https://suryarao.in/msds/ds/balanced-trees/). Hash indexes rely on [hash tables](https://suryarao.in/msds/ds/hash-tables/). Log-structured merge trees (Cassandra, RocksDB) trade read speed for write speed.

**In this track.** Beyond B-trees, see [index types]({{ site.baseurl }}/db/index-types/) (partial, covering, GIN, BRIN). [Query plans]({{ site.baseurl }}/db/query-plans/) show whether an index is used. Indexes support [keyset pagination]({{ site.baseurl }}/jpa/pagination/) and [join keys]({{ site.baseurl }}/db/sql-joins/).

**Where it shows up.** Slow-endpoint investigations, Flyway migrations adding indexes, foreign key columns without indexes, and write-heavy tables slowed by too many indexes.

</details>

## The idea

- **Index what you filter, join and sort on**, starting from your actual slow queries.
- **Composite index column order:** equality columns first, then the range or sort column. `(customer_id, created_at)` serves `WHERE customer_id = ? ORDER BY created_at DESC` perfectly.
- **Leftmost prefix:** that index helps `WHERE customer_id = ?` but not `WHERE created_at > ?` alone.
- **Functions defeat indexes**: `WHERE lower(email) = ?` needs an index on `lower(email)`.
- **Low-selectivity columns** (a boolean, a status with three values) rarely benefit alone; consider a [partial index]({{ site.baseurl }}/db/index-types/).
- **Create indexes without blocking writes** in production: `CREATE INDEX CONCURRENTLY`.
- **Remove unused indexes** (check `pg_stat_user_indexes.idx_scan`).

## In code

```sql
-- the query
select id, total, created_at from purchase_order
where customer_id = 42 and status = 'PAID'
order by created_at desc limit 20;

-- an index that serves filter and sort
create index concurrently purchase_order_cust_status_created_ix
  on purchase_order (customer_id, status, created_at desc);

-- expression index for case-insensitive lookup
create unique index customer_email_lower_uk on customer (lower(email));
select * from customer where lower(email) = lower('Pat@Example.com');

-- unused indexes
select relname as table, indexrelname as index, idx_scan
from pg_stat_user_indexes where idx_scan = 0 order by pg_relation_size(indexrelid) desc;
```

```java
// Flyway migration (non-transactional, so CONCURRENTLY works)
// V42__index_orders_by_customer.sql with flyway's executeInTransaction=false script config
```

## Pitfalls & production gotchas

- **Missing index on a foreign key** makes joins and parent deletes scan the whole child table.
- **Wrong column order** in composite indexes, so the index exists but can't be used.
- **Type mismatches** (comparing a `bigint` column with a text parameter) or implicit casts preventing index use.
- **Leading wildcards** (`LIKE '%term'`) can't use a B-tree; use trigram or full-text indexes.
- **`CREATE INDEX` without `CONCURRENTLY`** on a busy table blocks writes for minutes.
- **Too many indexes** on write-heavy tables slow every insert.

## Interview angle

> **How does a B-tree index speed up queries?** It keeps keys sorted in a shallow balanced tree, so lookups and range scans touch a few pages instead of the whole table.
>
> **How do you order columns in a composite index?** Equality-filtered columns first, then range or sort columns, following the leftmost-prefix rule.
>
> **Why not index every column?** Each index slows writes, uses disk and memory, and most would never be used.

## My notes

<p class="empty">Nothing here yet.</p>

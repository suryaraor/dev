---
layout: concept
track: db
n: 11
slug: mvcc
title: "MVCC, Vacuum & Bloat"
gist: "PostgreSQL keeps several versions of each row so readers never block writers; vacuum cleans up the old ones, or the table bloats."
layers: [db]
permalink: /db/mvcc/
---

<div class="intro" markdown="1">

**New to this? Start here.**

How can one transaction read a table while another is updating it, without either waiting? PostgreSQL's answer is **multi-version concurrency control**: an update doesn't overwrite a row in place; it writes a **new version** and marks the old one as expired. Each transaction sees the versions that were committed as of its **snapshot**. Readers never block writers, and writers never block readers.

The price is cleanup. Old versions (**dead tuples**) pile up until **VACUUM** removes them. If vacuum can't keep up, or a long-running transaction prevents it from removing versions some snapshot might still need, tables and indexes **bloat**, queries slow down, and in extreme cases the database must stop to prevent transaction id wraparound.

**Words you'll meet below**

- **MVCC**: multi-version concurrency control.
- **Tuple version**: one physical version of a row, with `xmin` (creating transaction) and `xmax` (expiring transaction).
- **Snapshot**: the set of transactions whose changes are visible to a query or transaction.
- **Dead tuple**: a row version no transaction can see anymore.
- **VACUUM / autovacuum**: reclaims dead tuples; the background daemon runs it automatically.
- **Bloat**: wasted space from dead tuples and fragmentation.
- **HOT update**: a heap-only tuple update that avoids touching indexes when no indexed column changed.
- **Transaction id wraparound**: 32-bit transaction ids running out unless old rows are frozen by vacuum.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** MVCC is used by PostgreSQL, Oracle, MySQL InnoDB and SQL Server (with snapshot isolation), with different storage designs: PostgreSQL keeps old versions in the table itself, while Oracle and InnoDB use undo logs. PostgreSQL's design makes rollbacks instant but requires vacuum.

**In this track.** MVCC snapshots implement [isolation levels]({{ site.baseurl }}/db/isolation-levels/); [locks]({{ site.baseurl }}/db/db-locking/) handle write-write conflicts. Long [transactions]({{ site.baseurl }}/db/acid-transactions/) are the main enemy of vacuum. Bloat shows up in [performance]({{ site.baseurl }}/db/db-performance/) work.

**Where it shows up.** Queue-like tables with constant updates and deletes, tables that grow even though row counts don't, "idle in transaction" sessions, and autovacuum tuning for hot tables.

</details>

## The idea

- **Every update is an insert plus an expiry**, so update-heavy tables generate dead tuples continuously.
- **Autovacuum** runs when dead tuples exceed a threshold (20% of the table by default); for large or hot tables, lower `autovacuum_vacuum_scale_factor` per table.
- **Long transactions block cleanup** of any version newer than their snapshot, across the whole database. Same for abandoned replication slots and prepared transactions.
- **HOT updates:** keep indexes off frequently updated columns and leave free space (`fillfactor`) so updates stay on the same page.
- **`VACUUM FULL`** rewrites the table but locks it exclusively; use `pg_repack` online instead.
- **Monitor** `n_dead_tup`, last autovacuum time, and the age of the oldest transaction.

## In code

```sql
-- which tables have the most dead tuples, and when were they vacuumed?
select relname, n_live_tup, n_dead_tup, last_autovacuum, last_autoanalyze
from pg_stat_user_tables order by n_dead_tup desc limit 10;

-- who is holding back cleanup?
select pid, state, now() - xact_start as xact_age, left(query, 60) as query
from pg_stat_activity
where xact_start is not null order by xact_start limit 5;

-- tune a hot queue table
alter table job set (autovacuum_vacuum_scale_factor = 0.01, autovacuum_vacuum_cost_limit = 2000, fillfactor = 80);
```

```text
-- see versions in action
select xmin, xmax, id, status from job where id = 7;
--  xmin  | xmax | id | status
-- 91234  |    0 |  7 | OPEN        (after an update, a new version with a new xmin appears)
```

## Pitfalls & production gotchas

- **Idle-in-transaction connections** from application bugs, silently preventing vacuum for hours.
- **Using a table as a high-churn queue** without tuning vacuum, leading to steady bloat.
- **Disabling autovacuum** "for performance", leading to bloat and wraparound emergencies.
- **Mass `UPDATE` of every row** doubling the table size until vacuum catches up; batch large updates.
- **Assuming `DELETE` frees disk space**; it creates dead tuples that vacuum makes reusable, not returned to the OS.

## Interview angle

> **What is MVCC?** Keeping multiple versions of rows so each transaction reads a consistent snapshot, and readers and writers don't block each other.
>
> **Why does PostgreSQL need VACUUM?** Updates and deletes leave dead row versions in the table; vacuum reclaims them and freezes old rows to prevent transaction id wraparound.
>
> **How can a long-running transaction hurt performance?** It prevents vacuum from removing versions newer than its snapshot, causing bloat database-wide.

## My notes

<p class="empty">Nothing here yet.</p>

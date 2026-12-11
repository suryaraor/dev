---
layout: concept
track: db
n: 12
slug: db-locking
title: "Row Locks, Lock Waits & Database Deadlocks"
gist: "Writers lock the rows they change; knowing which statements take which locks explains waits, timeouts, deadlocks and blocked migrations."
layers: [service, db]
permalink: /db/db-locking/
---

<div class="intro" markdown="1">

**New to this? Start here.**

MVCC lets readers and writers coexist, but two transactions trying to change the *same row* must take turns. The first takes a **row lock**; the second waits until the first commits or rolls back. Usually that's milliseconds. With a long transaction, a hot row (a shared counter), or locks taken in different orders, it becomes timeouts, pile-ups and **deadlocks**.

Tables have locks too. Most are harmless, but some schema changes need an **exclusive** table lock, and while they wait for it, every other query on that table queues behind them. A "quick" `ALTER TABLE` can take down an application this way.

**Words you'll meet below**

- **Row lock**: taken by `UPDATE`, `DELETE` and `SELECT ... FOR UPDATE / FOR SHARE`.
- **Table lock modes**: from `ACCESS SHARE` (any `SELECT`) to `ACCESS EXCLUSIVE` (many `ALTER TABLE` forms).
- **Lock queue**: waiting lock requests, served in order; a waiting exclusive request blocks later readers.
- **Deadlock**: transactions waiting on each other in a cycle; PostgreSQL detects it and aborts one.
- **`lock_timeout` / `statement_timeout`**: limits on how long to wait for a lock / run a statement.
- **`SKIP LOCKED` / `NOWAIT`**: skip rows locked by others / fail immediately instead of waiting.
- **Advisory lock**: an application-defined lock on a number, managed by the database.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Every database that supports concurrent writes uses locks for write-write conflicts; deadlock detection is a graph cycle search, the same idea as in-process [deadlocks]({{ site.baseurl }}/conc/deadlocks/). Zero-downtime schema changes are a discipline in their own right (tools like pg-osc, and Strong Migrations-style linting).

**In this track.** Locks complement [MVCC]({{ site.baseurl }}/db/mvcc/) and implement stronger [isolation]({{ site.baseurl }}/db/isolation-levels/). JPA exposes them as [pessimistic locking]({{ site.baseurl }}/jpa/pessimistic-locking/); [migrations]({{ site.baseurl }}/jpa/schema-migrations/) must be lock-aware.

**Where it shows up.** Job queues using `FOR UPDATE SKIP LOCKED`, inventory and seat reservations, deadlock errors in logs, scheduled jobs that should run on only one instance, and deploys that hang on a migration.

</details>

## The idea

- **Keep locks short:** lock late, commit early, no external calls while holding locks.
- **Consistent order:** update rows in a deterministic order (by id) to avoid deadlocks; retry on deadlock errors (SQLSTATE 40P01).
- **Work queues:** `SELECT ... FOR UPDATE SKIP LOCKED LIMIT n` lets many workers claim different jobs without blocking each other.
- **Hot rows:** a single counter row updated by every request serialises them; use per-shard counters or aggregate asynchronously.
- **Migrations:** set `lock_timeout` (a few seconds) so a DDL statement gives up instead of blocking everyone; add indexes `CONCURRENTLY`; add columns with constant defaults (fast since PostgreSQL 11); add constraints `NOT VALID` and validate separately.
- **Single-instance jobs:** `pg_try_advisory_lock(key)` (or ShedLock).

## In code

```sql
-- many workers, each claims different jobs
with next as (
  select id from job where status = 'OPEN'
  order by priority, created_at
  for update skip locked
  limit 10
)
update job set status = 'RUNNING', claimed_at = now(), worker = 'w-3'
where id in (select id from next)
returning *;

-- safe migration settings
set lock_timeout = '3s';
alter table purchase_order add column channel text;                       -- fast, no rewrite
alter table purchase_order add constraint po_channel_ck check (channel in ('WEB','APP')) not valid;
alter table purchase_order validate constraint po_channel_ck;            -- doesn't block writes

-- who is blocking whom?
select blocked.pid as blocked_pid, left(blocked.query, 50) as blocked_query,
       blocking.pid as blocking_pid, left(blocking.query, 50) as blocking_query
from pg_stat_activity blocked
join pg_stat_activity blocking on blocking.pid = any (pg_blocking_pids(blocked.pid));
```

## Pitfalls & production gotchas

- **The lock queue trap:** an `ALTER TABLE` waiting for a long-running `SELECT` blocks every new query on the table until it runs.
- **Deadlocks from inconsistent update order** in batch jobs and in parallel requests touching the same rows.
- **`FOR UPDATE` in a long transaction** holding rows while the code calls other services.
- **Foreign key checks** take `FOR KEY SHARE` locks on parent rows, which can surprise you under heavy concurrent inserts.
- **No `lock_timeout` in migrations**, so one deploy freezes production.

## Interview angle

> **How do multiple workers pick jobs from a table without conflicts?** `SELECT ... FOR UPDATE SKIP LOCKED` with a limit, then mark the claimed rows, in a short transaction.
>
> **How does PostgreSQL handle deadlocks?** It detects the cycle after `deadlock_timeout` and aborts one transaction with an error; the application should retry.
>
> **Why can a schema migration take down an app?** It needs an exclusive lock; while waiting, it blocks all subsequent queries on the table. Use `lock_timeout` and online-friendly DDL.

## My notes

<p class="empty">Nothing here yet.</p>

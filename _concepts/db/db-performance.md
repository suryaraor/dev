---
layout: concept
track: db
n: 20
slug: db-performance
title: "Database Performance Triage"
gist: "Find the queries that actually cost the most with pg_stat_statements, fix the top few, and watch connections, locks, cache and bloat."
layers: [repository, db]
permalink: /db/db-performance/
---

<div class="intro" markdown="1">

**New to this? Start here.**

"The database is slow" is rarely true in general. Usually a few queries cause most of the load: one missing index, one N+1 pattern, one report scanning a huge table every minute. The skill is finding *those* quickly and fixing them, rather than tuning server settings at random.

PostgreSQL's **`pg_stat_statements`** extension records every distinct query with its call count and total time, so you can rank queries by the load they put on the database. Add a look at active sessions, locks, cache hit rates and table bloat, and you have a systematic triage routine.

**Words you'll meet below**

- **`pg_stat_statements`**: aggregate statistics per normalised query.
- **Total time vs mean time**: overall load / per-call latency.
- **Cache hit ratio**: share of page reads served from memory.
- **`shared_buffers` / `work_mem`**: PostgreSQL's cache / per-operation memory for sorts and hashes.
- **Slow query log**: `log_min_duration_statement`, logging queries over a threshold.
- **`auto_explain`**: logging plans of slow queries automatically.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Managed databases add dashboards on top of the same data (AWS Performance Insights, Cloud SQL Query Insights). Application performance monitoring tools trace queries back to the endpoints that issue them. The method is the same everywhere: measure, rank, fix the biggest, repeat.

**In this track.** Triage leads to [query plans]({{ site.baseurl }}/db/query-plans/), [indexes]({{ site.baseurl }}/db/indexes/), [locking]({{ site.baseurl }}/db/db-locking/), [connection pools]({{ site.baseurl }}/db/connection-pooling/) and [vacuum]({{ site.baseurl }}/db/mvcc/). On the application side, many problems are [N+1 queries]({{ site.baseurl }}/jpa/n-plus-one/) or missing [batching]({{ site.baseurl }}/jpa/batching/).

**Where it shows up.** Incident calls about slow pages, database CPU alarms, capacity planning, and weekly reviews of the top queries.

</details>

## The idea

The routine:

1. **Rank by total time** in `pg_stat_statements`: a 2 ms query called 5 million times can matter more than a 3 s query called twice.
2. **For the top few**, get the plan (`EXPLAIN (ANALYZE, BUFFERS)`) with realistic parameters, fix (index, query rewrite, fewer calls from the app), and measure again.
3. **Check sessions**: long-running queries, idle-in-transaction, lock waits (`pg_stat_activity`).
4. **Check health**: cache hit ratio (above 99% for OLTP is typical), dead tuples and vacuum, unused and duplicate indexes, table and index bloat.
5. **Only then** tune settings (`shared_buffers` around 25% of RAM, `work_mem`, `random_page_cost` for SSDs, autovacuum).

Application-side wins are often biggest: removing N+1 queries, batching writes, caching reference data, paging with keysets.

## In code

```sql
create extension if not exists pg_stat_statements;

-- top queries by total time
select left(query, 80) as query, calls,
       round(total_exec_time::numeric / 1000, 1) as total_s,
       round(mean_exec_time::numeric, 2)          as mean_ms,
       rows
from pg_stat_statements
order by total_exec_time desc
limit 10;

-- what is running right now, longest first
select pid, now() - query_start as running_for, state, wait_event_type, left(query, 80)
from pg_stat_activity
where state <> 'idle' order by query_start;

-- cache hit ratio per table
select relname, heap_blks_hit::float / nullif(heap_blks_hit + heap_blks_read, 0) as hit_ratio
from pg_statio_user_tables order by heap_blks_read desc limit 10;
```

```yaml
# PostgreSQL settings worth having in every environment
log_min_duration_statement: 500ms
auto_explain.log_min_duration: 1s
idle_in_transaction_session_timeout: 60s
statement_timeout: 30s        # per role or per app, so runaway queries don't run forever
```

## Pitfalls & production gotchas

- **Optimising by mean time only**, missing the cheap query called millions of times.
- **Tuning server parameters first** instead of fixing the top queries.
- **Testing fixes on small data**, where everything is fast.
- **Resetting statistics** without recording a baseline, losing before/after comparison.
- **No statement timeout**, so a bad ad hoc query consumes resources for hours.

## Interview angle

> **How do you find the queries hurting a PostgreSQL database?** `pg_stat_statements` ranked by total execution time, then explain the top ones.
>
> **What would you check when the database CPU is at 100%?** Top queries by total time, active sessions and lock waits, missing indexes causing scans, and sudden changes in call counts from the application.
>
> **Name some application-side database performance fixes.** Removing N+1 queries, batching, caching reference data, keyset pagination, and selecting only needed columns.

## My notes

<p class="empty">Nothing here yet.</p>

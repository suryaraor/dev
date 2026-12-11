---
layout: concept
track: db
n: 8
slug: query-plans
title: "Reading Query Plans with EXPLAIN ANALYZE"
gist: "The database tells you exactly how it ran a query: which scans and joins, how many rows it expected versus got, and where the time went."
layers: [db]
permalink: /db/query-plans/
---

<div class="intro" markdown="1">

**New to this? Start here.**

SQL says *what* you want; the database's **query planner** decides *how* to get it: which index, which join algorithm, in which order. When a query is slow, guessing is a waste of time. **`EXPLAIN ANALYZE`** runs the query and shows the actual plan as a tree of steps, with row counts and timings for each.

Reading plans is a learnable skill. You look for the step where most time goes, compare **estimated** rows with **actual** rows (big differences mean the planner was misinformed), and check whether expected indexes were used. Most slow queries reveal their problem within a minute of reading the plan.

**Words you'll meet below**

- **Planner / optimizer**: the component choosing an execution plan by estimated cost.
- **Seq Scan / Index Scan / Index Only Scan / Bitmap Heap Scan**: ways of reading a table.
- **Nested Loop / Hash Join / Merge Join**: join algorithms.
- **Estimated vs actual rows**: the planner's guess versus reality.
- **Statistics**: the planner's knowledge of data distribution, refreshed by `ANALYZE`.
- **Buffers**: pages read from cache (shared hit) or disk (read).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Cost-based optimizers date back to IBM's System R in the 1970s and are in every serious database. Each has its own `EXPLAIN` format, but the concepts transfer. Visualisers like explain.dalibo.com and pgMustard make PostgreSQL plans easier to read.

**In this track.** Plans tell you whether [indexes]({{ site.baseurl }}/db/indexes/) and [index types]({{ site.baseurl }}/db/index-types/) are used, how [joins]({{ site.baseurl }}/db/sql-joins/) execute, and feed the [performance triage]({{ site.baseurl }}/db/db-performance/) workflow. For JPA, capture the SQL first (see [N+1]({{ site.baseurl }}/jpa/n-plus-one/)), then explain it.

**Where it shows up.** Slow endpoints, timeouts after data growth, "it's fast in dev but slow in prod" (different data and statistics), and query reviews before releases.

</details>

## The idea

- Run `EXPLAIN (ANALYZE, BUFFERS)` on the real query with realistic parameters, on production-like data. (`ANALYZE` executes it, so wrap writes in a transaction you roll back.)
- Read **inside out**: the most indented nodes run first; each node's time includes its children.
- **Find the expensive node**, then ask why:
  - **Seq Scan with a filter removing most rows**: missing or unusable index.
  - **Estimated 10 rows, actual 500,000**: stale or insufficient statistics, correlated columns; run `ANALYZE`, raise statistics targets, or create extended statistics.
  - **Nested Loop with many outer rows**: often a bad estimate; the planner expected few.
  - **Sort spilling to disk** (`external merge`): add an index providing the order, or raise `work_mem` for that query.
  - **Many buffer reads**: data not cached; maybe a covering index or less data.

## In code

```sql
explain (analyze, buffers)
select o.id, o.total from purchase_order o
where o.customer_id = 42 and o.status = 'PAID'
order by o.created_at desc limit 20;
```

```text
Limit  (cost=0.43..8.95 rows=20 width=22) (actual time=0.031..0.074 rows=20 loops=1)
  Buffers: shared hit=24
  ->  Index Scan using purchase_order_cust_status_created_ix on purchase_order o
        (cost=0.43..215.20 rows=505 width=22) (actual time=0.030..0.070 rows=20 loops=1)
        Index Cond: ((customer_id = 42) AND (status = 'PAID'::text))
        Buffers: shared hit=24
Planning Time: 0.120 ms
Execution Time: 0.093 ms
```

```text
-- before the index: the tell-tale shape
Sort  (actual time=812.4..812.5 rows=20)  Sort Method: top-N heapsort
  ->  Seq Scan on purchase_order o  (actual time=0.02..798.1 rows=505 loops=1)
        Filter: ((customer_id = 42) AND (status = 'PAID'::text))
        Rows Removed by Filter: 4999495
```

## Pitfalls & production gotchas

- **Explaining a different query** than the one the app runs (ORM-generated SQL, bind parameter types); capture the real SQL.
- **Generic plans for prepared statements**: after several executions PostgreSQL may switch to a generic plan that's bad for skewed values; check with `plan_cache_mode` when one parameter value is slow.
- **Testing on tiny dev data**, where seq scans are correct and fast.
- **`EXPLAIN ANALYZE` on a `DELETE`** actually deletes; use a transaction and roll back.
- **Fixing with hints or settings globally** instead of the real cause (stats, indexes, query shape).

## Interview angle

> **How do you investigate a slow query?** Capture the real SQL, run `EXPLAIN (ANALYZE, BUFFERS)` with realistic data, find the costliest node, compare estimated and actual rows, and fix the cause.
>
> **What does a big gap between estimated and actual rows mean?** The planner's statistics don't describe the data well, so it may pick bad join orders or scan types.
>
> **When is a sequential scan the right choice?** When a large fraction of the table is needed, or the table is small; index lookups would cost more.

## My notes

<p class="empty">Nothing here yet.</p>

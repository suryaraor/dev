---
layout: concept
track: db
n: 4
slug: aggregation-window
title: "Aggregation & Window Functions"
gist: "GROUP BY collapses rows into summaries; window functions compute rankings, running totals and comparisons while keeping every row."
layers: [db]
permalink: /db/aggregation-window/
---

<div class="intro" markdown="1">

**New to this? Start here.**

"Total sales per day." "Number of orders per customer." That's **aggregation**: `GROUP BY` collapses many rows into one per group, with functions like `count`, `sum` and `avg`.

But many questions need a summary *alongside* each row: each order with the customer's running total, the top three products per category, the change from the previous month. **Window functions** do exactly that: they compute over a "window" of related rows without collapsing them. Once you know them, a whole class of awkward self-joins and application-side loops disappears.

**Words you'll meet below**

- **`GROUP BY`**: groups rows that share values, one output row per group.
- **Aggregate function**: `count`, `sum`, `avg`, `min`, `max`, `string_agg`, and more.
- **`HAVING`**: filters groups after aggregation (`WHERE` filters rows before).
- **Window function**: a calculation over related rows, written with `OVER (...)`.
- **`PARTITION BY` / `ORDER BY` in `OVER`**: which rows form the window / their order within it.
- **`row_number`, `rank`, `lag`, `lead`**: common window functions.
- **`FILTER`**: restricting an aggregate to some rows, such as `count(*) FILTER (WHERE status = 'PAID')`.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Window functions arrived in the SQL:2003 standard and are now in every major database. They're the SQL equivalent of pandas `groupby().transform()` and dplyr's grouped `mutate`. Analytical databases (BigQuery, Snowflake, DuckDB) lean on them heavily.

**In this track.** Aggregations often run over [joins]({{ site.baseurl }}/db/sql-joins/); complex ones read better with [CTEs]({{ site.baseurl }}/db/ctes-subqueries/); their cost shows in [query plans]({{ site.baseurl }}/db/query-plans/). Moving them from Java loops into SQL is a common [performance]({{ site.baseurl }}/db/db-performance/) win, and they can feed [JPA projections]({{ site.baseurl }}/jpa/projections/).

**Where it shows up.** Dashboards and reports, "latest row per group" queries (latest status per order), leaderboards, and month-over-month comparisons.

</details>

## The idea

- Every selected column must be grouped or aggregated (PostgreSQL allows non-aggregated columns that are functionally dependent on a grouped primary key).
- **`FILTER`** computes several conditional counts in one pass.
- **Top N per group:** `row_number() OVER (PARTITION BY ... ORDER BY ...)` then filter `= 1` or `<= N` in an outer query. PostgreSQL's `DISTINCT ON` is a shortcut for N = 1.
- **Running totals and moving averages:** `sum(...) OVER (ORDER BY ... ROWS BETWEEN ...)`.
- **Comparisons with the previous row:** `lag()` and `lead()`.
- Window functions run after `WHERE` and `GROUP BY`, so you can't filter on them directly; wrap in a subquery or CTE.

## In code

```sql
-- conditional counts in one pass
select customer_id,
       count(*)                                   as orders,
       count(*) filter (where status = 'CANCELLED') as cancelled,
       sum(total)                                 as spend
from purchase_order
group by customer_id
having count(*) >= 3;

-- latest order per customer
select * from (
  select o.*, row_number() over (partition by customer_id order by created_at desc, id desc) as rn
  from purchase_order o
) x where rn = 1;

-- monthly revenue with change from the previous month and a running total
select month, revenue,
       revenue - lag(revenue) over (order by month)   as change,
       sum(revenue) over (order by month)             as running_total
from (
  select date_trunc('month', created_at) as month, sum(total) as revenue
  from purchase_order where status = 'PAID' group by 1
) m
order by month;
```

## Pitfalls & production gotchas

- **`count(column)` vs `count(*)`**: the former skips nulls.
- **`avg` of integers** returns numeric in PostgreSQL but integer division elsewhere; and averages of averages are wrong.
- **Non-deterministic `row_number`** when the `ORDER BY` has ties; add a unique tiebreaker.
- **Loading rows into Java to aggregate** them; the database does it faster with less data transferred.
- **Window functions over huge partitions** without supporting indexes, leading to big sorts spilling to disk.

## Interview angle

> **`WHERE` vs `HAVING`?** `WHERE` filters rows before grouping; `HAVING` filters groups after aggregation.
>
> **How do you get the latest row per group?** `row_number()` over a partition ordered by time descending and keep `rn = 1` (or `DISTINCT ON` in PostgreSQL).
>
> **What's the difference between `GROUP BY` and a window function?** `GROUP BY` collapses rows into one per group; a window function computes over related rows while keeping each row.

## My notes

<p class="empty">Nothing here yet.</p>

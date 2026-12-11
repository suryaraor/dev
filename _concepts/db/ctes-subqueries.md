---
layout: concept
track: db
n: 5
slug: ctes-subqueries
title: "CTEs, Subqueries & Recursive Queries"
gist: "Break complex SQL into named steps with WITH, use correlated subqueries and LATERAL when needed, and walk trees with recursive CTEs."
layers: [db]
permalink: /db/ctes-subqueries/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A big report query can become a wall of nested parentheses. **Common table expressions** (CTEs, the `WITH` clause) let you name each step, like local variables in code: first the paid orders, then totals per customer, then the top customers. The query reads top to bottom.

CTEs also unlock **recursion**: a `WITH RECURSIVE` query can walk a hierarchy (categories and subcategories, an org chart, a bill of materials) of any depth in a single statement. And **subqueries**, including correlated ones and PostgreSQL's `LATERAL`, let you compute something per row that a plain join can't express neatly.

**Words you'll meet below**

- **CTE**: a named subquery defined with `WITH name AS (...)`.
- **Recursive CTE**: a CTE that refers to itself, for hierarchies and graphs.
- **Subquery**: a query nested inside another.
- **Correlated subquery**: a subquery that refers to columns of the outer row.
- **`LATERAL` join**: a join where the right side can refer to the current left row, like a per-row function call.
- **Materialised vs inlined CTE**: computed once and stored / merged into the main query.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** CTEs (SQL:1999) made SQL far more readable and are now universal. Recursive CTEs give SQL the power to traverse [trees](https://suryarao.in/msds/ds/trees/) and [graphs](https://suryarao.in/msds/ds/graphs/), though dedicated graph databases do deep traversals better.

**In this track.** CTEs organise [aggregations and window functions]({{ site.baseurl }}/db/aggregation-window/) and [joins]({{ site.baseurl }}/db/sql-joins/); since PostgreSQL 12 they're usually inlined, so they appear in [query plans]({{ site.baseurl }}/db/query-plans/) like ordinary subqueries. In JPA they're available through [native queries]({{ site.baseurl }}/jpa/queries/) and Hibernate 6's HQL.

**Where it shows up.** Reporting queries, category trees, organisational hierarchies, "top N per row" lookups, and data-fixing scripts that need several steps.

</details>

## The idea

- **Readability first:** one CTE per logical step.
- **Inlining:** PostgreSQL 12+ inlines CTEs referenced once; use `MATERIALIZED` to force a one-time evaluation (an optimisation fence) or `NOT MATERIALIZED` to force inlining.
- **Recursive CTE structure:** an anchor query, `UNION ALL`, and a recursive step joining back to the CTE. Guard against cycles (track the path or use PostgreSQL 14's `CYCLE` clause) and limit depth.
- **`LATERAL`** for top-N per row and calling set-returning functions per row.
- **Data-modifying CTEs** (`WITH moved AS (DELETE ... RETURNING *) INSERT ...`) do several writes atomically in one statement.

## In code

```sql
-- step by step
with paid as (
  select * from purchase_order where status = 'PAID' and created_at >= now() - interval '90 days'
), per_customer as (
  select customer_id, sum(total) as spend, count(*) as orders from paid group by customer_id
)
select c.full_name, p.spend, p.orders
from per_customer p join customer c on c.id = p.customer_id
order by p.spend desc limit 10;

-- a category tree of any depth, with the path
with recursive tree as (
  select id, parent_id, name, 1 as depth, array[id] as path
  from category where parent_id is null
  union all
  select c.id, c.parent_id, c.name, t.depth + 1, t.path || c.id
  from category c join tree t on c.parent_id = t.id
  where not c.id = any (t.path) and t.depth < 20          -- cycle and depth guard
)
select repeat('  ', depth - 1) || name as label from tree order by path;

-- top 3 recent orders per customer with LATERAL
select c.id, c.full_name, o.id as order_id, o.total
from customer c
cross join lateral (
  select id, total from purchase_order where customer_id = c.id order by created_at desc limit 3
) o;

-- archive old rows atomically
with moved as (
  delete from audit_log where created_at < now() - interval '1 year' returning *
)
insert into audit_log_archive select * from moved;
```

## Pitfalls & production gotchas

- **Assuming CTEs are always materialised** (true before PostgreSQL 12) or always inlined; check the plan.
- **Unbounded recursion** on cyclic data.
- **Correlated subqueries in `SELECT`** executing once per row on large results; a join or `LATERAL` may be better, check the plan.
- **Huge single statements** for data fixes that lock many rows for a long time; batch them.

## Interview angle

> **What is a CTE and why use one?** A named subquery in a `WITH` clause, for readability, reuse within the query, and recursion.
>
> **How do you query a hierarchy of unknown depth?** A recursive CTE: an anchor for the roots plus a recursive step joining children to the previous level, with cycle protection.
>
> **What does `LATERAL` do?** Lets a subquery in `FROM` reference columns of preceding tables, so it runs per row, like a correlated subquery that returns rows.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: db
n: 3
slug: sql-joins
title: "Joins & Set Operations"
gist: "Combine rows from several tables by matching keys: inner, left, semi and anti joins, plus UNION, INTERSECT and EXCEPT."
layers: [db]
permalink: /db/sql-joins/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Normalised data lives in many tables, so almost every useful query **joins** them: orders with their customers, products with their stock levels. A join pairs up rows from two tables wherever a condition matches, usually a foreign key equal to a primary key.

The kind of join decides what happens to rows *without* a match. An **inner join** drops them. A **left join** keeps every row from the left table, filling the right side with nulls. Knowing which you need, and how to express "customers who have *no* orders" correctly, is everyday SQL.

**Words you'll meet below**

- **Inner join**: only matching pairs.
- **Left (outer) join**: all left rows, with nulls where the right has no match.
- **Full outer join**: all rows from both sides.
- **Cross join**: every combination (a Cartesian product).
- **Semi join (`EXISTS`)**: left rows that have at least one match, each returned once.
- **Anti join (`NOT EXISTS`)**: left rows with no match.
- **Set operations**: `UNION`, `INTERSECT`, `EXCEPT` combine whole result sets.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Joins are relational algebra put into practice; the same operations appear in pandas `merge`, dplyr's `left_join` and Spark (see [joins in data science](https://suryarao.in/msds/pds/joins/)). The database's optimizer chooses *how* to join (nested loop, hash, merge), which you'll see in [query plans]({{ site.baseurl }}/db/query-plans/).

**In this track.** Joins follow from [normalization]({{ site.baseurl }}/db/normalization/), get fast with [indexes]({{ site.baseurl }}/db/indexes/) on join keys, and combine with [aggregation]({{ site.baseurl }}/db/aggregation-window/). In JPA they appear as [fetch strategies]({{ site.baseurl }}/jpa/fetch-strategies/) and the [N+1 problem]({{ site.baseurl }}/jpa/n-plus-one/).

**Where it shows up.** Every report, every DTO [projection]({{ site.baseurl }}/jpa/projections/), and subtle bugs like row counts doubling after adding a join.

</details>

## The idea

- **Filters on the right table of a left join** go in the `ON` clause; putting them in `WHERE` silently turns it back into an inner join.
- **"Has none" queries:** use `NOT EXISTS`; `NOT IN` with a subquery returns nothing if the subquery contains a null.
- **"Has at least one" queries:** `EXISTS` avoids duplicate rows that a join to a one-to-many would create.
- **Row multiplication:** joining two one-to-many children (lines and payments) multiplies rows and inflates sums; aggregate each child separately first.
- **`UNION ALL`** over `UNION` unless you need duplicates removed (removing them costs a sort or hash).

## In code

```sql
-- every customer, with order count (0 for none): filter for the right table in ON
select c.id, c.full_name, count(o.id) as paid_orders
from customer c
left join purchase_order o on o.customer_id = c.id and o.status = 'PAID'
group by c.id, c.full_name;

-- customers with no orders at all (anti join)
select c.* from customer c
where not exists (select 1 from purchase_order o where o.customer_id = c.id);

-- customers with at least one shipped order (semi join, no duplicates)
select c.* from customer c
where exists (select 1 from purchase_order o where o.customer_id = c.id and o.status = 'SHIPPED');

-- the inflation trap and the fix: aggregate children separately
select o.id, l.items_total, p.paid_total
from purchase_order o
join (select order_id, sum(qty * unit_price) items_total from order_line group by order_id) l on l.order_id = o.id
left join (select order_id, sum(amount) paid_total from payment group by order_id) p on p.order_id = o.id;
```

## Pitfalls & production gotchas

- **`WHERE` on a left-joined table** discarding the unmatched rows you wanted.
- **`NOT IN` with nulls** returning no rows at all.
- **Duplicate rows from one-to-many joins**, "fixed" with `DISTINCT` that hides the real problem and costs a sort.
- **Joining on unindexed columns** in large tables.
- **Accidental cross joins** from a missing join condition (old comma syntax makes this easy).

## Interview angle

> **Inner vs left join?** Inner keeps only matches; left keeps all left rows, with nulls when the right side has no match.
>
> **How do you find rows in A with no match in B?** `NOT EXISTS` (or a left join with `WHERE b.id IS NULL`); avoid `NOT IN` when nulls are possible.
>
> **Why might a sum be too large after a join?** Joining multiple one-to-many tables multiplies rows; aggregate each child before joining.

## My notes

<p class="empty">Nothing here yet.</p>

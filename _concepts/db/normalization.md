---
layout: concept
track: db
n: 2
slug: normalization
title: "Normalization & Denormalization"
gist: "Store each fact once to avoid update anomalies, then denormalise deliberately where reads demand it."
layers: [db]
permalink: /db/normalization/
---

<div class="intro" markdown="1">

**New to this? Start here.**

If a customer's address is copied onto every one of their orders, changing the address means updating hundreds of rows, and forgetting one leaves the data contradicting itself. **Normalization** is the discipline of organising tables so that each fact is stored in exactly one place.

The normal forms (1NF, 2NF, 3NF and beyond) formalise this, but the practical rule is simple: every non-key column should describe the key, the whole key, and nothing but the key. Then, for reporting or performance, you may **denormalise** on purpose: copying data, keeping summary columns, or building read models, while knowing exactly what you must keep in sync.

**Words you'll meet below**

- **Normal forms**: 1NF (atomic values, no repeating groups), 2NF (no partial dependency on a composite key), 3NF (no dependency between non-key columns).
- **Functional dependency**: one column's value determining another's.
- **Update anomaly**: inconsistency caused by a fact stored in several places.
- **Denormalization**: deliberately duplicating data for read performance.
- **Snapshot data**: values copied on purpose to preserve history, like the price at the time of purchase.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Normalization comes from Codd's work in the early 1970s and is the default for transactional (OLTP) systems. Analytical warehouses (OLAP) deliberately denormalise into star schemas for fast aggregation. Document databases denormalise by design, embedding related data in one document.

**In this track.** It builds on [keys and constraints]({{ site.baseurl }}/db/relational-model/), shapes how you write [joins]({{ site.baseurl }}/db/sql-joins/), and is traded against read speed in [performance work]({{ site.baseurl }}/db/db-performance/). [NoSQL stores]({{ site.baseurl }}/db/nosql/) take the opposite default.

**Where it shows up.** Schema design reviews, JPA [entity design]({{ site.baseurl }}/jpa/entity-mapping/), reporting tables, and the classic bug where the order shows the customer's *current* address instead of the address it shipped to.

</details>

## The idea

- **Normalise first** (3NF is usually right for transactional data), then denormalise only with a measured reason.
- **Snapshots aren't denormalisation:** an order's shipping address and line prices *should* be copied at purchase time, because they're historical facts, not references to current data.
- **Common deliberate denormalisations:** counters and totals (`order.total`), a `last_order_at` on customers, search columns, materialised views for reports.
- **Keep denormalised data in sync** in the same transaction, by triggers, or by rebuilding (materialised views refresh).
- **Lookup tables vs enums vs check constraints:** lookup tables when values carry attributes or change often; check constraints for small fixed sets.

## In code

```sql
-- unnormalised: customer facts repeated per order
-- orders(id, customer_email, customer_name, customer_city, product_name, product_price, qty)

-- 3NF: each fact once
create table product (id bigint primary key, name text not null, list_price numeric(10,2) not null);
create table order_line (
  order_id    bigint not null references purchase_order (id),
  line_no     int    not null,
  product_id  bigint not null references product (id),
  qty         int    not null check (qty > 0),
  unit_price  numeric(10,2) not null,       -- snapshot: price at purchase, deliberately copied
  primary key (order_id, line_no)
);

-- deliberate denormalisation for a dashboard
create materialized view daily_sales as
select date_trunc('day', o.created_at) as day, sum(l.qty * l.unit_price) as revenue
from purchase_order o join order_line l on l.order_id = o.id
group by 1;
refresh materialized view concurrently daily_sales;   -- needs a unique index on the view
```

## Pitfalls & production gotchas

- **Comma-separated lists in a column** (`tags = 'a,b,c'`) break 1NF and make queries and indexing painful; use a child table or a proper array/JSONB with care.
- **Referencing mutable data for history** (joining to the current product price for old invoices).
- **Premature denormalisation** "for performance" without measuring; joins on indexed keys are fast.
- **Denormalised columns drifting** because one code path forgot to update them.

## Interview angle

> **What problem does normalization solve?** Update, insert and delete anomalies caused by storing the same fact in several places.
>
> **Explain 3NF briefly.** Every non-key column depends on the key, the whole key, and nothing but the key.
>
> **When would you denormalize?** For measured read-performance needs (reports, counters, search), keeping the copies in sync deliberately; and for historical snapshots, which are correct by design.

## My notes

<p class="empty">Nothing here yet.</p>

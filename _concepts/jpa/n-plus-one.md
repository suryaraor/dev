---
layout: concept
track: jpa
n: 7
slug: n-plus-one
title: "The N+1 Query Problem"
gist: "One query loads N parents, then N more queries load each parent's children: the most common JPA performance bug."
layers: [repository, db]
permalink: /jpa/n-plus-one/
---

<div class="intro" markdown="1">

**New to this? Start here.**

You load 100 orders with one query and show each order's customer name. It looks like one database trip, but because `customer` is lazy, Hibernate runs one extra query per order to load it: **1 + 100 queries**. That is the **N+1 problem**.

It's easy to miss in development, where there are five rows and everything feels instant. In production, with thousands of rows and a database across the network, the same page takes seconds. The fix is to tell JPA up front what you need, so it loads it in one or two queries.

**Words you'll meet below**

- **N+1**: one query for the list plus one query per item for an association.
- **Round trip**: one request and response between the app and the database, typically 0.5 to 2 ms each even when the query itself is instant.
- **Fetch join**: `JOIN FETCH` in JPQL, loading an association in the same query.
- **Entity graph**: a declaration of which associations to load, attached to a query.
- **Batch fetching**: loading lazy associations for many parents in one `IN (...)` query.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** N+1 is a classic ORM anti-pattern in every ecosystem: Rails has the Bullet gem to detect it, Django has `select_related`, GraphQL has DataLoader. The root cause is always the same: navigation that looks free in code is a database round trip in reality, and [big-O](https://suryarao.in/msds/ds/big-o/) in round trips matters more than in CPU.

**In this track.** It is the direct result of [lazy loading]({{ site.baseurl }}/jpa/fetch-types/) on [associations]({{ site.baseurl }}/jpa/relationships/). The fixes are [fetch strategies]({{ site.baseurl }}/jpa/fetch-strategies/) and [DTO projections]({{ site.baseurl }}/jpa/projections/); paging a fetch join has its own trap, covered in [pagination]({{ site.baseurl }}/jpa/pagination/).

**Where it shows up.** List pages, REST endpoints returning collections, JSON serialization of entities, and batch jobs. It is the first thing to look for when a JPA endpoint is slow.

</details>

## The idea

The pattern:

```text
SELECT * FROM orders WHERE status = 'OPEN'          -- 1 query, N rows
SELECT * FROM customer WHERE id = ?                  -- repeated N times
```

How to detect it:

- SQL logging in development (`org.hibernate.SQL=debug`), and look for repeated statements.
- Hibernate statistics (`spring.jpa.properties.hibernate.generate_statistics=true`) report query counts per session.
- In tests, assert the number of statements (for example with `datasource-proxy` or `QuickPerf`).
- In production, APM tools and traces show hundreds of identical spans.

How to fix it, in order of preference:

1. **Fetch join or entity graph** for the use case.
2. **DTO projection** that selects exactly the columns needed.
3. **Batch fetching** (`hibernate.default_batch_fetch_size`) as a safety net: N+1 becomes 1 + N/size.

## In code

```java
// Before: N+1
List<Order> open = orders.findByStatus(Status.OPEN);
open.forEach(o -> System.out.println(o.getCustomer().getName()));   // one query per order

// After: one query
@Query("select o from Order o join fetch o.customer where o.status = :status")
List<Order> findOpenWithCustomer(Status status);

// Or with an entity graph on a derived query
@EntityGraph(attributePaths = "customer")
List<Order> findByStatus(Status status);
```

```yaml
spring:
  jpa:
    properties:
      hibernate:
        default_batch_fetch_size: 50     # safety net for the cases you missed
```

## Pitfalls & production gotchas

- **EAGER doesn't fix it.** An eager association loaded by a JPQL query is still fetched with separate queries afterwards.
- **Fetch-joining two collections** creates a Cartesian product (`MultipleBagFetchException` for lists). Fetch one collection per query, or use batch fetching for the second.
- **Fetch join with paging** pulls every row into memory and pages there (see [pagination]({{ site.baseurl }}/jpa/pagination/)).
- **Hidden N+1 in serialization** when entities are returned from controllers.
- **Nested N+1:** orders, then lines, then products: N×M queries.

## Interview angle

> **What is the N+1 problem and how do you fix it?** A list query followed by one query per row for an association. Fix with fetch joins, entity graphs, DTO projections or batch fetching.
>
> **How would you detect N+1 in an existing app?** SQL logs, Hibernate statistics, query-count assertions in tests, or APM traces.
>
> **Why can't you fetch-join two bags?** The joined rows multiply (a Cartesian product), and Hibernate can't tell duplicates apart in `List` bags.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: jpa
n: 12
slug: pagination
title: "Pagination: Offset vs Keyset"
gist: "Return large result sets a page at a time; offset paging is easy, keyset paging stays fast on deep pages."
layers: [repository, db, controller]
permalink: /jpa/pagination/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A table with a million orders can't be sent to the browser in one response. You split it into **pages**: the first 20, the next 20 and so on.

The simple way is **offset pagination**: "skip 40 rows, take 20". It is easy to build, and lets users jump to page 37, but the database still has to walk past every skipped row, so deep pages get slower and slower. **Keyset pagination** remembers the last row you saw ("orders older than this one") and asks for the next 20 after it, which stays fast no matter how deep you go.

**Words you'll meet below**

- **Offset / limit**: skip N rows / return at most M rows.
- **Keyset (seek) pagination**: continue after the last seen sort key instead of skipping rows.
- **Cursor**: an opaque token encoding where the next page starts.
- **`Pageable`**: Spring Data's page number, size and sort, bound from `?page=2&size=20&sort=createdAt,desc`.
- **Stable sort**: an ordering with a unique tiebreaker (usually the id), so rows never shift between pages.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Every large API paginates; GitHub, Stripe and Slack all moved to cursor-based paging for scale. The reason is how databases work: an index is a sorted [balanced tree](https://suryarao.in/msds/ds/balanced-trees/), and seeking to a key is logarithmic, while skipping N rows is linear.

**In this track.** It is a feature of [Spring Data repositories]({{ site.baseurl }}/jpa/spring-data-repos/), best combined with [projections]({{ site.baseurl }}/jpa/projections/). Paging a [collection fetch join]({{ site.baseurl }}/jpa/fetch-strategies/) is a known trap. Paged endpoints are what [REST controllers]({{ site.baseurl }}/boot/rest-controllers/) should return for any list.

**Where it shows up.** Admin grids, infinite scroll, public APIs, and batch jobs walking a big table, where deep offsets turn a ten-minute job into a ten-hour one.

</details>

## The idea

- **Offset:** `Pageable` with `Page<T>` (adds a `count(*)` query) or `Slice<T>` (fetches size + 1 to know if there's more). Cost grows with the offset.
- **Keyset:** `where (created_at, id) < (:lastCreatedAt, :lastId) order by created_at desc, id desc limit 20`, backed by an index on `(created_at, id)`. Constant cost; no "jump to page N".
- Spring Data 3.1+ supports keyset scrolling with `ScrollPosition` and `Window<T>`.
- **Always sort by a unique key last**, or rows with equal sort values can appear twice or never.

## In code

```java
public interface OrderRepository extends JpaRepository<Order, Long> {

    Page<OrderSummary> findByStatus(Status status, Pageable pageable);          // offset

    Window<OrderSummary> findFirst20ByStatusOrderByCreatedAtDescIdDesc(        // keyset
            Status status, ScrollPosition position);
}

// offset: /api/orders?status=OPEN&page=3&size=20&sort=createdAt,desc
@GetMapping
Page<OrderSummary> list(Status status, @PageableDefault(size = 20, sort = "createdAt",
                        direction = Sort.Direction.DESC) Pageable p) {
    return orders.findByStatus(status, p);
}

// keyset: walk the whole table for a batch job
Window<OrderSummary> w = orders.findFirst20ByStatusOrderByCreatedAtDescIdDesc(OPEN, ScrollPosition.keyset());
while (!w.isEmpty()) {
    w.forEach(this::process);
    if (!w.hasNext()) break;
    w = orders.findFirst20ByStatusOrderByCreatedAtDescIdDesc(OPEN, w.positionAt(w.size() - 1));
}
```

```sql
create index idx_orders_status_created on orders (status, created_at desc, id desc);
```

## Pitfalls & production gotchas

- **The count query.** On big tables `count(*)` can cost more than the page itself. Use `Slice` or keyset when the total isn't needed.
- **Collection fetch join with paging** makes Hibernate fetch everything and page in memory. Page the ids first, then fetch details for those ids.
- **Unbounded page size.** Cap `size` (`spring.data.web.pageable.max-page-size`, default 2000) at something sensible.
- **Unstable order.** Sorting by a non-unique column without an id tiebreaker gives duplicates and gaps.
- **Data changing between pages** shifts offset pages; keyset pages are stable.

## Interview angle

> **Why does `OFFSET 1000000` get slow?** The database still reads and discards a million rows.
>
> **What is keyset pagination?** Seek past the last seen sort key using an index; constant cost per page, no random page access.
>
> **`Page` vs `Slice`?** `Page` adds a count query and knows the total; `Slice` only knows if there's a next page.

## My notes

<p class="empty">Nothing here yet.</p>

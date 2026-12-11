---
layout: concept
track: jpa
n: 8
slug: fetch-strategies
title: "Fetch Joins, Entity Graphs & Batch Fetching"
gist: "Decide per use case what to load, in one query or a few, instead of baking it into the mapping."
layers: [repository]
permalink: /jpa/fetch-strategies/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Once all your associations are lazy, every screen and API call needs a **fetch plan**: which related data to load together with the main entity. Load too little and you get N+1 queries; load too much and you drag half the database into memory.

JPA and Hibernate offer three tools. A **fetch join** writes the loading into the query itself. An **entity graph** declares the associations separately and attaches them to any query, including Spring Data's derived ones. **Batch fetching** keeps loading lazy, but loads many parents' children in one go.

**Words you'll meet below**

- **`JOIN FETCH`**: a JPQL join that also populates the association.
- **`@EntityGraph`**: a Spring Data annotation listing associations to load.
- **Fetch graph vs load graph**: load only the listed attributes eagerly / the listed ones plus whatever is eager in the mapping.
- **`@BatchSize` / `default_batch_fetch_size`**: load lazy associations for many owners with one `IN` query.
- **Cartesian product**: the row explosion from joining two independent collections.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Every data-access layer needs to say "load this with that": `include` in Entity Framework and Prisma, `select_related` and `prefetch_related` in Django, `preload` in Rails. JPA spreads the same choice across JPQL, annotations and Hibernate settings.

**In this track.** These are the fixes for the [N+1 problem]({{ site.baseurl }}/jpa/n-plus-one/) and for the [`LazyInitializationException`]({{ site.baseurl }}/jpa/fetch-types/). When you only need a few columns, a [DTO projection]({{ site.baseurl }}/jpa/projections/) is better still. Combining fetch joins with [pagination]({{ site.baseurl }}/jpa/pagination/) needs care.

**Where it shows up.** Detail pages (an order with its lines and customer), list pages, and any repository method named `findWithXxxById`.

</details>

## The idea

- **Fetch join**: precise, in the query. `distinct` is no longer needed for de-duplicating parents in Hibernate 6.
- **Entity graph**: reusable, works with derived queries and `findById`. In Spring Data, `@EntityGraph(attributePaths = ...)` defaults to a fetch graph.
- **Batch fetching**: lazy stays lazy, but when the first proxy or collection is touched, Hibernate loads up to `size` of them at once. Great as a global default (16 to 100).
- **Rules of thumb:** fetch-join to-one associations freely; fetch-join at most one collection per query; use batch fetching or a second query for other collections.

## In code

```java
public interface OrderRepository extends JpaRepository<Order, Long> {

    @Query("""
        select o from Order o
        join fetch o.customer
        left join fetch o.lines l
        left join fetch l.product
        where o.id = :id
        """)
    Optional<Order> findDetailById(long id);

    @EntityGraph(attributePaths = {"customer"})
    Page<Order> findByStatus(Status status, Pageable pageable);   // to-one only: safe to page
}

@Entity
public class Order {
    @OneToMany(mappedBy = "order")
    @BatchSize(size = 50)            // collections for 50 orders load in one IN (...) query
    private Set<Shipment> shipments = new HashSet<>();
}
```

The two-query approach for two collections:

```java
Order o = orders.findDetailById(id).orElseThrow();       // lines fetched
shipments.findByOrderIdIn(List.of(id));                   // second collection, populated in the same context
```

## Pitfalls & production gotchas

- **Two collection fetch joins** multiply rows; with `List`s Hibernate throws `MultipleBagFetchException`, and switching to `Set` just hides a slow Cartesian product.
- **Fetch join plus `Pageable` on a collection** triggers in-memory paging (`HHH90003004` warning, or an error with `hibernate.query.fail_on_pagination_over_collection_fetch=true`, which you should set).
- **Filtering a fetched collection** (`join fetch o.lines l where l.qty > 5`) gives you a partial collection that Hibernate treats as complete. Don't filter fetch joins.
- **Graphs that grow forever.** One giant graph reused everywhere is just EAGER by another name; keep graphs per use case.

## Interview angle

> **Fetch join vs entity graph?** Same result; the join is written in the query, the graph is declared separately and can be attached to derived queries.
>
> **What does `@BatchSize` do?** Loads lazy associations for many owners in one `IN` query, turning N+1 into roughly 1 + N/size.
>
> **How do you load two collections of an entity efficiently?** Fetch-join one and batch-fetch or separately query the other.

## My notes

<p class="empty">Nothing here yet.</p>

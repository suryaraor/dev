---
layout: concept
track: jpa
n: 11
slug: projections
title: "DTO Projections"
gist: "Select exactly the columns a use case needs into records or interfaces, instead of loading full managed entities."
layers: [repository, controller]
permalink: /jpa/projections/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Loading an entity loads all of its columns, registers it in the persistence context, keeps a snapshot for dirty checking, and brings lazy-loading proxies along. That's the right tool when you're going to change the data. For a read-only screen that shows four fields, it's a lot of wasted work.

A **projection** asks for just what you need. You describe the shape, with a Java record or an interface, and JPA selects only those columns into it. The result isn't managed, can't trigger lazy loads, and is often several times faster.

**Words you'll meet below**

- **DTO**: data transfer object, a plain class shaped for one use.
- **Interface projection**: an interface of getters; Spring Data creates a proxy implementing it.
- **Class / record projection**: a concrete type filled through its constructor.
- **Constructor expression**: JPQL's `select new com.acme.OrderSummary(...)`.
- **Read model**: data shaped for reading, separate from the model used for writes.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Separating how you read from how you write is the core of CQRS (command query responsibility segregation). You don't need the full pattern to get most of the benefit: entities for commands, projections for queries. GraphQL and "select only needed fields" in any ORM follow the same idea.

**In this track.** Projections sidestep [lazy loading]({{ site.baseurl }}/jpa/fetch-types/) and the [N+1 problem]({{ site.baseurl }}/jpa/n-plus-one/) entirely, skip [dirty checking]({{ site.baseurl }}/jpa/dirty-checking/), and are the natural return type for [REST controllers]({{ site.baseurl }}/boot/rest-controllers/). They combine well with [pagination]({{ site.baseurl }}/jpa/pagination/) because they contain no collections.

**Where it shows up.** List screens, dashboards, search results, exports and API responses: most read traffic in a typical service.

</details>

## The idea

- **Interface projections** (closed: only getters matching properties) let Spring Data select just those columns. Nested interfaces follow to-one associations.
- **Record projections** in a derived query or `@Query` with a constructor expression; Spring Data 3 also maps derived queries to records by matching component names.
- **Dynamic projections:** `<T> List<T> findByStatus(Status s, Class<T> type)`.
- **Native queries** can map to interface projections by column alias.
- Open projections (`@Value("#{target.first + ' ' + target.last}")`) load the whole entity; avoid them for performance.

## In code

```java
public record OrderSummary(long id, String customerName, BigDecimal total, Status status) { }

public interface OrderRepository extends JpaRepository<Order, Long> {

    @Query("""
        select new com.acme.shop.OrderSummary(o.id, c.name, o.total, o.status)
        from Order o join o.customer c
        where o.status = :status
        """)
    Page<OrderSummary> summaries(Status status, Pageable pageable);

    interface CustomerEmail { String getName(); String getEmail(); }
    List<CustomerEmail> findByTier(Tier tier);           // selects only name and email

    <T> Optional<T> findById(long id, Class<T> type);    // caller picks the shape
}
```

## Pitfalls & production gotchas

- **Projections are not managed.** Changing one does nothing; load the entity to update.
- **Fully qualified class names** in JPQL constructor expressions break on package moves; keep projections near the repository.
- **Interface projections with nested collections** fall back to loading entities.
- **One projection per screen can sprawl.** Share projections where screens genuinely need the same data, but don't force one "DTO for everything".

## Interview angle

> **Why use projections instead of entities for reads?** Fewer columns, no persistence-context overhead, no lazy loading surprises, no accidental updates.
>
> **Interface vs class projections?** Interfaces are proxies Spring Data creates (and can be nested); classes and records are plain objects built by constructor.
>
> **How do projections relate to CQRS?** They are the lightweight version: separate read shapes from the write model, without separate databases.

## My notes

<p class="empty">Nothing here yet.</p>

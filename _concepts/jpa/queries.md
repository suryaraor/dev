---
layout: concept
track: jpa
n: 10
slug: queries
title: "JPQL, Native SQL & Specifications"
gist: "Query entities with JPQL, drop to SQL when you need the database's power, and build dynamic filters with Specifications."
layers: [repository, db]
permalink: /jpa/queries/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Derived method names only go so far. For real queries, JPA gives you **JPQL**, a SQL-like language that talks about entities and fields instead of tables and columns. When you need a database-specific feature, such as a window function, a CTE or JSON operators, you can run **native SQL** directly.

And when the query itself depends on user input, like a search screen with ten optional filters, you need to build it at runtime. That's what the **Criteria API** and Spring Data **Specifications** are for, so you don't concatenate strings.

**Words you'll meet below**

- **JPQL**: Jakarta Persistence Query Language, SQL-like but over entities (`select o from Order o`).
- **HQL**: Hibernate's superset of JPQL; Hibernate 6 added much of modern SQL to it.
- **Native query**: plain SQL run through JPA, with `nativeQuery = true`.
- **Criteria API**: a typed Java API for building queries.
- **Specification**: Spring Data's composable wrapper around a Criteria predicate.
- **Bind parameter**: a `:name` or `?1` placeholder filled with a value, never string concatenation.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Every data layer has to balance an abstract query language (portable, mapped to objects) against raw SQL (powerful, database-specific). jOOQ and QueryDSL take the typed-builder approach further. Whatever you use, parameter binding is how you prevent SQL injection, still one of the OWASP Top 10.

**In this track.** It extends [Spring Data repositories]({{ site.baseurl }}/jpa/spring-data-repos/). Queries return entities (managed by the [persistence context]({{ site.baseurl }}/jpa/persistence-context/)) or [projections]({{ site.baseurl }}/jpa/projections/). Join semantics are ordinary SQL [joins](https://suryarao.in/msds/pds/joins/), and fetch joins come from [fetch strategies]({{ site.baseurl }}/jpa/fetch-strategies/).

**Where it shows up.** Search screens, admin filters, reports, and the occasional raw SQL query that outperforms the ORM by a factor of 100.

</details>

## The idea

- **JPQL** is validated at startup when it's in `@Query`, so typos fail fast. Hibernate 6 supports CTEs, window functions, set operations and many SQL functions in HQL.
- **Native SQL** for database features (PostgreSQL `jsonb`, full-text search, `ON CONFLICT`). It returns entities, tuples or interface projections, but skips the startup validation.
- **Specifications** compose with `and`/`or`; each optional filter is one small method.
- **Always bind parameters.** String-built JPQL is injectable just like SQL.

## In code

```java
public interface OrderRepository extends JpaRepository<Order, Long>, JpaSpecificationExecutor<Order> {

    @Query("""
        select c.name as customer, sum(o.total) as revenue
        from Order o join o.customer c
        where o.createdAt >= :since
        group by c.name
        order by revenue desc
        """)
    List<RevenueRow> revenueSince(Instant since);

    @Query(value = """
        select * from orders
        where attributes ->> 'channel' = :channel
        """, nativeQuery = true)
    List<Order> byChannel(String channel);            // PostgreSQL jsonb operator
}

public final class OrderSpecs {
    public static Specification<Order> hasStatus(Status s) {
        return (root, q, cb) -> s == null ? null : cb.equal(root.get("status"), s);
    }
    public static Specification<Order> placedAfter(Instant t) {
        return (root, q, cb) -> t == null ? null : cb.greaterThanOrEqualTo(root.get("createdAt"), t);
    }
}

// null predicates are ignored, so optional filters compose cleanly
Page<Order> page = orders.findAll(
        Specification.where(hasStatus(filter.status())).and(placedAfter(filter.since())), pageable);
```

## Pitfalls & production gotchas

- **String concatenation.** `"... where name = '" + name + "'"` is SQL injection, in JPQL as much as SQL.
- **Native queries and the persistence context.** A native `UPDATE` bypasses it; clear or refresh afterwards. Native queries also force Hibernate to flush first.
- **`like '%term%'`** can't use a normal B-tree index; use full-text search or a trigram index for "contains" searches.
- **String attribute names** in Criteria (`root.get("createdAt")`) break silently on renames; the JPA static metamodel (`Order_.createdAt`) makes them compile-time checked.
- **Functions in `where`** (`lower(email) = ?`) need a matching expression index.

## Interview angle

> **JPQL vs SQL?** JPQL queries entities and their fields and is portable; SQL queries tables and can use every database feature.
>
> **How do you build a search with many optional filters?** Specifications or the Criteria API (or QueryDSL / jOOQ), never string concatenation.
>
> **How does JPA protect against SQL injection?** Bind parameters; values are sent separately from the query text.

## My notes

<p class="empty">Nothing here yet.</p>

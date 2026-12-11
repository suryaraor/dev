---
layout: concept
track: jpa
n: 1
slug: orm-basics
title: "ORM, JPA, Hibernate & Spring Data"
gist: "Three layers that turn rows into objects: a standard (JPA), an implementation (Hibernate) and a convenience layer (Spring Data)."
layers: [repository, db]
permalink: /jpa/orm-basics/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Java thinks in objects: an `Order` holding a list of `OrderLine`s and a reference to a `Customer`. A relational database thinks in tables, rows and foreign keys. Translating between the two by hand means writing SQL and copying columns into fields, over and over.

An **ORM** (object-relational mapper) does that translation for you. In Java there are three names you'll hear together: **JPA** is the standard API (a set of interfaces and annotations), **Hibernate** is the library that actually implements it, and **Spring Data JPA** sits on top, generating repository classes so you write even less code.

**Words you'll meet below**

- **ORM**: object-relational mapping, software that maps classes to tables.
- **JPA / Jakarta Persistence**: the standard Java API for ORM (package `jakarta.persistence`).
- **Hibernate**: the most widely used JPA implementation, and Spring Boot's default.
- **Entity**: a class mapped to a table, marked `@Entity`.
- **`EntityManager`**: the JPA interface for loading, saving and querying entities.
- **Object-relational impedance mismatch**: the ways objects and tables don't fit neatly (inheritance, identity, navigation, granularity).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** ORMs exist in every ecosystem: Entity Framework in .NET, ActiveRecord in Rails, Django ORM, SQLAlchemy, Prisma. They trade some control over SQL for productivity. The alternatives on the JVM are lower-level: plain JDBC, Spring's `JdbcClient`, jOOQ (typed SQL) and MyBatis (SQL in mappers). Many teams use JPA for writes and simple reads, and SQL for reporting.

**In this track.** This page sets out the layers. The rest of the track goes from [entity mapping]({{ site.baseurl }}/jpa/entity-mapping/) and the [persistence context]({{ site.baseurl }}/jpa/persistence-context/), through [associations]({{ site.baseurl }}/jpa/relationships/) and [fetching]({{ site.baseurl }}/jpa/fetch-types/), to queries, [transactions]({{ site.baseurl }}/jpa/tx-propagation/) and [locking]({{ site.baseurl }}/jpa/optimistic-locking/). The tables underneath are the same ones you'd [join](https://suryarao.in/msds/pds/joins/) by hand in SQL.

**Where it shows up.** Almost every enterprise Java service. Most JPA performance problems come from forgetting that SQL still runs underneath, which is why `spring.jpa.show-sql` (or better, a SQL logger) is the first thing to switch on.

</details>

## The idea

The stack, top to bottom:

1. **Your repository interface** (Spring Data) declares methods.
2. **Spring Data JPA** generates the implementation at runtime and calls the `EntityManager`.
3. **JPA** defines the `EntityManager` API, the annotations and JPQL.
4. **Hibernate** implements it: tracks entities, generates SQL, manages caches.
5. **JDBC** and the driver send SQL to the database, through a connection pool (HikariCP).

The mismatch JPA has to bridge:

- **Identity:** `a == b` vs `a.equals(b)` vs same primary key.
- **Associations:** object references vs foreign keys; navigation vs joins.
- **Inheritance:** classes inherit; tables don't (see [inheritance mapping]({{ site.baseurl }}/jpa/inheritance/)).
- **Granularity:** one table may map to several classes (embeddables), or one class to several tables.

## In code

```java
@Entity
@Table(name = "orders")
public class Order {
    @Id @GeneratedValue(strategy = GenerationType.SEQUENCE)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    private Customer customer;

    @Enumerated(EnumType.STRING)
    private Status status;
    // getters, domain methods
}

public interface OrderRepository extends JpaRepository<Order, Long> {
    List<Order> findByStatus(Status status);       // Spring Data writes the query
}
```

See the SQL it actually runs:

```yaml
logging:
  level:
    org.hibernate.SQL: debug
    org.hibernate.orm.jdbc.bind: trace      # bound parameter values (Hibernate 6)
```

## Pitfalls & production gotchas

- **Forgetting the SQL.** A loop over entities that touches an association can fire hundreds of queries (see [N+1]({{ site.baseurl }}/jpa/n-plus-one/)). Always look at the SQL log in development.
- **Using JPA for everything.** Bulk updates, reports and complex analytics are often clearer and faster as plain SQL.
- **`javax` vs `jakarta`.** Spring Boot 3 and Hibernate 6 use `jakarta.persistence`; old tutorials use `javax.persistence`.
- **Hibernate-specific features** (like `@BatchSize` or `@Formula`) are fine to use; just know they aren't portable JPA.

## Interview angle

> **What's the difference between JPA and Hibernate?** JPA is the specification; Hibernate is an implementation of it (with extra features).
>
> **What does Spring Data JPA add?** Repository interfaces with generated implementations, derived queries, paging and auditing, on top of JPA.
>
> **When would you not use JPA?** Heavy reporting, bulk processing, or when you need precise control over SQL: use JDBC, `JdbcClient` or jOOQ.

## My notes

<p class="empty">Nothing here yet.</p>

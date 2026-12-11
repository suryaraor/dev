---
layout: track
slug: jpa
title: "Data Access with JPA, Hibernate & Spring Data"
permalink: /jpa/
---

## Why this track

JPA makes the database look like a collection of Java objects, which is wonderfully productive right up to the point where a page fires 400 queries or a batch job runs out of memory. Almost every JPA problem comes from the same root: forgetting that SQL still runs underneath, and when. This track follows an entity from mapping to persistence context, through associations and fetching (where N+1 lives), to queries, transactions, locking, bulk work and schema migrations.

### At a glance

| | |
|---|---|
| Versions | Hibernate 6.6, Spring Data JPA 3.4, PostgreSQL 16, Flyway 10 |
| Prerequisites | SQL (joins, indexes, transactions) and the [Spring Boot](../boot/) track, especially [`@Transactional`](../boot/transactional/) |
| First thing to do in any JPA project | Turn on SQL logging and read what it prints |

### Track map

**1 · Mapping & the persistence context**: [ORM, JPA, Hibernate & Spring Data](orm-basics/) · [Entity mapping & ids](entity-mapping/) · [The persistence context](persistence-context/) · [Dirty checking & flushing](dirty-checking/)

**2 · Associations & fetching** (where performance is won or lost): [Associations & owning sides](relationships/) · [Lazy vs eager](fetch-types/) · [The N+1 problem](n-plus-one/) · [Fetch joins, graphs & batch fetching](fetch-strategies/)

**3 · Querying**: [Spring Data repositories](spring-data-repos/) · [JPQL, native SQL & Specifications](queries/) · [DTO projections](projections/) · [Pagination](pagination/)

**4 · Concurrency**: [Propagation & isolation](tx-propagation/) · [Optimistic locking](optimistic-locking/) · [Pessimistic locking](pessimistic-locking/)

**5 · Modelling & operations**: [Cascades & orphan removal](cascading-orphans/) · [Inheritance mapping](inheritance/) · [Second-level cache](second-level-cache/) · [Batching & bulk operations](batching/) · [Schema migrations with Flyway](schema-migrations/)

## My notes

<p class="empty">Nothing here yet.</p>

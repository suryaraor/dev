---
layout: concept
track: jpa
n: 19
slug: batching
title: "Batch Inserts, Updates & Bulk Operations"
gist: "Group many statements into JDBC batches, flush and clear in chunks, or skip entities entirely for bulk work."
layers: [repository, db]
permalink: /jpa/batching/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Saving 100,000 rows one `INSERT` at a time means 100,000 round trips to the database. Even at a millisecond each, that's minutes of waiting, and Hibernate keeps every saved entity in memory until the transaction ends.

**JDBC batching** sends many statements in one round trip. Combined with flushing and clearing the persistence context every few hundred rows, it turns a slow, memory-hungry import into a fast, steady one. For truly bulk changes, a single SQL `UPDATE` or `COPY` is better still: no entities at all.

**Words you'll meet below**

- **JDBC batch**: several parameterized statements sent to the database together.
- **`hibernate.jdbc.batch_size`**: how many statements Hibernate groups per batch.
- **`order_inserts` / `order_updates`**: let Hibernate reorder statements so same-table ones batch together.
- **Flush and clear**: write pending changes, then empty the persistence context to free memory.
- **`StatelessSession`**: a Hibernate session without a persistence context, for streaming bulk work.
- **`reWriteBatchedInserts`**: a PostgreSQL driver option that turns a batch into multi-row `INSERT`s.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Batch processing is its own discipline: Spring Batch, ETL tools and data pipelines all exist because row-at-a-time processing doesn't scale. The constant per round trip dominates, so grouping work is the universal fix, the same reason databases have `COPY` and bulk-load utilities.

**In this track.** Batching depends on the [id strategy]({{ site.baseurl }}/jpa/entity-mapping/) (`IDENTITY` disables insert batching), on [write-behind flushing]({{ site.baseurl }}/jpa/dirty-checking/), and on keeping the [persistence context]({{ site.baseurl }}/jpa/persistence-context/) small. [Cascades]({{ site.baseurl }}/jpa/cascading-orphans/) and [optimistic locking]({{ site.baseurl }}/jpa/optimistic-locking/) still apply to batched entities.

**Where it shows up.** Imports, nightly jobs, data migrations, event ingestion, and the job that took six hours until someone set `batch_size`.

</details>

## The idea

- Set `hibernate.jdbc.batch_size` (20 to 100), and `order_inserts` / `order_updates`.
- Use `SEQUENCE` ids with a pooled optimizer; `IDENTITY` ids can't be batched for inserts.
- **Flush and clear** every `batch_size` entities so memory stays flat.
- `saveAll()` alone doesn't batch unless the settings are on, and it doesn't clear.
- For updates and deletes that don't need entity logic, use one `@Modifying` JPQL or SQL statement.
- For very large loads, a `StatelessSession`, JDBC batch with `JdbcClient`/`JdbcTemplate`, or PostgreSQL `COPY`.

## In code

```yaml
spring:
  datasource:
    url: jdbc:postgresql://db:5432/shop?reWriteBatchedInserts=true
  jpa:
    properties:
      hibernate:
        jdbc.batch_size: 50
        order_inserts: true
        order_updates: true
```

```java
@Transactional
public void importProducts(Stream<ProductRow> rows) {
    int i = 0;
    for (Iterator<ProductRow> it = rows.iterator(); it.hasNext(); ) {
        em.persist(Product.from(it.next()));
        if (++i % 50 == 0) {
            em.flush();          // send this batch
            em.clear();          // forget the managed entities: memory stays flat
        }
    }
}

// no entities needed: one statement
@Modifying
@Query("update Product p set p.price = p.price * :factor where p.category.id = :categoryId")
int reprice(long categoryId, BigDecimal factor);
```

## Pitfalls & production gotchas

- **`IDENTITY` ids** silently disable insert batching.
- **Never clearing.** The persistence context grows until the job slows to a crawl or runs out of heap.
- **After `clear()`**, previously loaded entities are detached; reload any you still need (such as a shared `Category`), or use `getReferenceById`.
- **One huge transaction** for millions of rows holds locks and bloats the database's undo or WAL. Commit in chunks, and make the job restartable (Spring Batch does this).
- **Bulk JPQL** bypasses callbacks, cascades, `@Version` and the second-level cache.

## Interview angle

> **How do you insert a million rows efficiently with JPA?** Sequence ids, `batch_size` with ordered inserts, flush and clear every batch, chunked commits; or bypass JPA with JDBC batching or `COPY`.
>
> **Why doesn't `IDENTITY` work with batching?** Hibernate must execute each insert immediately to learn the generated id.
>
> **When would you use a `StatelessSession`?** Streaming bulk reads or writes where you don't need dirty checking, caching or cascades.

## My notes

<p class="empty">Nothing here yet.</p>

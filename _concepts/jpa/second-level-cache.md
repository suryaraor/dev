---
layout: concept
track: jpa
n: 18
slug: second-level-cache
title: "Second-Level & Query Cache"
gist: "A cache shared across transactions that serves entities by id without hitting the database; powerful for reference data, risky elsewhere."
layers: [repository]
permalink: /jpa/second-level-cache/
---

<div class="intro" markdown="1">

**New to this? Start here.**

The [persistence context]({{ site.baseurl }}/jpa/persistence-context/) already caches entities, but only within one transaction. The next request starts empty and goes back to the database.

Hibernate's **second-level cache** lives longer: it's shared by all transactions in the application, so a `Country` or `ProductCategory` loaded once can be served from memory for every later request. The **query cache** goes further and remembers the ids returned by specific queries. Both can make reads very fast, and both can serve stale data if anything else changes the database.

**Words you'll meet below**

- **First-level cache**: the per-transaction persistence context; always on.
- **Second-level (L2) cache**: a per-application cache of entity data keyed by id; off by default.
- **Query cache**: caches the id list a query returned, keyed by query and parameters.
- **Cache concurrency strategy**: `READ_ONLY`, `NONSTRICT_READ_WRITE`, `READ_WRITE` or `TRANSACTIONAL`.
- **JCache provider**: the cache implementation underneath, such as Ehcache, Caffeine (via JCache) or Infinispan.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Caches sit at every layer of a system, and each layer trades freshness for speed. The second-level cache is the ORM's layer: closest to the data, invisible to callers, and only aware of changes made through Hibernate. It's built on the same [hash-table](https://suryarao.in/msds/ds/hash-tables/) idea as every other cache.

**In this track.** It sits between the [persistence context]({{ site.baseurl }}/jpa/persistence-context/) and the database. Compare it with Spring's service-level [cache abstraction]({{ site.baseurl }}/boot/caching/), which caches method results rather than entities. Bulk [JPQL updates]({{ site.baseurl }}/jpa/spring-data-repos/) and native SQL invalidate it coarsely.

**Where it shows up.** Reference and lookup data (countries, currencies, categories, configuration rows). For frequently changing or user-specific data, a well-indexed query is usually the better answer.

</details>

## The idea

- Enable with a JCache provider and `hibernate.cache.use_second_level_cache=true`; mark each cacheable entity with `@Cache` (and `@Cacheable`).
- It caches **entity state by id**: `find()`, `getReferenceById` and to-one associations benefit; a JPQL query does not, unless the query cache is also on.
- Collections need their own `@Cache` on the association.
- Concurrency: `READ_ONLY` for data that never changes (fastest), `READ_WRITE` for data that changes occasionally (uses soft locks).
- Changes made **outside** Hibernate (another service, a SQL script, a native update) aren't seen until entries expire.
- In a cluster, each node has its own local cache unless the provider is distributed or invalidation is replicated.

## In code

```java
@Entity
@Cacheable
@org.hibernate.annotations.Cache(usage = CacheConcurrencyStrategy.READ_ONLY, region = "countries")
public class Country {
    @Id private String code;          // "US"
    private String name;
}
```

```yaml
spring:
  jpa:
    properties:
      hibernate:
        cache:
          use_second_level_cache: true
          region.factory_class: jcache
        javax.cache:
          provider: org.ehcache.jsr107.EhcacheCachingProvider
          uri: classpath:ehcache.xml          # sizes and TTL per region
        generate_statistics: true             # check the hit ratio before trusting it
```

## Pitfalls & production gotchas

- **Caching everything.** Frequently updated entities thrash the cache and add locking overhead for no gain.
- **Stale data in a cluster.** Node A updates a row; node B keeps serving the old version from its local cache until expiry.
- **The query cache** is invalidated whenever *any* row in a queried table changes, so on busy tables it mostly adds overhead.
- **External writers** (batch SQL, other services) bypass invalidation entirely.
- **Measure.** Use Hibernate statistics to confirm hit ratios; a cache with a 5% hit rate is pure cost.

## Interview angle

> **First-level vs second-level cache?** First-level is per persistence context and always on; second-level is shared across transactions, optional and configured per entity.
>
> **What does the query cache store?** The ids returned by a query; the entities themselves come from the second-level cache.
>
> **When is the second-level cache a bad idea?** For frequently written data, data changed outside Hibernate, or clustered apps without distributed invalidation.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: boot
n: 16
slug: caching
title: "The Cache Abstraction"
gist: "Annotate a method and Spring returns the stored result for repeated arguments instead of running it again."
layers: [service]
permalink: /boot/caching/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Some method calls are slow and keep returning the same answer: today's exchange rates, a product catalogue, a user's permissions. Calling the database or a remote API every time wastes time and money.

Spring's **cache abstraction** lets you mark such a method with `@Cacheable`. The first call runs normally and stores the result under a key made from the arguments. Later calls with the same arguments get the stored result immediately. Other annotations remove or refresh entries when the data changes.

**Words you'll meet below**

- **Cache hit / miss**: the value was found in the cache / had to be computed.
- **Cache key**: what identifies a stored result, by default built from the method arguments.
- **Eviction**: removing entries, because the data changed or the cache is full.
- **TTL**: time to live, how long an entry stays valid.
- **Cache provider**: the actual store behind the abstraction: Caffeine (in memory) or Redis (shared).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** "There are only two hard things in computer science: cache invalidation and naming things." Caching appears at every layer: CPU caches, the browser, CDNs, the database buffer pool, and application caches like this one. Underneath, most caches are [hash tables](https://suryarao.in/msds/ds/hash-tables/) with an eviction policy such as LRU.

**In this track.** `@Cacheable` is an [AOP proxy]({{ site.baseurl }}/boot/aop-proxies/), so self-invocation skips the cache. It sits in the service layer above the [repositories]({{ site.baseurl }}/jpa/spring-data-repos/); Hibernate has its own lower-level [second-level cache]({{ site.baseurl }}/jpa/second-level-cache/). The provider is picked by [auto-configuration]({{ site.baseurl }}/boot/auto-configuration/).

**Where it shows up.** Reference data, permission lookups, expensive aggregations and rate-limited partner APIs. Also the source of "why does production show stale data?" tickets.

</details>

## The idea

- `@EnableCaching`, plus a provider. Boot picks one from the classpath (Caffeine, Redis, JCache...) or uses a simple `ConcurrentHashMap`.
- `@Cacheable("rates")`: return the cached value or run the method and store it.
- `@CachePut`: always run and update the cache.
- `@CacheEvict`: remove an entry (or `allEntries = true`).
- Keys use SpEL: `key = "#customer.id"`; conditions: `unless = "#result == null"`.
- **Local** caches (Caffeine) are fastest but each instance has its own copy; **distributed** caches (Redis) are shared but add a network hop.

## In code

```java
@Service
class PriceService {
    @Cacheable(cacheNames = "prices", key = "#sku", unless = "#result == null")
    public Price price(String sku) { return catalogClient.lookup(sku); }   // slow remote call

    @CacheEvict(cacheNames = "prices", key = "#sku")
    public void priceChanged(String sku) { }
}
```

```yaml
spring:
  cache:
    type: caffeine
    cache-names: prices
    caffeine:
      spec: maximumSize=10000,expireAfterWrite=10m
```

## Pitfalls & production gotchas

- **No TTL.** The default simple cache never expires and never evicts, which is a memory leak with extra steps. Always configure size and TTL.
- **Stale data across instances.** Evicting in one pod's Caffeine cache leaves the others stale. Use short TTLs, Redis, or broadcast invalidation.
- **Caching mutable objects** in a local cache: a caller that modifies the returned object modifies the cached copy. Cache immutable records.
- **Cache stampede.** When a hot entry expires, many requests recompute it at once. Caffeine's `refreshAfterWrite` or `@Cacheable(sync = true)` helps.
- **Caching per-user data under a global key** leaks one user's data to another. Include the user or tenant in the key.

## Interview angle

> **`@Cacheable` vs `@CachePut`?** `@Cacheable` skips the method on a hit; `@CachePut` always runs it and stores the result.
>
> **Local or distributed cache?** Local for small, read-heavy, tolerant-of-staleness data; distributed when instances must agree or the data is large.
>
> **How do you keep a cache consistent with the database?** Evict on write, use a TTL, and accept bounded staleness; true consistency needs the database itself.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: sd
n: 5
slug: caching-strategies
title: "Caching Strategies at Scale"
gist: "Cache-aside, read-through and write-through patterns, TTLs and invalidation, and protecting the database from stampedes and hot keys."
layers: [service, db]
permalink: /sd/caching-strategies/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Caching is the most effective scaling tool: serve repeated reads from memory instead of recomputing or re-querying. It's also a source of subtle bugs: stale data, inconsistent views, and cache failures that overwhelm the database they were protecting.

Caches live at many levels: the browser and CDN (HTTP caching), the application (in-process caches like Caffeine), and shared caches (Redis). The common pattern for application data is **cache-aside**: read from the cache, on a miss load from the database and populate the cache with a **TTL**. The hard parts are **invalidation** (when data changes), **stampedes** (many misses at once), and **hot keys** (one key hammered by everyone).

**Words you'll meet below**

- **Cache-aside**: the application reads the cache, loads from the source on miss, and fills the cache.
- **Read-through / write-through / write-behind**: the cache loads / writes synchronously / writes asynchronously to the source.
- **TTL**: time to live before an entry expires.
- **Invalidation**: removing or updating entries when the source changes.
- **Cache stampede**: many simultaneous misses loading the same key.
- **Hot key**: a key receiving a disproportionate share of traffic.
- **Hit ratio**: share of reads served from cache.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Phil Karlton's joke ("two hard things: cache invalidation and naming things") persists because it's true. Large systems (Facebook's memcache paper, for example) describe leases and regional invalidation to keep caches consistent enough.

**In this track.** Caches reduce load in [read scaling]({{ site.baseurl }}/sd/read-scaling/) and [CDN and edge]({{ site.baseurl }}/sd/cdn-edge/) designs, appear in [the URL shortener]({{ site.baseurl }}/sd/design-url-shortener/) and [news feed]({{ site.baseurl }}/sd/design-news-feed/) designs. Spring's cache abstraction is in [caching]({{ site.baseurl }}/boot/caching/); Redis in [Redis]({{ site.baseurl }}/db/redis/); HTTP caching in [HTTP caching]({{ site.baseurl }}/api/http-caching/).

**Where it shows up.** Product catalogues, user profiles, configuration, rendered pages, rate-limit counters, and incidents where the cache went down and took the database with it.

</details>

## The idea

- **Cache what's read often and changes rarely**; measure hit ratio.
- **TTL on everything** as a safety net, plus explicit invalidation on writes where staleness matters.
- **Invalidate, don't update**, on writes (delete the key; the next read reloads), to avoid races writing stale values.
- **Two levels**: small in-process cache (very hot, short TTL) plus shared Redis.
- **Stampede protection**: request coalescing (single flight), early refresh before expiry, jittered TTLs.
- **Hot keys**: local caching, key replication, or splitting the key.
- **Plan for cache failure**: the database must survive a cold cache, or you need rate limiting and gradual warm-up.

## In code

```java
@Service
class ProductCatalog {
    private final Cache<String, ProductView> local = Caffeine.newBuilder()
        .maximumSize(10_000).expireAfterWrite(Duration.ofSeconds(30)).build();
    private final RedisTemplate<String, ProductView> redis;
    private final ProductRepository repo;

    ProductView get(String sku) {
        return local.get(sku, k -> {                                   // single flight per key within this instance
            ProductView v = redis.opsForValue().get("product:" + k);
            if (v == null) {
                v = repo.findView(k).orElseThrow();
                Duration ttl = Duration.ofMinutes(10).plusSeconds(ThreadLocalRandom.current().nextInt(60));   // jitter
                redis.opsForValue().set("product:" + k, v, ttl);
            }
            return v;
        });
    }

    @TransactionalEventListener
    void onProductChanged(ProductChanged e) {                          // after commit: invalidate
        redis.delete("product:" + e.sku());
        local.invalidate(e.sku());                                     // other instances expire within 30 s
    }
}
```

## Pitfalls & production gotchas

- **Invalidating before the transaction commits**, so a concurrent read re-caches old data.
- **No TTL**, keeping wrong data forever after a missed invalidation.
- **Synchronised expiry** causing periodic stampedes.
- **Caching per-user data under shared keys**, leaking it.
- **Treating the cache as a database** (data lost on eviction or restart).

## Interview angle

> **Explain cache-aside.** The app checks the cache; on a miss it loads from the database and stores the result with a TTL; on writes it invalidates the key.
>
> **How do you prevent a cache stampede?** Coalesce concurrent loads for the same key, refresh early, and add jitter to TTLs.
>
> **What happens when the cache fails?** All reads hit the database; design for it with capacity headroom, local caches, rate limiting and gradual warm-up.

## My notes

<p class="empty">Nothing here yet.</p>

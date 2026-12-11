---
layout: concept
track: db
n: 18
slug: redis
title: "Redis: Caching, Counters, Locks & Queues"
gist: "An in-memory data-structure server for sub-millisecond caching, rate limits, sessions and leaderboards, with persistence and expiry trade-offs."
layers: [service, db]
permalink: /db/redis/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**Redis** is an in-memory key-value store whose values aren't just strings but data structures: hashes, lists, sets, sorted sets, streams. Because everything lives in memory and operations are atomic, it answers in well under a millisecond and handles hundreds of thousands of operations per second on modest hardware.

That makes it the standard companion to a relational database: a **cache** in front of slow queries, a store for **sessions**, **rate-limit counters**, **leaderboards** with sorted sets, simple **queues** and **distributed locks**. It's not a replacement for your system of record: memory is limited, and persistence is a trade-off.

**Words you'll meet below**

- **Key-value store**: data addressed by key.
- **TTL**: time-to-live, automatic expiry of a key.
- **Eviction policy**: what Redis drops when memory is full (`allkeys-lru`, `volatile-ttl`, ...).
- **Sorted set**: members ordered by score, ideal for rankings and time windows.
- **Stream**: an append-only log with consumer groups.
- **RDB / AOF**: snapshot persistence / append-only file persistence.
- **Redis Cluster / Sentinel**: sharding / high availability.
- **Valkey**: the open-source fork of Redis maintained by the Linux Foundation.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Redis popularised the in-memory data-structure server. After its 2024 licence change, Valkey was forked and is offered by AWS, Google and others; Redis 8 returned to an open-source licence (AGPL) in 2025. Memcached is the simpler, cache-only alternative.

**In this track.** Redis sits beside [PostgreSQL]({{ site.baseurl }}/db/postgres-features/), often as a [cache]({{ site.baseurl }}/boot/caching/), session store ([sessions vs tokens]({{ site.baseurl }}/sec/sessions-vs-tokens/)) or [rate limiter]({{ site.baseurl }}/api/rate-limiting/). It's one of several [NoSQL]({{ site.baseurl }}/db/nosql/) models.

**Where it shows up.** Spring Data Redis, Spring Session, Spring Cache with `RedisCacheManager`, Bucket4j and Resilience4j backends, ShedLock, and Redisson for locks.

</details>

## The idea

- **Cache-aside**: read from Redis; on a miss, load from the database and store with a TTL. Always set a TTL; add jitter to avoid many keys expiring at once.
- **Invalidate on write** (delete the key after the database commit) or accept staleness up to the TTL.
- **Atomic counters** (`INCR` + `EXPIRE`) for rate limits and quotas; **Lua scripts** for multi-step atomic logic.
- **Sorted sets** for leaderboards and sliding windows (`ZADD`, `ZRANGE`, `ZREMRANGEBYSCORE`).
- **Distributed locks** (`SET key value NX PX 30000`) are fine for efficiency (avoid duplicate work); for correctness-critical mutual exclusion, prefer database locks or fencing tokens.
- **Memory:** set `maxmemory` and an eviction policy; a cache should evict, a session store shouldn't.
- **Persistence:** RDB, AOF or none, depending on whether losing data on restart is acceptable.

## In code

```java
@Configuration
@EnableCaching
class CacheConfig {
    @Bean
    RedisCacheManagerBuilderCustomizer caches() {
        return b -> b
            .withCacheConfiguration("products", RedisCacheConfiguration.defaultCacheConfig().entryTtl(Duration.ofMinutes(10)))
            .withCacheConfiguration("rates", RedisCacheConfiguration.defaultCacheConfig().entryTtl(Duration.ofSeconds(60)));
    }
}

@Cacheable(cacheNames = "products", key = "#sku")
public ProductView product(String sku) { return ProductView.from(repo.findBySku(sku).orElseThrow()); }

@CacheEvict(cacheNames = "products", key = "#sku")
@Transactional
public void updatePrice(String sku, BigDecimal price) { repo.updatePrice(sku, price); }

// leaderboard with a sorted set
redis.opsForZSet().incrementScore("leaderboard:2026-12", playerId, points);
Set<ZSetOperations.TypedTuple<String>> top = redis.opsForZSet().reverseRangeWithScores("leaderboard:2026-12", 0, 9);
```

```text
> SET lock:report:2026-12-10 worker-3 NX PX 30000
OK
> INCR rl:api-key-42:202612101530
(integer) 17
> EXPIRE rl:api-key-42:202612101530 60
```

## Pitfalls & production gotchas

- **No TTLs**, so the cache grows until eviction starts dropping hot keys or Redis runs out of memory.
- **Cache stampede**: a hot key expires and hundreds of requests hit the database at once; use jittered TTLs, early refresh or request coalescing.
- **Big keys** (huge hashes or lists) and **`KEYS *`** block the single-threaded command loop; use `SCAN`.
- **Stale data after rollback**: evicting before the database commit lets old values be re-cached; evict after commit.
- **Treating Redis as the system of record** without persistence and replication planning.
- **Java serialisation** for cached values, breaking on class changes; use JSON.

## Interview angle

> **What is cache-aside?** The application checks the cache, loads from the database on a miss, and populates the cache with a TTL; writes update the database and invalidate the cache.
>
> **How do you prevent a cache stampede?** Jittered TTLs, refreshing hot keys before expiry, or letting only one request rebuild a key while others wait or use stale data.
>
> **Is a Redis lock safe for correctness?** Not by itself under failures and pauses; use fencing tokens or database-level guarantees when correctness depends on it.

## My notes

<p class="empty">Nothing here yet.</p>

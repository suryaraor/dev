---
layout: concept
track: sd
n: 11
slug: id-generation
title: "Generating Unique IDs at Scale"
gist: "Database sequences, UUIDv7, Snowflake-style ids and short codes: choose by ordering, size, coordination and whether ids are exposed to users."
layers: [service, db]
permalink: /sd/id-generation/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Every order, message and event needs an identifier. In one database, an auto-incrementing sequence is simple and compact. Across many services, shards or regions, or when ids must be created before reaching the database (in a mobile app, in an event), you need ids that are unique **without coordination**.

The common options trade off differently. **UUIDv4** is random and coordination-free but large and index-unfriendly. **UUIDv7** keeps the 128-bit format but starts with a timestamp, so new ids sort roughly by time and index well. **Snowflake-style** 64-bit ids combine a timestamp, a machine id and a sequence. Separately, user-visible identifiers (order numbers, short links) have their own needs: short, unguessable, readable.

**Words you'll meet below**

- **Sequence / identity column**: database-generated incrementing numbers.
- **UUIDv4 / UUIDv7**: random / time-ordered 128-bit identifiers.
- **Snowflake id**: 64-bit id of timestamp, worker id and sequence.
- **K-sortable**: ids that sort approximately by creation time.
- **Index locality**: new ids landing near each other in a B-tree.
- **Enumeration attack**: guessing other records' ids from sequential ones.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Twitter's Snowflake (2010) popularised 64-bit time-ordered ids; RFC 9562 (2024) standardised UUIDv7. PostgreSQL 18 added a built-in `uuidv7()` function.

**In this track.** Ids matter for [sharding]({{ site.baseurl }}/sd/sharding/), [the URL shortener]({{ site.baseurl }}/sd/design-url-shortener/) and [chat]({{ site.baseurl }}/sd/design-chat/) designs. JPA id strategies are in [entity mapping]({{ site.baseurl }}/jpa/entity-mapping/); exposing ids safely relates to [authorization]({{ site.baseurl }}/sec/authorization/).

**Where it shows up.** Primary key choices, public order numbers, event ids, short links, and index bloat on large tables with random UUIDs.

</details>

## The idea

| Option | Size | Ordering | Coordination | Notes |
|---|---|---|---|---|
| DB sequence | 8 bytes | Strict | Database | Simple, compact; single source; guessable |
| UUIDv4 | 16 bytes | None | None | Random inserts hurt B-tree locality |
| UUIDv7 | 16 bytes | By time (ms) | None | Good default for distributed systems |
| Snowflake-style | 8 bytes | By time | Worker id assignment | Compact; clock skew handling needed |
| Short code (base62) | 6–10 chars | None | Depends | For URLs and human-facing references |

Guidance:

- **Internal primary keys**: sequences in a single database, UUIDv7 when ids are generated in many places.
- **Public identifiers**: don't expose sequential ids if enumeration matters; use UUIDs or random codes, and always check authorization anyway.
- **Human-facing references** (order numbers): short, unambiguous alphabets, maybe with a check digit.

## In code

```java
// UUIDv7: 48-bit Unix ms timestamp + version + random bits
static UUID uuidV7() {
    long ms = System.currentTimeMillis();
    long rand = ThreadLocalRandom.current().nextLong();
    long msb = (ms << 16) | 0x7000L | ((rand >>> 52) & 0x0FFFL);
    long lsb = (rand & 0x3FFFFFFFFFFFFFFFL) | 0x8000000000000000L;
    return new UUID(msb, lsb);
}

// human-friendly order reference: base32 without confusing characters
static String orderReference() {
    final String alphabet = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ";
    var rnd = new SecureRandom(); var sb = new StringBuilder("A-");
    for (int i = 0; i < 8; i++) sb.append(alphabet.charAt(rnd.nextInt(alphabet.length())));
    return sb.toString();                    // e.g. A-7K3QZ9MD; unique constraint + retry on collision
}
```

## Pitfalls & production gotchas

- **Random UUIDv4 primary keys** on huge, write-heavy tables (index fragmentation).
- **Sequential public ids** enabling enumeration and leaking business volume.
- **Clock skew** in timestamp-based generators producing duplicates or ordering issues.
- **Short codes without collision handling**.

## Interview angle

> **Why prefer UUIDv7 over UUIDv4 for primary keys?** Time-ordered values insert near each other in B-tree indexes, improving write performance and locality.
>
> **How does a Snowflake id work?** It packs a timestamp, a worker id and a per-worker sequence into 64 bits, giving unique, roughly time-sorted ids without central coordination.
>
> **Should you expose database sequence ids in URLs?** Preferably not when enumeration or volume leakage matters; and authorization checks are needed regardless.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: jvm
n: 11
slug: memory-leaks
title: "Memory Leaks in Java"
gist: "Objects that are no longer needed but still reachable: growing caches, static collections, listeners, ThreadLocals and class loaders."
layers: [container]
permalink: /jvm/memory-leaks/
---

<div class="intro" markdown="1">

**New to this? Start here.**

"Java has a garbage collector, so it can't leak memory." Unfortunately it can. The GC frees objects that are **unreachable**. If your code keeps a reference to something it no longer needs (in a static map that only grows, a listener never removed, a cache with no limit), the GC must keep it, and memory climbs until the service crashes.

The symptom is recognisable: heap usage after each full GC creeps upward over hours or days, GC runs more and more often, and eventually `OutOfMemoryError`. The fix starts with finding *what* is holding the memory.

**Words you'll meet below**

- **Memory leak**: memory that stays allocated after it's no longer useful.
- **Retention path**: the chain of references from a GC root keeping an object alive.
- **Unbounded cache**: a map used as a cache with no size limit or expiry.
- **Listener leak**: registering callbacks and never unregistering them.
- **`ThreadLocal` leak**: values left on pooled threads after the work finished.
- **Class loader leak**: a reference that keeps a whole application's classes in memory after redeploy.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Leaks in garbage-collected languages are logical, not physical: the program forgot to let go. The same patterns appear in JavaScript (detached DOM nodes, closures) and .NET. Long-running servers turn small leaks into outages, which is why "restart every night" is a common, unhappy workaround.

**In this track.** Leaks defeat [garbage collection]({{ site.baseurl }}/jvm/gc-basics/) by keeping objects reachable; they show up in [GC logs]({{ site.baseurl }}/jvm/gc-tuning/) as a rising floor and end in an [OutOfMemoryError]({{ site.baseurl }}/jvm/oom-errors/). The tool that finds them is the [heap dump]({{ site.baseurl }}/jvm/heap-dumps/). [Weak references]({{ site.baseurl }}/jvm/reference-types/) are occasionally part of the fix.

**Where it shows up.** Hand-rolled caches (see [caching]({{ site.baseurl }}/boot/caching/) for the right way), long persistence contexts in batch jobs (see [batching]({{ site.baseurl }}/jpa/batching/)), MDC and `ThreadLocal` in [filters]({{ site.baseurl }}/boot/filters-interceptors/), and metrics with unbounded tag values.

</details>

## The idea

Common leak sources in Spring services:

1. **Unbounded maps used as caches**, often `static`.
2. **Collections that only grow**: in-memory event logs, "seen ids" sets, de-duplication maps.
3. **`ThreadLocal`s not removed** on pooled threads.
4. **Listeners and callbacks** registered on long-lived objects and never removed.
5. **Huge persistence contexts** in one long transaction.
6. **High-cardinality metrics** (a tag per user id or URL).
7. **Class loader leaks** after redeploys in app servers or DevTools.
8. **Off-heap**: unreleased direct buffers or native resources.

Confirm a leak by looking at heap usage *after* collections over time, not total heap.

## In code

```java
// leak: grows forever
private static final Map<String, Quote> QUOTES = new ConcurrentHashMap<>();
public Quote quote(String key) { return QUOTES.computeIfAbsent(key, this::fetch); }

// fix: bounded and expiring
private final Cache<String, Quote> quotes = Caffeine.newBuilder()
        .maximumSize(50_000).expireAfterWrite(Duration.ofMinutes(15)).recordStats().build();
public Quote quote(String key) { return quotes.get(key, this::fetch); }

// leak: ThreadLocal left on a pooled thread
CURRENT_TENANT.set(tenant);
process();
// fix
try { CURRENT_TENANT.set(tenant); process(); }
finally { CURRENT_TENANT.remove(); }
```

```bash
jcmd <pid> GC.class_histogram | head -20     # quick look: which classes dominate the heap?
```

## Pitfalls & production gotchas

- **Mistaking a big but stable heap for a leak.** If usage after GC is flat, it's sizing, not leaking.
- **Restarting as the fix.** It hides the problem and the next traffic spike crashes the service anyway.
- **Testing too briefly.** Leaks need hours of realistic load to show; run soak tests.
- **Metrics cardinality leaks** grow memory in your app *and* in the metrics backend.

## Interview angle

> **Can Java leak memory?** Yes: objects that are no longer needed but still reachable can't be collected.
>
> **Name common causes.** Unbounded static caches, collections that only grow, unremoved listeners and `ThreadLocal`s, and class-loader leaks.
>
> **How do you confirm and find a leak?** Watch post-GC heap usage trend upward, take heap dumps, and follow the retention path of the largest retained objects.

## My notes

<p class="empty">Nothing here yet.</p>

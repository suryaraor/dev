---
layout: concept
track: conc
n: 7
slug: concurrent-collections
title: "Concurrent Collections"
gist: "ConcurrentHashMap, CopyOnWriteArrayList and blocking queues are safe to share, if you use their atomic operations."
layers: [service]
permalink: /conc/concurrent-collections/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Ordinary `HashMap` and `ArrayList` aren't safe to use from several threads: concurrent writes can corrupt them or lose data. Wrapping them with `Collections.synchronizedMap` works but serialises every access through one lock.

The **concurrent collections** are designed for sharing. `ConcurrentHashMap` allows many threads to read and write at once and offers atomic compound operations like `computeIfAbsent` and `merge`. `CopyOnWriteArrayList` suits lists that are read constantly and rarely changed. **Blocking queues** let threads hand work to each other safely.

**Words you'll meet below**

- **`ConcurrentHashMap`**: a thread-safe hash map with fine-grained locking and lock-free reads.
- **Weakly consistent iterator**: iterates without throwing `ConcurrentModificationException`, may or may not see concurrent changes.
- **`CopyOnWriteArrayList`**: copies the whole array on every write; reads need no locking.
- **`BlockingQueue`**: a queue whose `put` waits when full and `take` waits when empty.
- **`ConcurrentSkipListMap`**: a sorted concurrent map.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Concurrent data structures are a research field of their own; Java's `java.util.concurrent` (Doug Lea) set the standard, and similar structures exist in .NET (`ConcurrentDictionary`) and other runtimes. Underneath they use [atomics]({{ site.baseurl }}/conc/atomics/) and careful locking over the same [hash tables](https://suryarao.in/msds/ds/hash-tables/), [sorted structures](https://suryarao.in/msds/ds/balanced-trees/) and [queues](https://suryarao.in/msds/ds/queues/).

**In this track.** They replace hand-written [locking]({{ site.baseurl }}/conc/locks/) around [collections]({{ site.baseurl }}/java/collections/), prevent the check-then-act [races]({{ site.baseurl }}/conc/race-conditions/), and blocking queues are the core of [producer-consumer]({{ site.baseurl }}/conc/producer-consumer/) designs and [executors]({{ site.baseurl }}/conc/executors/).

**Where it shows up.** In-process caches and registries in singleton beans, listener lists, work queues, and `ConcurrentModificationException` crashes in code that used a plain `HashMap`.

</details>

## The idea

- **`ConcurrentHashMap`:** use `computeIfAbsent`, `compute`, `merge`, `putIfAbsent` for atomic updates. It doesn't allow `null` keys or values. `size()` is an estimate under concurrent updates.
- **`computeIfAbsent` runs the function while holding a bin lock**: keep it fast and never modify the same map inside it.
- **`CopyOnWriteArrayList` / `Set`:** perfect for listener lists and rarely changed config; terrible for frequent writes.
- **Queues:** `ArrayBlockingQueue` (bounded, array), `LinkedBlockingQueue` (optionally bounded), `SynchronousQueue` (direct hand-off), `PriorityBlockingQueue`, `DelayQueue`, `ConcurrentLinkedQueue` (non-blocking).
- **Sorted:** `ConcurrentSkipListMap` and `Set`.

## In code

```java
private final ConcurrentHashMap<String, LongAdder> hitsByPath = new ConcurrentHashMap<>();
void hit(String path) { hitsByPath.computeIfAbsent(path, p -> new LongAdder()).increment(); }

private final ConcurrentHashMap<String, Integer> stock = new ConcurrentHashMap<>();
boolean reserve(String sku, int qty) {
    // atomic per key: returns null (removing the entry) is avoided by returning the old value on failure
    int[] ok = {0};
    stock.computeIfPresent(sku, (k, have) -> {
        if (have < qty) return have;
        ok[0] = 1;
        return have - qty;
    });
    return ok[0] == 1;
}

private final List<OrderListener> listeners = new CopyOnWriteArrayList<>();
void publish(Order o) { listeners.forEach(l -> l.onOrder(o)); }    // safe even if a listener unregisters

BlockingQueue<Job> jobs = new ArrayBlockingQueue<>(1_000);          // bounded: producers slow down when full
```

## Pitfalls & production gotchas

- **Compound actions across calls** (`get` then `put`) are still races; use the atomic methods.
- **Long or blocking work inside `compute*`** stalls other writers to the same bin and can deadlock if it touches the map.
- **Unbounded queues** (`new LinkedBlockingQueue<>()`) turn overload into memory growth and eventually an OOM.
- **Copy-on-write lists with frequent writes** copy the whole array every time.
- **In-memory "shared" state** isn't shared across instances; with several pods each has its own copy.

## Interview angle

> **How is `ConcurrentHashMap` different from `Collections.synchronizedMap`?** It allows concurrent reads and writes with fine-grained locking and lock-free reads, and offers atomic compound operations; the synchronized wrapper uses one lock for everything.
>
> **Why doesn't `ConcurrentHashMap` allow nulls?** A `null` from `get` would be ambiguous (absent or null value) and can't be checked atomically.
>
> **When is `CopyOnWriteArrayList` a good choice?** Many reads, rare writes, small lists, such as listeners.

## My notes

<p class="empty">Nothing here yet.</p>

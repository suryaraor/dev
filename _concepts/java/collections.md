---
layout: concept
track: java
n: 7
slug: collections
title: "Collections & Sequenced Collections"
gist: "Pick List, Set, Map or Deque by access pattern, prefer immutable factories, and know what each implementation costs."
layers: [service]
permalink: /java/collections/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Almost every program keeps groups of things: a list of orders, a set of unique tags, a map from customer id to customer. Java's **Collections Framework** gives you interfaces for each idea (`List`, `Set`, `Map`, `Queue`) and several implementations with different speed and ordering.

Choosing well is mostly about how you'll use the data. Need fast lookups by key? A `HashMap`. Need sorted order? A `TreeMap`. Need to keep insertion order? A `LinkedHashMap`. Java 21 added **sequenced collections**, so every ordered collection finally has `getFirst()`, `getLast()` and `reversed()`.

**Words you'll meet below**

- **`List` / `Set` / `Map` / `Deque`**: ordered with duplicates / unique elements / key to value / double-ended queue.
- **Immutable collection**: `List.of(...)`, `Map.of(...)`, `List.copyOf(...)`; cannot be changed after creation.
- **Unmodifiable view**: `Collections.unmodifiableList(x)`, read-only but reflecting changes to `x`.
- **`SequencedCollection`**: Java 21 interface with `getFirst`, `getLast`, `addFirst`, `reversed` and friends.
- **Load factor**: how full a hash table gets before it resizes.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** These are the classic data structures every language ships: dynamic [arrays](https://suryarao.in/msds/ds/arrays/), [hash tables](https://suryarao.in/msds/ds/hash-tables/), [balanced trees](https://suryarao.in/msds/ds/balanced-trees/), [linked lists](https://suryarao.in/msds/ds/linked-lists/) and [heaps](https://suryarao.in/msds/ds/heaps/). Knowing their [big-O](https://suryarao.in/msds/ds/big-o/) costs is what lets you pick the right one without benchmarking.

**In this track.** Collections are what [streams]({{ site.baseurl }}/java/streams/) process and [collectors]({{ site.baseurl }}/java/collectors/) build. Hash-based ones depend on the [equals/hashCode contract]({{ site.baseurl }}/java/equals-hashcode/); immutable factories support [immutability]({{ site.baseurl }}/java/immutability/). Their type safety comes from [generics]({{ site.baseurl }}/java/generics/).

**Where it shows up.** Everywhere. Common production issues: `ConcurrentModificationException`, `UnsupportedOperationException` from an immutable list, and an `ArrayList.contains` inside a loop turning an import into an O(n²) job.

</details>

## The idea

| Need | Use | Cost |
|---|---|---|
| Indexed list, mostly appends | `ArrayList` | get O(1), add O(1) amortized, insert in the middle O(n) |
| Queue, stack, add or remove at both ends | `ArrayDeque` | O(1) at either end |
| Unique items, fast membership | `HashSet` | O(1) average |
| Unique, insertion order | `LinkedHashSet` | O(1) average |
| Sorted set, ranges | `TreeSet` | O(log n) |
| Key lookup | `HashMap` | O(1) average |
| Key lookup, insertion or access order (LRU) | `LinkedHashMap` | O(1) average |
| Sorted keys, ranges, floor/ceiling | `TreeMap` | O(log n) |
| Priority order | `PriorityQueue` | O(log n) add and poll |
| Shared between threads | `ConcurrentHashMap`, `CopyOnWriteArrayList` | see concurrency |

`LinkedList` is rarely the right choice: `ArrayDeque` or `ArrayList` beat it almost always.

## In code

```java
List<String> tags = List.of("new", "sale");              // immutable; no nulls allowed
List<Order> snapshot = List.copyOf(orders);               // immutable copy
Map<String, Integer> stock = new HashMap<>();
stock.merge("SKU-1", 5, Integer::sum);                    // add 5, creating the entry if needed
stock.computeIfAbsent("SKU-2", k -> 0);

// Java 21 sequenced collections
List<Order> recent = ordersByDate();
Order newest = recent.getLast();                          // instead of get(size() - 1)
for (Order o : recent.reversed()) { /* newest first */ }
LinkedHashMap<String, Integer> lru = new LinkedHashMap<>(16, 0.75f, true) {
    protected boolean removeEldestEntry(Map.Entry<String, Integer> e) { return size() > 1000; }
};
lru.firstEntry();                                         // sequenced map

// removing while iterating, safely
orders.removeIf(o -> o.status() == Status.CANCELLED);
```

## Pitfalls & production gotchas

- **`ConcurrentModificationException`** from removing inside a for-each loop. Use `removeIf` or an `Iterator`.
- **`List.of` and `Arrays.asList` differ.** `List.of` is fully immutable and rejects nulls; `Arrays.asList` is fixed-size but allows `set`.
- **Mutable keys.** Changing a field used in `hashCode` after inserting into a `HashMap` makes the entry unfindable.
- **`contains` on a `List` in a loop** is O(n) each time; convert to a `HashSet` first.
- **Returning internal collections** lets callers modify your object; return copies or unmodifiable views.

## Interview angle

> **How does a `HashMap` work?** An array of buckets indexed by hash; collisions chain in a list that becomes a red-black tree when long (Java 8+); it resizes when size exceeds capacity × load factor.
>
> **`HashMap` vs `TreeMap` vs `LinkedHashMap`?** Unordered O(1), sorted O(log n), insertion- or access-ordered O(1).
>
> **What are sequenced collections?** Java 21 interfaces giving all ordered collections uniform first/last access and a reversed view.

## My notes

<p class="empty">Nothing here yet.</p>

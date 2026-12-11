---
layout: concept
track: jvm
n: 10
slug: reference-types
title: "Strong, Soft, Weak & Phantom References"
gist: "Special reference types let the GC reclaim objects you still point to, for caches, canonical maps and cleanup."
layers: [container]
permalink: /jvm/reference-types/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Normally, as long as you hold a reference to an object, the garbage collector can't touch it. That's a **strong** reference, and almost every reference in your code is one.

Java also has weaker kinds. A **weak** reference doesn't keep its object alive: once nothing else strongly refers to it, the GC can collect it. A **soft** reference is collected only when memory gets tight. A **phantom** reference tells you after an object has been collected, so you can clean up. They're niche, but they explain how `WeakHashMap`, some caches and resource cleanup work.

**Words you'll meet below**

- **Strong reference**: an ordinary reference; keeps its object alive.
- **`SoftReference`**: cleared when the JVM is low on memory.
- **`WeakReference`**: cleared at the next GC once the object is only weakly reachable.
- **`PhantomReference`**: never returns its object; enqueued after collection for cleanup.
- **`ReferenceQueue`**: where cleared references are delivered.
- **`Cleaner`**: the modern API for running cleanup when an object becomes unreachable.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Weak references exist in most garbage-collected languages (JavaScript's `WeakMap` and `WeakRef`, Python's `weakref`, .NET's `WeakReference`). They let infrastructure code observe or cache objects without owning their lifetime.

**In this track.** Reachability is the core of [GC fundamentals]({{ site.baseurl }}/jvm/gc-basics/). Misusing strong references in caches and listeners is the classic [memory leak]({{ site.baseurl }}/jvm/memory-leaks/); [heap dumps]({{ site.baseurl }}/jvm/heap-dumps/) show reference chains.

**Where it shows up.** `WeakHashMap` and `ThreadLocal`'s internal map, class-loader-aware caches in frameworks, Caffeine's `weakKeys`/`softValues` options, and `Cleaner` in libraries that hold native resources.

</details>

## The idea

- **Soft** references sound like an ideal cache, but they make memory behaviour unpredictable: the heap fills up, then the GC clears large parts of the cache at once. Prefer a size-bounded cache (Caffeine).
- **Weak** references suit "metadata attached to an object owned elsewhere". `WeakHashMap` holds keys weakly: entries vanish when the key is no longer used elsewhere.
- **`WeakHashMap` keys compare by `equals`**, so interned strings or boxed small integers as keys never disappear.
- **`Cleaner`** replaces `finalize()`: register an object and a cleanup action that doesn't reference the object.

## In code

```java
// metadata for objects we don't own; vanishes when the session is gone
Map<Session, Stats> stats = Collections.synchronizedMap(new WeakHashMap<>());

// Cleaner for a native or external resource
public final class NativeBuffer implements AutoCloseable {
    private static final Cleaner CLEANER = Cleaner.create();
    private final Cleaner.Cleanable cleanable;

    public NativeBuffer(long address) {
        var state = new State(address);                 // must not capture 'this'
        this.cleanable = CLEANER.register(this, state);
    }
    @Override public void close() { cleanable.clean(); } // explicit close is still the main path

    private record State(long address) implements Runnable {
        public void run() { Native.free(address); }
    }
}

// a bounded cache is usually what you actually want
Cache<String, Price> prices = Caffeine.newBuilder().maximumSize(10_000).expireAfterWrite(Duration.ofMinutes(10)).build();
```

## Pitfalls & production gotchas

- **Soft-reference caches** cause GC storms under pressure and hide sizing problems.
- **Cleanup that captures `this`** (a lambda referencing the object) keeps it reachable forever, so cleanup never runs.
- **Relying on GC for resource release** is non-deterministic; always close explicitly and treat `Cleaner` as a safety net.
- **`ThreadLocal` values** are held strongly by the thread even though keys are weak; in thread pools they live forever unless removed.

## Interview angle

> **Weak vs soft reference?** Weak is cleared as soon as the object is only weakly reachable; soft is cleared only under memory pressure.
>
> **How does `WeakHashMap` work?** Keys are held by weak references; when a key is collected, its entry is removed on the next map operation.
>
> **Why was `finalize()` deprecated?** Unpredictable timing, performance cost, possible resurrection and security issues; `Cleaner` and try-with-resources replace it.

## My notes

<p class="empty">Nothing here yet.</p>

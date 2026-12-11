---
layout: concept
track: conc
n: 3
slug: memory-model
title: "The Java Memory Model, Visibility & volatile"
gist: "Without synchronisation, one thread may never see another's writes; happens-before rules say when it's guaranteed."
layers: [service]
permalink: /conc/memory-model/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Here's a surprise: if one thread sets `running = false`, another thread looping on `while (running)` might never stop. Not because of a race in the usual sense, but because nothing *guarantees* the second thread ever sees the new value. CPUs cache values, and the JIT can hoist the read out of the loop.

The **Java Memory Model** (JMM) defines when a write by one thread is guaranteed to be visible to another. The rules are expressed as **happens-before** relationships: unlocking a lock happens-before the next lock of it, writing a `volatile` field happens-before reading it, starting a thread happens-before its actions. Without such a relationship, all bets are off.

**Words you'll meet below**

- **Visibility**: whether one thread's writes can be seen by another.
- **Reordering**: the compiler or CPU executing instructions in a different order than written.
- **Happens-before**: a guarantee that one action's effects are visible to another.
- **`volatile`**: a field modifier giving visibility and ordering guarantees for that field.
- **Safe publication**: making a newly created object visible to other threads with its state fully initialised.
- **Final field semantics**: guarantees that final fields are seen correctly after construction.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Every language that runs on multicore CPUs needs a memory model: C++11, Go, Rust and C# all define one. Java's (revised in Java 5, JSR 133) was the first major one and strongly influenced the others. It lets CPUs and compilers optimise aggressively while giving programmers a way to get guarantees.

**In this track.** It explains why [`synchronized`]({{ site.baseurl }}/conc/synchronized/), [locks]({{ site.baseurl }}/conc/locks/) and [atomics]({{ site.baseurl }}/conc/atomics/) work beyond just mutual exclusion, and why [immutable]({{ site.baseurl }}/java/immutability/) objects with final fields are safe to share. Visibility bugs are a cousin of [race conditions]({{ site.baseurl }}/conc/race-conditions/).

**Where it shows up.** Stop flags, double-checked locking, lazily initialised caches, configuration reloaded at runtime, and bugs that appear only on servers with many cores.

</details>

## The idea

Key happens-before rules:

- **Program order:** within one thread, earlier actions happen-before later ones.
- **Monitor lock:** an unlock happens-before every subsequent lock of the same monitor.
- **Volatile:** a write to a volatile field happens-before every subsequent read of it.
- **Thread start and join:** `start()` happens-before the thread's actions; its actions happen-before another thread's successful `join()`.
- **Transitivity** chains these together.
- **Final fields** set in a constructor are visible to any thread that sees the object (if `this` didn't escape).

Use `volatile` for simple flags and for publishing immutable objects; use locks or atomics when you need compound actions.

## In code

```java
class Poller {
    private volatile boolean running = true;      // without volatile, stop() may never be seen
    void run() { while (running) poll(); }
    void stop() { running = false; }
}

// double-checked locking: correct only because 'config' is volatile
class ConfigHolder {
    private volatile Config config;
    Config get() {
        Config c = config;
        if (c == null) {
            synchronized (this) {
                c = config;
                if (c == null) config = c = loadConfig();
            }
        }
        return c;
    }
}

// publishing a new immutable snapshot for readers
private volatile Map<String, Rate> rates = Map.of();
void refresh() { rates = Map.copyOf(fetchRates()); }     // readers see the old or the new map, never a mix
```

## Pitfalls & production gotchas

- **Missing `volatile` on flags**: loops that never exit, sometimes only after JIT compilation.
- **Double-checked locking without `volatile`** can expose a half-constructed object.
- **`volatile` on a reference to a mutable object** only covers the reference, not later changes inside the object.
- **Escaping `this` from a constructor** (starting a thread, registering a listener) voids final-field guarantees.
- **Long and double writes** are not guaranteed atomic without `volatile` (in practice they are on 64-bit JVMs, but don't rely on it).

## Interview angle

> **What does `volatile` guarantee?** Visibility of writes to other threads and ordering (no reordering across the volatile access); not atomicity of compound operations.
>
> **What is happens-before?** A JMM relationship guaranteeing that one action's effects are visible to another; established by locks, volatile, thread start/join and more.
>
> **Why does double-checked locking need `volatile`?** Without it, another thread can see a non-null reference to an object whose constructor writes aren't yet visible.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: conc
n: 4
slug: synchronized
title: "synchronized, Monitors & wait/notify"
gist: "Every object has a monitor; synchronized gives mutual exclusion plus visibility, and wait/notify let threads coordinate on conditions."
layers: [service]
permalink: /conc/synchronized/
---

<div class="intro" markdown="1">

**New to this? Start here.**

The simplest way to make a block of code safe is to let only one thread run it at a time. In Java, `synchronized` does that: a thread entering a `synchronized` method or block takes the **monitor lock** of an object; any other thread wanting the same lock waits until it's released.

`synchronized` also gives visibility: everything a thread did before releasing the lock is visible to the next thread that takes it. For coordination ("wait until the queue isn't empty") every object also has `wait()`, `notify()` and `notifyAll()`, though higher-level tools usually serve better today.

**Words you'll meet below**

- **Monitor / intrinsic lock**: the lock built into every Java object.
- **Mutual exclusion**: only one thread at a time in a critical section.
- **Reentrant**: a thread can re-acquire a lock it already holds.
- **`wait()` / `notify()` / `notifyAll()`**: release the monitor and sleep / wake one / wake all waiting threads.
- **Spurious wake-up**: returning from `wait()` without a notify, which is allowed by the spec.
- **Pinning**: a virtual thread stuck to its carrier thread while inside `synchronized` (before Java 24).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Monitors were invented by Hoare and Brinch Hansen in the 1970s; Java built one into every object. C#'s `lock` works the same way. Modern Java code tends to prefer explicit [locks]({{ site.baseurl }}/conc/locks/), [atomics]({{ site.baseurl }}/conc/atomics/) and [concurrent collections]({{ site.baseurl }}/conc/concurrent-collections/), but `synchronized` is still the simplest correct tool for small critical sections.

**In this track.** It is the basic answer to [race conditions]({{ site.baseurl }}/conc/race-conditions/) and a source of happens-before edges in the [memory model]({{ site.baseurl }}/conc/memory-model/). Misused, it causes [deadlocks]({{ site.baseurl }}/conc/deadlocks/); with [virtual threads]({{ site.baseurl }}/conc/virtual-threads/) on Java 21 it can pin carriers.

**Where it shows up.** Legacy code, JDK classes (`Vector`, `Hashtable`, `StringBuffer`), lazy initialisation, and thread dumps full of threads `BLOCKED` on the same monitor.

</details>

## The idea

- `synchronized` methods lock `this` (or the `Class` object for static methods); `synchronized (obj) { }` locks `obj`.
- Lock on a **private final** object, not on `this` or a public object that outside code could also lock.
- Keep critical sections short: no I/O, no remote calls, no calling unknown code while holding the lock.
- **wait/notify rules:** call them only while holding the monitor, always `wait()` in a `while` loop re-checking the condition, prefer `notifyAll()`.
- Since Java 24 (JEP 491), virtual threads no longer pin when blocking inside `synchronized`; on Java 21 prefer `ReentrantLock` in code run by virtual threads that blocks while holding the lock.

## In code

```java
public class BoundedBuffer<T> {
    private final Object lock = new Object();
    private final Deque<T> items = new ArrayDeque<>();
    private final int capacity;

    public BoundedBuffer(int capacity) { this.capacity = capacity; }

    public void put(T item) throws InterruptedException {
        synchronized (lock) {
            while (items.size() == capacity) lock.wait();   // re-check after every wake-up
            items.addLast(item);
            lock.notifyAll();
        }
    }

    public T take() throws InterruptedException {
        synchronized (lock) {
            while (items.isEmpty()) lock.wait();
            T item = items.removeFirst();
            lock.notifyAll();
            return item;
        }
    }
}
// in real code: just use ArrayBlockingQueue
```

## Pitfalls & production gotchas

- **Locking on `this` or strings** (`synchronized ("lock")`): any other code can take the same lock, including interned strings elsewhere.
- **`if` instead of `while` around `wait()`** breaks on spurious wake-ups and when several waiters compete.
- **Slow work inside the lock** (HTTP calls, database queries) serialises the whole service.
- **Synchronising on a field that gets reassigned** means different threads lock different objects.
- **Old synchronized collections** (`Vector`, `Collections.synchronizedMap`) still need external locking for iteration and compound actions.

## Interview angle

> **What does `synchronized` guarantee?** Mutual exclusion on the monitor and visibility of changes made before the unlock to whoever locks next.
>
> **Why must `wait()` be called in a loop?** Spurious wake-ups and competing waiters mean the condition may not hold when it returns.
>
> **`synchronized` vs `ReentrantLock`?** `synchronized` is simpler and automatic; `ReentrantLock` adds timeouts, interruptible locking, fairness, multiple conditions and `tryLock`.

## My notes

<p class="empty">Nothing here yet.</p>

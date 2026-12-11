---
layout: concept
track: web
n: 5
slug: event-loop
title: "The JavaScript Event Loop, Promises & async/await"
gist: "One thread, an event loop and a task queue: why nothing blocks, how promises and async/await sequence work, and how to run things in parallel."
layers: [client]
permalink: /web/event-loop/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Java gives you threads; browser JavaScript gives you **one thread** and an **event loop**. Your code runs to completion, then the loop picks the next queued task: a click, a timer, a network response. Long-running work never blocks waiting for I/O; instead you start the operation and provide a **callback** or get a **Promise** that resolves later.

`async`/`await` makes promise-based code read like sequential code: `const orders = await api.getOrders()` pauses that function (not the thread) until the response arrives, while the UI stays responsive. Knowing what runs when, and how to run requests in parallel rather than one after another, is basic frontend literacy.

**Words you'll meet below**

- **Event loop**: the mechanism running queued tasks one at a time on the main thread.
- **Task / microtask**: queued callbacks (timers, events) / promise reactions, run before the next task.
- **Promise**: a value that will be available later (resolved) or a failure (rejected).
- **`async` / `await`**: syntax for writing promise-based code sequentially.
- **`Promise.all` / `allSettled` / `race`**: combining several promises.
- **`AbortController`**: cancelling fetches and other async operations.
- **Web Worker**: a separate thread for CPU-heavy work.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The single-threaded event loop is why JavaScript UIs and Node.js servers handle many concurrent I/O operations cheaply, the same idea as Java's [virtual threads]({{ site.baseurl }}/conc/virtual-threads/) and [reactive]({{ site.baseurl }}/conc/reactive/) stacks reached from a different direction. Promises are JavaScript's [`CompletableFuture`]({{ site.baseurl }}/conc/completable-future/).

**In this track.** Every [API call]({{ site.baseurl }}/web/api-calls/) is a promise; [composables]({{ site.baseurl }}/web/composables/) wrap async state; Vue's DOM updates are batched in microtasks (`nextTick`); heavy computations hurt [web performance]({{ site.baseurl }}/web/web-performance/).

**Where it shows up.** Data loading in components and stores, request waterfalls slowing pages, race conditions when users type quickly in search boxes, and unhandled promise rejections in logs.

</details>

## The idea

- **Never block the main thread**: CPU-heavy loops freeze the UI; move them to a Web Worker or chunk them.
- **Parallel, not sequential**: `await a(); await b();` runs one after another; `await Promise.all([a(), b()])` runs both at once.
- **Handle rejections**: `try/catch` around `await`, or `.catch`; unhandled rejections are bugs.
- **Cancel stale requests** with `AbortController` (search-as-you-type, leaving a page).
- **Race conditions**: an older response arriving after a newer one; cancel or ignore stale results.
- **`await` in loops** is sequential; use `Promise.all` with `map` for concurrency (and limit it for many requests).

## In code

```typescript
// sequential (slow): ~600 ms if each takes 300 ms
const order = await api.order(id);
const shipment = await api.shipment(id);

// parallel: ~300 ms
const [order2, shipment2] = await Promise.all([api.order(id), api.shipment(id)]);

// keep partial results when some fail
const results = await Promise.allSettled(ids.map(i => api.order(i)));
const loaded = results.filter(r => r.status === 'fulfilled').map(r => r.value);

// search-as-you-type without stale results
let controller: AbortController | undefined;
async function search(term: string) {
  controller?.abort();                                  // cancel the previous request
  controller = new AbortController();
  try {
    const res = await fetch(`/api/products?q=${encodeURIComponent(term)}`, { signal: controller.signal });
    return (await res.json()) as ProductView[];
  } catch (e) {
    if (e instanceof DOMException && e.name === 'AbortError') return undefined;   // superseded
    throw e;
  }
}

// ordering: microtasks run before the next task
setTimeout(() => console.log('task'), 0);
Promise.resolve().then(() => console.log('microtask'));
console.log('sync');
// prints: sync, microtask, task
```

## Pitfalls & production gotchas

- **Request waterfalls**: awaiting independent calls one by one.
- **Forgetting `await`**: the function continues with a pending Promise instead of the value.
- **Stale responses** overwriting newer ones in search and filter UIs.
- **`forEach` with async callbacks**: it doesn't wait for them.
- **Long synchronous work** (big JSON transforms, sorting huge lists) janking the UI.

## Interview angle

> **How does JavaScript handle concurrency with one thread?** An event loop runs tasks one at a time; I/O is non-blocking and completes via callbacks and promises queued back onto the loop.
>
> **How do you run two requests in parallel with async/await?** Start both and `await Promise.all([...])`.
>
> **Microtask vs task?** Promise callbacks are microtasks, which run immediately after the current code and before the next task such as a timer or event.

## My notes

<p class="empty">Nothing here yet.</p>

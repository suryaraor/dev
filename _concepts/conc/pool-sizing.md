---
layout: concept
track: conc
n: 9
slug: pool-sizing
title: "Pool Sizing, Backpressure & Little's Law"
gist: "Size pools from throughput and latency, bound every queue, and decide what happens when demand exceeds capacity."
layers: [service]
permalink: /conc/pool-sizing/
---

<div class="intro" markdown="1">

**New to this? Start here.**

How many threads should a pool have? How many database connections? Too few and requests queue up while the CPU idles; too many and threads fight over CPU, memory and the database, and everything gets slower.

There's a simple law that helps: **Little's Law** says the number of requests in progress equals the arrival rate times the time each one takes. If 200 requests per second each spend 50 ms waiting on the database, about 10 connections are busy on average. From there you add headroom, **bound** every queue, and decide what to do when demand exceeds capacity: slow the caller, reject, or shed load. That decision is **backpressure**.

**Words you'll meet below**

- **Little's Law**: average concurrency = arrival rate × average time in the system.
- **CPU-bound vs I/O-bound**: limited by computation vs by waiting on networks and disks.
- **Bounded queue**: a queue with a maximum size.
- **Backpressure**: signalling producers to slow down when consumers can't keep up.
- **Load shedding**: rejecting some work quickly to protect the rest.
- **Bulkhead**: separate pools for separate dependencies so one slow dependency can't exhaust everything.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Little's Law (1961) is queueing theory, and it applies to every system: checkout lines, network routers, Kafka consumers. Backpressure is a central idea in reactive streams, TCP flow control and resilience libraries. Unbounded queues are behind a large share of cascading outages.

**In this track.** It tells you how to configure [executors]({{ site.baseurl }}/conc/executors/) and their [queues]({{ site.baseurl }}/conc/concurrent-collections/); [virtual threads]({{ site.baseurl }}/conc/virtual-threads/) remove thread limits but not the need to limit concurrency against databases and partners. [Semaphores]({{ site.baseurl }}/conc/synchronizers/) are a simple concurrency limiter.

**Where it shows up.** Tomcat `max-threads`, HikariCP `maximum-pool-size`, `@Async` executor settings, Kafka consumer concurrency, and the outage where one slow partner API used up every request thread (see [HTTP clients]({{ site.baseurl }}/boot/http-clients/)).

</details>

## The idea

- **CPU-bound pools:** about the number of cores (`Runtime.getRuntime().availableProcessors()`), maybe plus one.
- **I/O-bound pools:** cores × (1 + wait time / compute time), or simply from Little's Law with measured latency, plus headroom.
- **Database connection pools** should be small: the database has finite cores and disks. A common starting point is around (database cores × 2) + effective disks, shared across all app instances.
- **Bound everything:** queues, pools, retries, timeouts. An unbounded queue is a promise you can't keep.
- **Choose a rejection strategy:** `CallerRunsPolicy` (slows producers), fail fast with 429/503, or drop low-priority work.
- **Bulkheads:** a separate small pool or semaphore per slow dependency.

## In code

```text
Little's Law sizing example
  peak traffic:            300 requests/second
  DB time per request:     40 ms (0.04 s)
  busy connections:        300 × 0.04 = 12 on average
  with headroom (×1.5):    about 18
  instances:               3 pods → 6 per pod (not 18 per pod!)
```

```java
// bulkhead: at most 20 concurrent calls to a slow partner, fail fast beyond that
private final Semaphore partnerSlots = new Semaphore(20);

Quote quote(Shipment s) {
    if (!partnerSlots.tryAcquire()) throw new ServiceBusyException("partner busy");   // -> 503
    try { return partner.quote(s); }
    finally { partnerSlots.release(); }
}
```

```yaml
spring:
  datasource:
    hikari:
      maximum-pool-size: 10        # per instance; multiply by replicas to check against the DB limit
      connection-timeout: 2000     # fail fast instead of queueing forever
server:
  tomcat:
    threads:
      max: 200
    accept-count: 100              # queued connections beyond that are refused
```

## Pitfalls & production gotchas

- **Bigger pools as the default fix.** If the database is the bottleneck, more connections make it slower for everyone.
- **Forgetting replicas.** 20 connections per pod × 30 pods = 600 connections, beyond many databases' limits.
- **Unbounded queues** hide overload until memory runs out, and every queued request is already too late.
- **Timeouts longer than the caller's timeout** waste work on requests nobody is waiting for.
- **Same pool for everything:** one slow dependency starves fast ones; use bulkheads.

## Interview angle

> **How do you size a thread pool?** CPU-bound: about the core count. I/O-bound: from Little's Law (throughput × latency) or cores × (1 + wait/compute), then validate under load.
>
> **What is backpressure?** A way for a saturated consumer to slow producers down, by blocking, rejecting or signalling, instead of buffering without limit.
>
> **Why are unbounded queues dangerous?** Overload turns into ever-growing latency and memory use rather than an early, visible failure.

## My notes

<p class="empty">Nothing here yet.</p>

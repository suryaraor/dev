---
layout: concept
track: micro
n: 11
slug: bulkheads
title: "Bulkheads, Load Shedding & Graceful Degradation"
gist: "Isolate resources per dependency so one slow part can't sink the whole service, shed excess load early, and degrade features instead of failing completely."
layers: [client, service]
permalink: /micro/bulkheads/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Ships are divided into watertight **bulkheads**, so a hole floods one compartment instead of sinking the ship. Services need the same: if all outbound calls share one thread pool or connection pool, a single slow dependency can consume every thread, and suddenly even endpoints that don't use it stop responding.

A **bulkhead** gives each dependency its own limited share of resources. **Load shedding** rejects excess requests quickly when you're over capacity, rather than accepting everything and serving nobody well. **Graceful degradation** turns off non-essential features under stress so the core keeps working.

**Words you'll meet below**

- **Bulkhead**: a concurrency limit or separate pool per dependency or workload.
- **Semaphore bulkhead / thread-pool bulkhead**: limits concurrent calls / runs calls in a dedicated pool.
- **Load shedding**: rejecting work early when overloaded (503 or 429).
- **Admission control**: deciding whether to accept a request at all.
- **Graceful degradation**: serving reduced functionality instead of failing.
- **Priority**: which traffic to keep when shedding (checkout over recommendations).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Bulkheads come from Nygard's *Release It!*; load shedding and priority-based admission are central to how Google, AWS and Netflix keep services up under overload. Kubernetes resource limits and separate deployments are bulkheads at the infrastructure level.

**In this track.** Bulkheads complement [circuit breakers]({{ site.baseurl }}/micro/circuit-breaker/) and [timeouts]({{ site.baseurl }}/micro/timeouts-retries/); in code they're [semaphores]({{ site.baseurl }}/conc/synchronizers/) and separate [executors]({{ site.baseurl }}/conc/executors/), sized as in [pool sizing]({{ site.baseurl }}/conc/pool-sizing/). [Rate limiting]({{ site.baseurl }}/api/rate-limiting/) is per-client admission control.

**Where it shows up.** Resilience4j `@Bulkhead`, separate connection pools for reporting queries, separate deployments for batch and online traffic, and feature flags that switch off expensive features during incidents.

</details>

## The idea

- **Per-dependency limits**: at most N concurrent calls to each downstream service; calls beyond that fail fast or wait briefly.
- **Separate pools by workload**: online requests vs batch jobs vs reporting (separate executors, connection pools, even separate deployments).
- **Shed load at the edge** when queues build up: a fast 503 is better than a 30-second timeout for everyone.
- **Degrade by priority**: drop recommendations, personalisation and analytics before checkout and login.
- **Kill switches**: feature flags to turn off expensive features during incidents.

## In code

```java
@Bulkhead(name = "recommendations", fallbackMethod = "popularInstead")      // semaphore bulkhead
@CircuitBreaker(name = "recommendations", fallbackMethod = "popularInstead")
public List<Product> recommendations(String customerId) { return recClient.forCustomer(customerId); }
```

```yaml
resilience4j:
  bulkhead:
    instances:
      recommendations:
        max-concurrent-calls: 20          # never more than 20 threads stuck here
        max-wait-duration: 10ms           # fail fast when full
spring:
  datasource:
    hikari:
      maximum-pool-size: 10               # online traffic
reporting:
  datasource:
    maximum-pool-size: 3                  # separate pool for heavy reports, can't starve online traffic
```

```java
// simple load shedding: reject when too many requests are in flight
@Component
class LoadShedFilter extends OncePerRequestFilter {
    private final Semaphore inFlight = new Semaphore(400);
    @Override protected void doFilterInternal(HttpServletRequest req, HttpServletResponse res, FilterChain chain)
            throws ServletException, IOException {
        if (!inFlight.tryAcquire()) { res.setStatus(503); res.setHeader("Retry-After", "1"); return; }
        try { chain.doFilter(req, res); } finally { inFlight.release(); }
    }
}
```

## Pitfalls & production gotchas

- **One shared pool** for all outbound calls.
- **Accepting unlimited work** into queues, so latency explodes for everyone during overload.
- **Batch jobs in the same pods** as user traffic, starving requests at month-end.
- **Shedding the wrong traffic** (health checks or checkout) because there's no priority.
- **Degradation never tested**, so the fallback path fails when first needed.

## Interview angle

> **What is the bulkhead pattern?** Isolating resources (threads, connections, instances) per dependency or workload so a failure in one can't exhaust resources for all.
>
> **Why shed load instead of queueing?** Under overload, queues make every request slow; rejecting some quickly keeps the rest fast.
>
> **What is graceful degradation?** Serving reduced functionality, such as dropping non-essential features, to keep core functions working under stress or failure.

## My notes

<p class="empty">Nothing here yet.</p>

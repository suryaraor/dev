---
layout: concept
track: api
n: 16
slug: rate-limiting
title: "Rate Limiting & Quotas"
gist: "Cap how many requests a client may make per time window, return 429 with Retry-After, and protect your service and your neighbours."
layers: [filter, client]
permalink: /api/rate-limiting/
---

<div class="intro" markdown="1">

**New to this? Start here.**

One misbehaving client (a retry loop, a script someone forgot, a scraper) can consume all of your capacity and take the API down for everyone. **Rate limiting** caps how many requests each client can make in a time window: say 100 per minute per API key.

When the limit is exceeded, the API replies **`429 Too Many Requests`** with a `Retry-After` header, and well-behaved clients back off. Limits can be per user, per API key, per IP or per endpoint, and are usually enforced at the API gateway, with finer limits in the application where business rules need them.

**Words you'll meet below**

- **Rate limit**: a maximum number of requests per time window.
- **Quota**: a larger allowance over a longer period, such as 10,000 calls per day.
- **Token bucket**: tokens refill at a steady rate; each request spends one; bursts up to the bucket size are allowed.
- **Fixed / sliding window**: counting requests in fixed intervals / over a moving interval.
- **`429 Too Many Requests`**: the status for exceeding a limit.
- **`RateLimit` headers**: tell clients their limit, what remains and when it resets.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Every public API rate-limits (GitHub, Stripe, OpenAI), and every cloud service throttles internally. The algorithms (token bucket, leaky bucket, sliding window) come from network traffic shaping. Rate limiting is one layer of overload protection alongside [backpressure]({{ site.baseurl }}/conc/pool-sizing/), timeouts and circuit breakers.

**In this track.** It uses the [429 status]({{ site.baseurl }}/api/status-codes/) and [error format]({{ site.baseurl }}/api/error-contracts/), and makes clients' [retries]({{ site.baseurl }}/api/idempotency/) more polite. In a distributed setup, counters need a shared store, since in-memory [atomics]({{ site.baseurl }}/conc/atomics/) only see one instance.

**Where it shows up.** API gateways (Spring Cloud Gateway, Kong, AWS API Gateway), login endpoints (to slow password guessing), expensive search and export endpoints, and partner tiers (free vs paid plans).

</details>

## The idea

- **Token bucket** is the usual choice: allows short bursts, enforces an average rate, easy to implement.
- **Key** limits by API key or user id for authenticated traffic; by IP only as a fallback (shared IPs behind NATs make it coarse).
- **Distributed counters** in Redis (atomic `INCR` with expiry, or a Lua script for token buckets) so all instances share the limit; Bucket4j and Resilience4j have Redis-backed implementations.
- **Tell clients** their status: `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset` (IETF draft headers), and `Retry-After` on 429.
- **Different limits per endpoint** for expensive operations, and stricter limits on authentication endpoints.

## In code

```java
// Bucket4j with a per-key bucket (in-memory here; use the Redis-backed ProxyManager across instances)
private final Map<String, Bucket> buckets = new ConcurrentHashMap<>();

private Bucket bucketFor(String apiKey) {
    return buckets.computeIfAbsent(apiKey, k -> Bucket.builder()
            .addLimit(Bandwidth.builder().capacity(100).refillGreedy(100, Duration.ofMinutes(1)).build())
            .build());
}

@Override
protected void doFilterInternal(HttpServletRequest req, HttpServletResponse res, FilterChain chain)
        throws IOException, ServletException {
    ConsumptionProbe probe = bucketFor(apiKeyOf(req)).tryConsumeAndReturnRemaining(1);
    res.setHeader("RateLimit-Remaining", String.valueOf(probe.getRemainingTokens()));
    if (!probe.isConsumed()) {
        long wait = TimeUnit.NANOSECONDS.toSeconds(probe.getNanosToWaitForRefill()) + 1;
        res.setStatus(429);
        res.setHeader("Retry-After", String.valueOf(wait));
        res.setContentType("application/problem+json");
        res.getWriter().write("{\"type\":\"https://api.acme.com/problems/rate-limited\",\"status\":429}");
        return;
    }
    chain.doFilter(req, res);
}
```

## Pitfalls & production gotchas

- **Per-instance limits** multiply by the number of pods; share counters or divide the limit.
- **Limiting by IP only** blocks whole offices or mobile carriers behind one address.
- **No `Retry-After`** makes clients retry immediately and harder.
- **Rate limiting as the only protection**; it doesn't stop many legitimate clients overloading you together. Combine with load shedding and autoscaling.
- **Unbounded per-key maps** in memory leak with many distinct keys; expire idle buckets.

## Interview angle

> **How does a token bucket work?** Tokens refill at a fixed rate up to a capacity; each request consumes one; if none are left, the request is rejected or delayed.
>
> **How do you rate-limit across many instances?** Shared counters in Redis (atomic operations or Lua scripts), or enforce at a gateway.
>
> **What should a rate-limited response include?** 429 status, `Retry-After`, and ideally remaining-quota headers and a problem body.

## My notes

<p class="empty">Nothing here yet.</p>

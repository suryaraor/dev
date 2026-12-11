---
layout: concept
track: micro
n: 10
slug: circuit-breaker
title: "Circuit Breakers"
gist: "Stop calling a dependency that's clearly failing, fail fast with a fallback, and probe occasionally to see if it has recovered."
layers: [client, service]
permalink: /micro/circuit-breaker/
---

<div class="intro" markdown="1">

**New to this? Start here.**

If a dependency is down, calling it again and again helps nobody: every call waits for a timeout, threads pile up, and the struggling service gets hammered while it tries to recover. A **circuit breaker** watches the results of calls. When failures or slow calls cross a threshold, it **opens**: calls fail immediately without touching the network, and you return a **fallback** instead.

After a wait, the breaker goes **half-open** and lets a few trial calls through. If they succeed, it **closes** and normal traffic resumes; if not, it opens again. Your service stays responsive, and the dependency gets breathing room.

**Words you'll meet below**

- **Closed / open / half-open**: normal operation / failing fast / probing recovery.
- **Failure rate threshold**: the percentage of failed calls that opens the breaker.
- **Slow call threshold**: treating calls slower than a duration as failures.
- **Sliding window**: the recent calls the rate is computed over (count- or time-based).
- **Fallback**: an alternative response when the call fails or the breaker is open.
- **Fail fast**: returning an error immediately instead of waiting.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Michael Nygard's *Release It!* (2007) popularised the pattern; Netflix's Hystrix made it mainstream in Java; **Resilience4j** replaced Hystrix and is what Spring Cloud CircuitBreaker uses. Service meshes offer the similar idea of outlier detection at the network level.

**In this track.** Breakers work with [timeouts and retries]({{ site.baseurl }}/micro/timeouts-retries/) (retry inside, breaker outside) and [bulkheads]({{ site.baseurl }}/micro/bulkheads/); [gateways]({{ site.baseurl }}/micro/api-gateway/) apply them per route. Their state is a key metric for observability.

**Where it shows up.** Calls to payment providers, recommendation and search services, any third-party API, and gateway routes with fallback responses.

</details>

## The idea

- **Configure per dependency**: thresholds depend on its normal behaviour.
- **Count slow calls as failures**: a dependency that responds in 20 s is effectively down.
- **Fallbacks must be honest:** cached data, a default ("recommendations unavailable"), a degraded path (accept the order, verify payment later), or a clear error. Never pretend success silently.
- **Order with retries:** Resilience4j's default aspect order is Retry(CircuitBreaker(RateLimiter(TimeLimiter(Bulkhead(call))))): retries wrap the breaker, and an open breaker short-circuits retries quickly.
- **Monitor and alert** on breaker state changes.

## In code

```java
@CircuitBreaker(name = "recommendations", fallbackMethod = "popularInstead")
public List<Product> recommendations(String customerId) {
    return recClient.get().uri("/recommendations/{id}", customerId).retrieve()
            .body(new ParameterizedTypeReference<List<Product>>() { });
}

private List<Product> popularInstead(String customerId, Throwable t) {
    log.warn("recommendations unavailable ({}), serving popular products", t.toString());
    return catalogue.popular(10);                       // degraded but useful
}
```

```yaml
resilience4j:
  circuitbreaker:
    instances:
      recommendations:
        sliding-window-type: count_based
        sliding-window-size: 50
        minimum-number-of-calls: 20
        failure-rate-threshold: 50              # % failures to open
        slow-call-duration-threshold: 1s
        slow-call-rate-threshold: 80
        wait-duration-in-open-state: 30s
        permitted-number-of-calls-in-half-open-state: 5
        record-exceptions:
          - org.springframework.web.client.ResourceAccessException
          - org.springframework.web.client.HttpServerErrorException
management:
  health:
    circuitbreakers:
      enabled: true
```

## Pitfalls & production gotchas

- **Counting 4xx as failures**: a client bug (bad requests) opens the breaker for everyone.
- **One breaker for several unrelated endpoints**, so one bad endpoint blocks the healthy ones.
- **Fallbacks that hide outages** (returning empty lists that look like "no data") without metrics or logs.
- **Thresholds too sensitive** at low traffic; set a minimum number of calls.
- **Breakers on calls inside a database transaction**, holding connections while waiting.

## Interview angle

> **How does a circuit breaker work?** It tracks call outcomes; above a failure threshold it opens and fails fast; after a wait it half-opens to test, closing on success.
>
> **Why use one if you have timeouts?** Timeouts still make each call wait; an open breaker fails immediately, saving resources and giving the dependency room to recover.
>
> **What makes a good fallback?** Cached or default data, a degraded feature, or a clear error, visibly logged and measured.

## My notes

<p class="empty">Nothing here yet.</p>

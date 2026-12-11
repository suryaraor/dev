---
layout: concept
track: micro
n: 9
slug: timeouts-retries
title: "Timeouts, Retries & Backoff"
gist: "Every remote call needs a timeout, retries only for safe and transient failures, with exponential backoff, jitter and a budget."
layers: [client, service]
permalink: /micro/timeouts-retries/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A remote call can fail in three ways: quickly (connection refused), with an error response, or by **hanging**. The third is the most dangerous. Without a **timeout**, a thread waits as long as the other side takes, and when a dependency slows down, all your threads end up waiting on it. Your service is now down too.

**Retries** help with transient failures (a network blip, a pod restarting) but can make things much worse: if every layer retries three times, one failing call becomes dozens, hammering a service that's already struggling. Good resilience means timeouts everywhere, retries only where safe, with **exponential backoff** and **jitter**, and a limit on total retry volume.

**Words you'll meet below**

- **Connect timeout / read timeout**: how long to wait to establish a connection / for response data.
- **Deadline**: an absolute time by which the whole operation must finish, passed downstream.
- **Transient failure**: one likely to succeed if retried (timeouts, 503, connection reset).
- **Exponential backoff**: waiting longer between successive retries (100 ms, 200 ms, 400 ms...).
- **Jitter**: randomising delays so clients don't retry in sync.
- **Retry storm / amplification**: retries multiplying load across layers.
- **Retry budget**: capping retries to a fraction of normal traffic.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The AWS Builders' Library and Google's SRE book both treat timeouts, backoff with jitter and retry budgets as fundamentals. Service meshes and gRPC offer them as configuration; Resilience4j provides them in Java.

**In this track.** Retries require [idempotency]({{ site.baseurl }}/api/idempotency/) for non-safe operations; [circuit breakers]({{ site.baseurl }}/micro/circuit-breaker/) stop retrying a broken dependency; [bulkheads]({{ site.baseurl }}/micro/bulkheads/) limit the damage of slow calls. The client side is [HTTP clients]({{ site.baseurl }}/boot/http-clients/).

**Where it shows up.** `RestClient` and JDBC timeout settings, Resilience4j `@Retry`, Kafka consumer retries, gateway route timeouts, and outages caused by retry storms.

</details>

## The idea

- **Timeouts on every remote call**: connect (short, ~1 s), read (based on the dependency's p99 plus margin), and an overall deadline for the user-facing request.
- **Timeouts shrink going down the stack**: if the user request has 2 s, a downstream call can't have 5 s.
- **Retry only:** idempotent operations (or with an idempotency key), transient errors (timeouts, 502/503/504, connection errors, 429 after `Retry-After`). Never 4xx validation errors.
- **Backoff with full jitter**: `sleep = random(0, min(cap, base × 2^attempt))`.
- **Retry at one layer**, typically closest to the failing call, not at every layer.
- **Budget:** limit retries to, say, 10% extra load; circuit breakers stop them when a dependency is clearly down.

## In code

```java
@Bean
RestClient inventoryClient(RestClient.Builder b) {
    var settings = ClientHttpRequestFactorySettings.defaults()
            .withConnectTimeout(Duration.ofSeconds(1))
            .withReadTimeout(Duration.ofMillis(800));
    return b.baseUrl("http://inventory").requestFactory(ClientHttpRequestFactoryBuilder.jdk().build(settings)).build();
}

@Retry(name = "inventory")
public Stock stock(String sku) {
    return inventoryClient.get().uri("/stock/{sku}", sku).retrieve().body(Stock.class);
}
```

```yaml
resilience4j:
  retry:
    instances:
      inventory:
        max-attempts: 3                       # 1 call + 2 retries
        wait-duration: 100ms
        enable-exponential-backoff: true
        exponential-backoff-multiplier: 2
        enable-randomized-wait: true          # jitter
        randomized-wait-factor: 0.5
        retry-exceptions:
          - org.springframework.web.client.ResourceAccessException      # timeouts, connection errors
          - org.springframework.web.client.HttpServerErrorException$ServiceUnavailable
        ignore-exceptions:
          - org.springframework.web.client.HttpClientErrorException
```

## Pitfalls & production gotchas

- **Default infinite or very long timeouts** in HTTP clients and JDBC drivers.
- **Retries at every layer**: 3 × 3 × 3 = 27 calls for one user request.
- **Retrying non-idempotent `POST`s** without an idempotency key, creating duplicates.
- **No jitter**: all clients retry at the same moment, causing synchronised spikes.
- **Timeouts longer than the caller's**, so work continues after nobody is waiting for it.

## Interview angle

> **Why are timeouts essential?** Without them, slow dependencies tie up threads and connections until your own service fails, cascading the outage.
>
> **When is it safe to retry?** For transient errors on idempotent operations (or with idempotency keys), with backoff, jitter and limits.
>
> **What is a retry storm?** Retries across many clients or layers multiplying load on a struggling service, preventing its recovery.

## My notes

<p class="empty">Nothing here yet.</p>

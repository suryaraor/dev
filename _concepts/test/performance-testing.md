---
layout: concept
track: test
n: 18
slug: performance-testing
title: "Load & Performance Testing"
gist: "Find out how the system behaves under realistic and peak load before users do, with Gatling or k6 scripts run against production-like environments."
layers: [client, controller, service, db]
permalink: /test/performance-testing/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Unit and integration tests tell you the system is correct for one user. **Load testing** tells you what happens with five hundred: do response times stay acceptable, where's the first bottleneck (the connection pool, a slow query, the CPU), and what breaks first when traffic doubles on Black Friday?

Tools like **Gatling** (Java/Scala/Kotlin DSL) and **k6** (JavaScript) simulate many virtual users following realistic scenarios, ramping load up and measuring latency percentiles and error rates. The value comes from running them against a production-like environment, watching the system's metrics at the same time, and comparing results over releases.

**Words you'll meet below**

- **Load test**: expected traffic levels, to verify targets.
- **Stress test**: beyond expected load, to find the breaking point.
- **Soak test**: sustained load for hours, to find leaks and degradation.
- **Spike test**: sudden jumps in traffic.
- **Percentiles (p50, p95, p99)**: latency below which that share of requests fall.
- **Open vs closed model**: new arrivals per second regardless of response time / a fixed number of users waiting for responses.
- **Throughput**: requests per second handled.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Performance testing evolved from expensive specialised tools (LoadRunner) to code-based, version-controlled scripts in CI (Gatling, k6, Locust). Microbenchmarks (JMH) are a different tool for code-level performance; load tests measure the system.

**In this track.** Results are read with [metrics]({{ site.baseurl }}/obs/metric-design/) and [traces]({{ site.baseurl }}/obs/distributed-tracing/); bottlenecks usually show in [connection pools]({{ site.baseurl }}/db/connection-pooling/), [query plans]({{ site.baseurl }}/db/query-plans/), [thread pools]({{ site.baseurl }}/conc/pool-sizing/) or [GC]({{ site.baseurl }}/jvm/gc-tuning/). Code-level measurement is [benchmarking]({{ site.baseurl }}/jvm/benchmarking/).

**Where it shows up.** Pre-launch readiness, capacity planning, performance regression checks in pipelines, and validating autoscaling.

</details>

## The idea

- **Define targets first**: for example p95 under 300 ms and errors under 0.1% at 200 requests per second.
- **Realistic scenarios**: the real mix of browsing, searching and checkout, realistic data volumes and think times.
- **Open workload model** for public services (arrivals don't slow down because your server does).
- **Production-like environment**: same instance sizes, database size, configuration; otherwise results mislead.
- **Watch the system** during the test: CPU, GC, pools, DB metrics, traces; the load tool only shows symptoms.
- **Look at percentiles**, not averages.
- **Automate a small load test** in the pipeline to catch regressions; run big tests before major events.

## In code

```java
// Gatling (Java DSL)
public class CheckoutSimulation extends Simulation {
    HttpProtocolBuilder http = http.baseUrl("https://staging.acme.com").acceptHeader("application/json");

    ScenarioBuilder browseAndBuy = scenario("browse and buy")
        .exec(http("list products").get("/api/products?category=tea").check(status().is(200)))
        .pause(Duration.ofSeconds(2), Duration.ofSeconds(5))
        .exec(http("product").get("/api/products/TEA-001").check(status().is(200)))
        .pause(Duration.ofSeconds(1), Duration.ofSeconds(3))
        .exec(http("place order").post("/api/orders")
              .header("Idempotency-Key", session -> UUID.randomUUID().toString())
              .body(StringBody("""
                  {"lines":[{"sku":"TEA-001","qty":1}],"shippingAddressId":"addr-test"}""")).asJson()
              .check(status().is(201)));

    {
        setUp(browseAndBuy.injectOpen(
                rampUsersPerSec(5).to(50).during(Duration.ofMinutes(5)),
                constantUsersPerSec(50).during(Duration.ofMinutes(15))))
            .protocols(http)
            .assertions(
                global().responseTime().percentile(95).lt(300),
                global().failedRequests().percent().lt(0.1));
    }
}
```

## Pitfalls & production gotchas

- **Testing against a tiny environment** and extrapolating.
- **Averages** hiding terrible tail latency.
- **Closed-model tests** that politely slow down as the system struggles, understating problems.
- **The load generator as the bottleneck** (its CPU or network saturated).
- **Unrealistic data**: an empty database makes every query fast.
- **Load testing production without coordination**, triggering alerts or real side effects.

## Interview angle

> **Load vs stress vs soak testing?** Expected load to verify targets; beyond capacity to find breaking points; sustained load to find leaks and degradation.
>
> **Why look at p95 or p99 rather than the average?** Averages hide the slow requests that many users actually experience; tails reveal queueing and contention.
>
> **What do you monitor during a load test?** Latency percentiles and errors, plus CPU, memory and GC, thread and connection pools, database metrics and traces to locate bottlenecks.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: obs
n: 5
slug: micrometer
title: "Metrics with Micrometer"
gist: "A vendor-neutral metrics API in Spring Boot: counters, gauges, timers and distribution summaries with tags, exported to Prometheus or OTLP."
layers: [service, controller]
permalink: /obs/micrometer/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**Micrometer** is to metrics what SLF4J is to logging: one instrumentation API, many backends. Spring Boot auto-configures it, and you get a lot for free: HTTP server and client request timings, JVM memory and GC, thread pools, Hikari connection pools, Kafka clients, caches, and more.

You add **business metrics** yourself: orders placed, payments declined by reason, checkout duration. The core types are **counters** (things that only go up), **gauges** (current values like queue size), **timers** (durations and counts) and **distribution summaries** (sizes, amounts). Each can carry **tags** (dimensions) like `outcome=success`, but tags must have a small, bounded set of values.

**Words you'll meet below**

- **MeterRegistry**: where meters are registered and exported from.
- **Counter**: a monotonically increasing count.
- **Gauge**: a sampled current value.
- **Timer**: count, total time and distribution of durations.
- **Distribution summary**: like a timer but for non-time values (payload sizes).
- **Tags / labels**: dimensions attached to meters.
- **Observation API**: Micrometer's higher-level API producing metrics and spans from one instrumentation.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Micrometer emerged from Spring Boot 2 (2018) and supports Prometheus, OTLP, Datadog, CloudWatch and many others. The **Observation** API (Micrometer 1.10, Boot 3) instruments once for both metrics and traces; OpenTelemetry's metrics API is the other main standard, and Micrometer can export via OTLP.

**In this track.** Metric design rules are in [designing metrics]({{ site.baseurl }}/obs/metric-design/); storage and queries in [Prometheus & Grafana]({{ site.baseurl }}/obs/prometheus-grafana/); built-in JVM meters in [JVM & runtime metrics]({{ site.baseurl }}/obs/jvm-metrics/). Metrics feed [SLOs]({{ site.baseurl }}/obs/slos/) and [alerting]({{ site.baseurl }}/obs/alerting/). Exposed through [Actuator]({{ site.baseurl }}/boot/actuator/).

**Where it shows up.** `/actuator/prometheus`, Grafana dashboards, `@Timed` and `@Observed` annotations, and business KPIs on team screens.

</details>

## The idea

- **Built-ins first**: check what Spring already measures before adding meters.
- **Name with dots** (`orders.placed`), Micrometer converts to each backend's convention (`orders_placed_total` in Prometheus).
- **Bounded tags**: outcome, method, status, payment provider; never user ids, order ids or raw URLs.
- **Timers with histograms** where you need percentiles across instances (`publishPercentileHistogram`), and SLO buckets aligned to targets.
- **`@Observed` or the Observation API** to get a metric and a span from one instrumentation point.
- **Common tags** (application, environment, region) applied globally.

## In code

```java
@Service
class CheckoutService {
    private final Counter placed;
    private final MeterRegistry registry;
    private final Timer checkoutTimer;

    CheckoutService(MeterRegistry registry) {
        this.registry = registry;
        this.placed = Counter.builder("orders.placed").description("Orders successfully placed").register(registry);
        this.checkoutTimer = Timer.builder("checkout.duration")
            .publishPercentileHistogram()
            .serviceLevelObjectives(Duration.ofMillis(300), Duration.ofSeconds(1))
            .register(registry);
    }

    Receipt checkout(Cart cart) {
        return checkoutTimer.record(() -> {
            try {
                Receipt r = doCheckout(cart);
                placed.increment();
                return r;
            } catch (PaymentDeclinedException e) {
                registry.counter("payments.declined", "reason", e.reasonCode()).increment();   // bounded set of codes
                throw e;
            }
        });
    }
}

// gauge on a live value
Gauge.builder("outbox.pending", outboxRepository, OutboxRepository::countPending).register(registry);

// one instrumentation, metrics and a span
@Observed(name = "inventory.reserve", contextualName = "reserve stock")
public Reservation reserve(String sku, int qty) { ... }
```

```properties
management.metrics.tags.region=us-east-1
management.metrics.distribution.percentiles-histogram.http.server.requests=true
management.observations.annotations.enabled=true
```

## Pitfalls & production gotchas

- **Unbounded tag values** (ids, emails, raw paths) causing cardinality explosions.
- **Client-side percentiles** (`publishPercentiles`) that can't be aggregated across instances.
- **Gauges on objects that get garbage collected** (Micrometer holds weak references), so the gauge reports NaN.
- **Registering meters per request** instead of once.
- **Metrics nobody uses**, costing storage.

## Interview angle

> **Counter vs gauge vs timer?** A counter only increases (events); a gauge samples a current value (queue size); a timer records counts and durations with a distribution.
>
> **Why are high-cardinality tags dangerous?** Each unique tag combination is a separate time series; unbounded values explode memory, storage and query cost.
>
> **How do you get accurate p99 latency across many instances?** Publish histograms and compute percentiles in the backend; client-side percentiles can't be averaged.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: obs
n: 10
slug: distributed-tracing
title: "Distributed Tracing"
gist: "Follow one request across services, queues and databases as a tree of timed spans, to see where time goes and where errors start."
layers: [client, controller, service, repository, db]
permalink: /obs/distributed-tracing/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A checkout request touches the gateway, the orders service, inventory, payments, PostgreSQL, Kafka and the invoicing consumer. When it takes four seconds, which part was slow? Metrics show each service's averages; logs show isolated lines. Neither shows *this request's* path.

A **trace** does. Each unit of work is a **span** with a start time, duration, attributes and status; spans link to their parent, forming a tree for the whole request. A trace viewer (Jaeger, Grafana Tempo, Zipkin or a vendor) draws it as a waterfall, and the slow or failing span stands out immediately.

**Words you'll meet below**

- **Trace**: all spans sharing one trace id.
- **Span**: a named, timed operation with attributes, events and status.
- **Parent / child span**: the calling operation / the operation it called.
- **Span kind**: server, client, producer, consumer or internal.
- **Span attributes / events**: key-values / timestamped notes inside a span.
- **Span links**: connections between spans in different traces (batch consumers).
- **Critical path**: the chain of spans that determined total latency.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Google's Dapper paper (2010) inspired Zipkin (Twitter) and Jaeger (Uber); OpenTelemetry standardised the model. Tracing is most valuable in microservices but also helps a monolith see database and external-call time.

**In this track.** Traces depend on [context propagation]({{ site.baseurl }}/obs/context-propagation/), are produced with [OpenTelemetry]({{ site.baseurl }}/obs/opentelemetry/) or Micrometer Tracing, are kept affordable by [sampling]({{ site.baseurl }}/obs/trace-sampling/), and link to logs and metrics in [correlating signals]({{ site.baseurl }}/obs/correlating-signals/). Asynchronous flows connect to [event-driven architecture]({{ site.baseurl }}/micro/event-driven/).

**Where it shows up.** Latency investigations, dependency maps generated from traces, "N+1 queries" visible as hundreds of tiny database spans, and timeouts traced to one slow downstream.

</details>

## The idea

- **Automatic spans** for inbound HTTP, outbound HTTP, JDBC, Kafka and Redis come from instrumentation.
- **Manual spans** for meaningful business steps (`price cart`, `reserve stock`) via `@Observed` or the Observation API.
- **Useful attributes**: order id, tenant, sku count, result, retry attempt; low-cardinality naming (span name `GET /orders/{id}`, not the actual id).
- **Record errors** on the span (status error plus exception event).
- **Messaging**: producer and consumer spans; batch consumers use links.
- **Read waterfalls for patterns**: sequential calls that could be parallel, N+1 queries, retries, gaps (time spent queueing or in GC).

## In code

```java
@Service
class CheckoutService {
    private final ObservationRegistry observations;

    Receipt checkout(Cart cart) {
        return Observation.createNotStarted("checkout.price", observations)
            .contextualName("price cart")
            .lowCardinalityKeyValue("customer.tier", cart.customerTier().name())    // also becomes a metric tag
            .highCardinalityKeyValue("cart.id", cart.id())                          // span attribute only
            .observe(() -> pricing.price(cart));
    }
}
```

```text
Trace 4bf92f35...  POST /api/orders  2,340 ms
├─ orders      POST /api/orders                       2,340 ms
│  ├─ orders   price cart                                40 ms
│  ├─ orders   GET inventory /stock (x12, sequential)   1,620 ms   <- N calls in a loop
│  ├─ orders   INSERT purchase_order                     12 ms
│  └─ orders   kafka send orders.placed                   4 ms
└─ invoicing   kafka process orders.placed (async, linked)  85 ms
```

## Pitfalls & production gotchas

- **High-cardinality span names** (ids in names), breaking aggregation.
- **Missing propagation** on one hop, splitting traces.
- **Huge attributes** (request bodies) inflating cost and leaking data.
- **Only auto-instrumentation**, so business steps are invisible inside a big span.
- **Expecting traces for everything** while sampling at 1%.

## Interview angle

> **What is a span?** A timed, named operation in a trace with attributes, status and a parent reference.
>
> **How do traces help find performance problems?** The waterfall shows where time is spent per request, revealing slow dependencies, sequential calls, N+1 queries and retries.
>
> **How do you trace asynchronous messaging?** Propagate context in message headers; the consumer span continues the trace or links to it.

## My notes

<p class="empty">Nothing here yet.</p>

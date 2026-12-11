---
layout: concept
track: conc
n: 19
slug: reactive
title: "Reactive Programming & When You Still Need It"
gist: "Non-blocking streams with backpressure (Reactor, WebFlux): powerful for streaming and extreme concurrency, but virtual threads cover most cases."
layers: [service, controller]
permalink: /conc/reactive/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Before virtual threads, scaling a service that waits a lot on I/O meant not blocking threads at all. **Reactive programming** does that: instead of calling a method and waiting, you describe a pipeline of operations on a stream of future values (`Mono` for one, `Flux` for many), and a small number of event-loop threads drive it as data arrives.

It works, and it brings real strengths: **backpressure** built in, natural streaming, and very efficient use of threads. It also brings costs: a different programming style, harder debugging and stack traces, and a requirement that *everything* in the path is non-blocking. Java 21's virtual threads removed the main reason most teams adopted it.

**Words you'll meet below**

- **Reactive Streams**: the standard interfaces (`Publisher`, `Subscriber`) for asynchronous streams with backpressure.
- **Project Reactor**: the reactive library behind Spring WebFlux; `Mono` (0 or 1 items) and `Flux` (0 to N).
- **Non-blocking I/O**: I/O that returns immediately and notifies when data is ready.
- **Event loop**: a few threads handling many connections by reacting to events.
- **Backpressure**: subscribers telling publishers how much they can handle.
- **R2DBC**: the non-blocking alternative to JDBC.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Reactive systems grew from the Reactive Manifesto, RxJava, Akka and Node.js's event loop. They remain the right tool for streaming (server-sent events, websockets, Kafka pipelines) and gateways handling huge numbers of connections. For request-response services that call databases and APIs, virtual threads now offer similar scalability with plain code.

**In this track.** Reactive code solves the same problem as [virtual threads]({{ site.baseurl }}/conc/virtual-threads/) and [`CompletableFuture`]({{ site.baseurl }}/conc/completable-future/), with built-in [backpressure]({{ site.baseurl }}/conc/pool-sizing/). Its event loops must never block, a stricter version of the [fork-join]({{ site.baseurl }}/conc/fork-join/) rule.

**Where it shows up.** Spring WebFlux and Spring Cloud Gateway, `WebClient` (see [HTTP clients]({{ site.baseurl }}/boot/http-clients/)), streaming endpoints, and reactive Kafka or MongoDB drivers. The [request lifecycle]({{ site.baseurl }}/boot/dispatcher-servlet/) page compares MVC and WebFlux.

</details>

## The idea

- Nothing happens until something **subscribes**; operators (`map`, `flatMap`, `filter`, `zip`, `retryWhen`, `timeout`) build a pipeline.
- `flatMap` runs inner publishers concurrently (with a concurrency limit); `concatMap` keeps order.
- **Never block** in a reactive pipeline; wrap unavoidable blocking calls with `subscribeOn(Schedulers.boundedElastic())`.
- **Choose reactive when:** streaming data, very high connection counts (gateways), or an already non-blocking stack end to end. **Choose MVC with virtual threads when:** typical CRUD and integration services using JDBC/JPA.
- Mixing models (a reactive controller calling blocking JPA) gets the costs of both.

## In code

```java
@RestController
class PriceStreamController {
    @GetMapping(value = "/prices/{sku}/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    Flux<Price> stream(@PathVariable String sku) {
        return Flux.interval(Duration.ofSeconds(1))
                   .flatMap(t -> pricing.current(sku))          // Mono<Price> from a non-blocking client
                   .distinctUntilChanged();
    }
}

Mono<ProductPage> page(String sku) {
    return Mono.zip(pricing.current(sku), inventory.stock(sku), reviews.top(sku))
               .map(t -> new ProductPage(t.getT1(), t.getT2(), t.getT3()))
               .timeout(Duration.ofSeconds(2))
               .onErrorResume(e -> Mono.just(ProductPage.fallback(sku)));
}

// the same aggregation with virtual threads, as plain blocking code
ProductPage pageBlocking(String sku) { /* structured concurrency or three futures, see the other pages */ }
```

## Pitfalls & production gotchas

- **Blocking calls on event-loop threads** (JDBC, `Thread.sleep`, a blocking SDK) freeze the whole server. BlockHound detects them in tests.
- **Nothing subscribed** means nothing runs; a `Mono` returned and ignored is a silent no-op.
- **Lost context**: MDC and security context need Reactor's context propagation.
- **Debugging:** stack traces show operator internals; use `checkpoint()` and Reactor's debug agent.
- **Team cost:** the learning curve is real; adopt it for a clear reason.

## Interview angle

> **What problem does reactive programming solve?** High concurrency with few threads by never blocking, plus streaming with backpressure.
>
> **Do virtual threads make reactive obsolete?** For typical request-response services mostly yes; reactive still shines for streaming, gateways and backpressure-heavy pipelines.
>
> **What's the cardinal rule of reactive code?** Never block an event-loop thread.

## My notes

<p class="empty">Nothing here yet.</p>

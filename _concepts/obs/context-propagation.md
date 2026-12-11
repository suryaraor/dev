---
layout: concept
track: obs
n: 3
slug: context-propagation
title: "Context Propagation: MDC, Trace IDs & Async Code"
gist: "Carry request context (trace ids, tenant, user) across threads, HTTP calls and Kafka messages so every log line and span is connected."
layers: [filter, service]
permalink: /obs/context-propagation/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A trace id is only useful if it follows the request everywhere: into every log line, across the thread pool that runs an async step, through the HTTP call to inventory, and through the Kafka message that triggers invoicing. Lose it anywhere and the story breaks into disconnected fragments.

Within a thread, SLF4J's **MDC** and OpenTelemetry's **context** hold the current values. Across threads, the context must be **captured and restored** explicitly, because thread pools reuse threads. Across processes, it travels in **headers**: the W3C `traceparent` header for HTTP, and Kafka record headers for messaging. Spring's Micrometer Observation and context-propagation library handle most of this, if you use the managed beans and know where the gaps are.

**Words you'll meet below**

- **MDC**: per-thread key-value map added to log lines.
- **W3C Trace Context**: the standard `traceparent` and `tracestate` HTTP headers.
- **Baggage**: user-defined key-values propagated with the trace (`baggage` header).
- **Context propagation library**: Micrometer's mechanism to capture and restore thread-local state.
- **`ContextPropagatingTaskDecorator`**: wraps executor tasks to carry context to worker threads.
- **Instrumented client**: an HTTP or Kafka client built from Spring's auto-configured builders, so headers are added.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Before W3C Trace Context (2020), each vendor had its own headers (B3 from Zipkin, X-Amzn-Trace-Id, uber-trace-id). Standardisation lets mixed stacks (Java, Node, Go, proxies, cloud load balancers) share one trace. Virtual threads and scoped values change how context is held within the JVM, but propagation across boundaries stays the same.

**In this track.** It makes [distributed tracing]({{ site.baseurl }}/obs/distributed-tracing/) and [structured logs]({{ site.baseurl }}/obs/structured-logging/) work end to end. Async execution is covered in the concurrency track, for example [executors]({{ site.baseurl }}/conc/executors/) and [scoped values]({{ site.baseurl }}/conc/scoped-values/); Kafka headers in [Spring for Apache Kafka]({{ site.baseurl }}/kafka/spring-kafka/).

**Where it shows up.** Logs without trace ids in `@Async` methods, traces that end at the Kafka producer, and "the consumer's logs have a different trace id".

</details>

## The idea

- **Use Spring-built clients**: inject `RestClient.Builder`, `WebClient.Builder` and the auto-configured `KafkaTemplate` so they're instrumented; `new RestTemplate()` isn't.
- **Executors**: decorate with `ContextPropagatingTaskDecorator` (Boot applies it to its auto-configured executor when configured), or wrap with `Context.taskWrapping` from OpenTelemetry.
- **Kafka**: enable observation on templates and listener containers so `traceparent` goes into record headers and consumers continue the trace.
- **Baggage** for small cross-cutting values (tenant id) that should be in every service's logs; allow-list which baggage fields go to MDC.
- **Don't put secrets in baggage**; it travels to every downstream service, including third parties if you're careless.

## In code

```properties
spring.kafka.template.observation-enabled=true
spring.kafka.listener.observation-enabled=true
management.tracing.baggage.remote-fields=tenant.id
management.tracing.baggage.correlation.fields=tenant.id    # copied into MDC for logs
```

```java
@Configuration
class AsyncConfig {
    @Bean
    ThreadPoolTaskExecutor applicationTaskExecutor() {
        var ex = new ThreadPoolTaskExecutor();
        ex.setCorePoolSize(8);
        ex.setTaskDecorator(new ContextPropagatingTaskDecorator());   // trace id and MDC follow the task
        return ex;
    }
}

@Service
class InventoryClient {
    private final RestClient http;
    InventoryClient(RestClient.Builder builder) {                       // instrumented builder: adds traceparent
        this.http = builder.baseUrl("http://inventory").build();
    }
}
```

```text
traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01
             ver-trace id (16 bytes)---------------parent span id-flags (01 = sampled)
baggage: tenant.id=acme-eu
```

## Pitfalls & production gotchas

- **Hand-built clients** without instrumentation, breaking traces at that hop.
- **Raw `Executors.newFixedThreadPool`** or `CompletableFuture.supplyAsync` on the common pool, losing context.
- **MDC leaking** between requests on pooled threads when values aren't cleared.
- **Kafka observation disabled**, so producer and consumer traces never connect.
- **Large or sensitive baggage** propagated everywhere.

## Interview angle

> **How does a trace id get from one service to another?** In headers: W3C `traceparent` for HTTP, record headers for Kafka, added by instrumented clients and read by instrumented servers and consumers.
>
> **Why do logs lose the trace id in async code?** Context lives in thread-locals; tasks on other threads need the context captured and restored, for example with a task decorator.
>
> **What is baggage?** Key-values propagated alongside the trace to all downstream services, useful for cross-cutting identifiers like tenant id.

## My notes

<p class="empty">Nothing here yet.</p>

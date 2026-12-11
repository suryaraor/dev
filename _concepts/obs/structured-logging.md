---
layout: concept
track: obs
n: 2
slug: structured-logging
title: "Structured Logging in Spring Boot"
gist: "Log JSON events with consistent fields, sensible levels and no sensitive data, so logs can be searched and aggregated, not just read."
layers: [service, container]
permalink: /obs/structured-logging/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A log line like `Order 981 failed for customer 42 because payment declined` is readable for a human but hard for a machine: to count declines per hour you'd write a fragile regex. **Structured logging** emits each event as JSON with named fields: `{"message":"Payment declined","order.id":"981","customer.id":"42","reason":"insufficient_funds"}`. Log platforms can then filter, group and graph on any field.

Spring Boot 3.4 added built-in **structured logging** with ECS (Elastic), GELF and Logstash formats. Combined with tracing, each line automatically carries `trace.id` and `span.id`, linking logs to the request that produced them. The rest is discipline: the right levels, useful context, no secrets or personal data, and not logging the same failure five times.

**Words you'll meet below**

- **Structured log**: an event with named fields, typically JSON.
- **Log level**: ERROR, WARN, INFO, DEBUG, TRACE.
- **SLF4J / Logback**: the logging facade and default backend in Spring Boot.
- **MDC**: Mapped Diagnostic Context, per-thread key-values added to every log line.
- **Fluent logging API**: SLF4J 2's `log.atInfo().addKeyValue(...)` for structured fields.
- **ECS**: Elastic Common Schema, a standard set of field names.
- **Log shipping**: collecting stdout logs and sending them to a backend.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Twelve-factor apps log to stdout as an event stream; the platform collects them. JSON logs with common schemas (ECS, OpenTelemetry log data model) make logs queryable alongside metrics and traces.

**In this track.** Logs carry ids from [tracing]({{ site.baseurl }}/obs/distributed-tracing/) and [context propagation]({{ site.baseurl }}/obs/context-propagation/); they're collected by [log pipelines]({{ site.baseurl }}/obs/log-pipelines/) and correlated in [correlating signals]({{ site.baseurl }}/obs/correlating-signals/). Avoiding sensitive data links to [secrets management]({{ site.baseurl }}/sec/secrets-management/).

**Where it shows up.** Kibana or Grafana Loki searches during incidents, log volume bills, GDPR reviews of log content, and noisy ERROR logs nobody reads.

</details>

## The idea

- **JSON to stdout** in containers; human-readable format locally.
- **Levels with meaning**: ERROR = needs attention (someone may be paged), WARN = unexpected but handled, INFO = significant business or lifecycle events, DEBUG = diagnostic detail off by default.
- **Log once** where an exception is handled, with the stack trace; don't log and rethrow at every layer.
- **Key-value fields** for identifiers (order id, tenant, sku), not string concatenation.
- **Never log** passwords, tokens, full card numbers or unnecessary personal data; mask at the source.
- **Change levels at runtime** via Actuator's `loggers` endpoint for targeted debugging.
- **Sample or rate-limit** very chatty logs.

## In code

```properties
# application-prod.properties
logging.structured.format.console=ecs
logging.structured.ecs.service.name=orders
logging.structured.ecs.service.environment=prod
logging.level.root=INFO
logging.level.com.acme=INFO
```

```java
@Slf4j
@Service
class PaymentService {
    Receipt charge(Order order) {
        try {
            Receipt r = gateway.charge(order.total(), order.paymentToken());
            log.atInfo().setMessage("Payment captured")
               .addKeyValue("order.id", order.id())
               .addKeyValue("amount", order.total())
               .addKeyValue("provider.ref", r.reference())
               .log();
            return r;
        } catch (PaymentDeclinedException e) {
            log.atWarn().setMessage("Payment declined")
               .addKeyValue("order.id", order.id())
               .addKeyValue("reason", e.reason())          // no card details
               .log();
            throw e;
        }
    }
}
```

```json
{"@timestamp":"2026-12-10T14:05:11.482Z","log.level":"WARN","message":"Payment declined",
 "service.name":"orders","service.environment":"prod","trace.id":"4bf92f3577b34da6a3ce929d0e0e4736",
 "span.id":"00f067aa0ba902b7","order.id":"981","reason":"insufficient_funds","log.logger":"com.acme.PaymentService"}
```

## Pitfalls & production gotchas

- **Logging the same exception at every layer**, multiplying noise and cost.
- **ERROR for expected business outcomes** (declined payments), making real errors invisible.
- **Sensitive data in logs**, a compliance and security incident in itself.
- **String concatenation** in disabled DEBUG logs wasting CPU (use parameters or the fluent API).
- **Multi-line plain-text stack traces** split into separate events by the collector.

## Interview angle

> **Why structured logging?** Fields can be filtered, aggregated and correlated reliably by machines, instead of parsing free text.
>
> **How do you choose log levels?** ERROR for problems needing attention, WARN for handled anomalies, INFO for significant events, DEBUG for diagnostics normally off.
>
> **What should never appear in logs?** Secrets, credentials, tokens, full payment data, and personal data beyond what's necessary and permitted.

## My notes

<p class="empty">Nothing here yet.</p>

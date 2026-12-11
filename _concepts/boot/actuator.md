---
layout: concept
track: boot
n: 18
slug: actuator
title: "Actuator, Health & Metrics"
gist: "Built-in endpoints that tell you, and Kubernetes, whether the app is alive, ready and healthy, and expose its metrics."
layers: [container]
permalink: /boot/actuator/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Once your application is running in production, you need to ask it questions. Is it up? Can it reach its database? How many requests per second is it serving, and how slow are they? Which configuration is it actually using?

**Spring Boot Actuator** adds endpoints that answer these questions: `/actuator/health`, `/actuator/metrics`, `/actuator/info` and more. Kubernetes uses the health endpoints to decide whether to send traffic to a pod or restart it, and monitoring systems scrape the metrics endpoint to draw dashboards and fire alerts.

**Words you'll meet below**

- **Endpoint**: one Actuator feature exposed over HTTP, such as `/actuator/health`.
- **Liveness / readiness**: "is the process healthy or should it be restarted?" / "can it take traffic right now?"
- **Health indicator**: a check that contributes to health, such as database or disk space.
- **Micrometer**: the metrics library behind Actuator, a vendor-neutral facade for Prometheus, Datadog and others.
- **Observation**: Micrometer's single API that produces metrics and traces together.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** You can't operate what you can't see. Health checks, metrics, logs and traces are the pillars of observability, and Kubernetes probes made health endpoints mandatory for cloud-native apps. Micrometer is to metrics what SLF4J is to logging. Observability is a full track on the roadmap.

**In this track.** Actuator arrives through a starter and [auto-configuration]({{ site.baseurl }}/boot/auto-configuration/); every health indicator is a bean. Its `/conditions`, `/beans`, `/env` and `/configprops` endpoints are the best debugging view of the container, its [config]({{ site.baseurl }}/boot/externalized-config/) and [profiles]({{ site.baseurl }}/boot/profiles/). Probes interact with [graceful shutdown]({{ site.baseurl }}/boot/packaging-startup/).

**Where it shows up.** Kubernetes probes, Prometheus and Grafana dashboards, alerting on latency and error rates, and the first five minutes of any incident.

</details>

## The idea

- Add `spring-boot-starter-actuator`. Only `health` is exposed over HTTP by default.
- Expose more with `management.endpoints.web.exposure.include`. Prefer a separate management port that isn't public.
- On Kubernetes, Boot enables `/actuator/health/liveness` and `/actuator/health/readiness` groups.
- Keep **external dependencies out of liveness**: if the database is down, restarting your pod won't fix it. Put them in readiness, if anywhere.
- Add `micrometer-registry-prometheus` for `/actuator/prometheus`; add tracing with `micrometer-tracing` and an OpenTelemetry bridge.

## In code

```yaml
management:
  server:
    port: 8081                       # not exposed through the public ingress
  endpoints:
    web:
      exposure:
        include: health, info, prometheus
  endpoint:
    health:
      probes:
        enabled: true
      show-details: when-authorized
  metrics:
    tags:
      application: shop
```

```java
@Component
class PaymentGatewayHealth implements HealthIndicator {
    public Health health() {
        return gateway.ping() ? Health.up().build()
                              : Health.down().withDetail("gateway", "unreachable").build();
    }
}

// a custom business metric
Counter placed = Counter.builder("orders.placed").tag("channel", "web").register(registry);
placed.increment();
```

```yaml
# Kubernetes
livenessProbe:  { httpGet: { path: /actuator/health/liveness,  port: 8081 } }
readinessProbe: { httpGet: { path: /actuator/health/readiness, port: 8081 } }
```

## Pitfalls & production gotchas

- **Exposing everything publicly.** `/env`, `/heapdump` and `/configprops` can leak secrets. Restrict exposure and secure the management port.
- **Database in the liveness probe.** A database blip makes Kubernetes restart every pod at once, turning a short outage into a long one.
- **High-cardinality tags.** Tagging a metric with user id or full URL creates millions of time series and can take down your metrics system.
- **Slow health checks** time out probes; keep them cheap.

## Interview angle

> **Liveness vs readiness?** Liveness failing means restart me; readiness failing means stop sending me traffic for now.
>
> **What is Micrometer?** A vendor-neutral metrics facade; Actuator uses it to publish to Prometheus, Datadog and others.
>
> **Which Actuator endpoints are risky to expose?** `env`, `configprops`, `heapdump`, `threaddump`, `loggers` (it can change log levels) and `shutdown`.

## My notes

<p class="empty">Nothing here yet.</p>

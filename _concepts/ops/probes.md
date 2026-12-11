---
layout: concept
track: ops
n: 7
slug: probes
title: "Health Probes & Graceful Shutdown"
gist: "Liveness restarts stuck containers, readiness gates traffic, startup protects slow boots; graceful shutdown finishes in-flight requests before exit."
layers: [container, controller]
permalink: /ops/probes/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Kubernetes needs to know two different things about your pod: "is it alive, or should I restart it?" and "should I send it traffic right now?". These are **liveness** and **readiness** probes, and confusing them causes outages. A liveness probe that checks the database will, during a database blip, restart every pod in the fleet, making things much worse.

Spring Boot Actuator exposes separate endpoints for both, tied to the application's lifecycle. Combine them with a **startup probe** for slow JVM boots and **graceful shutdown** (stop accepting new requests, finish in-flight ones, then exit) and deployments become invisible to users.

**Words you'll meet below**

- **Liveness probe**: failing means "restart this container".
- **Readiness probe**: failing means "remove from load balancing for now".
- **Startup probe**: holds off liveness checks until the app has started.
- **Availability state**: Spring Boot's `LivenessState` and `ReadinessState`.
- **Graceful shutdown**: draining in-flight requests on SIGTERM.
- **`terminationGracePeriodSeconds`**: how long Kubernetes waits before SIGKILL.
- **preStop hook**: a command or sleep run before SIGTERM is sent.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Health checks are a universal load-balancer concept; Kubernetes split them into liveness, readiness and startup. Spring Boot 2.3 added availability states and probe groups specifically for Kubernetes.

**In this track.** Probes are part of the [Deployment]({{ site.baseurl }}/ops/kubernetes-basics/) spec and gate [rolling updates]({{ site.baseurl }}/ops/deployment-strategies/); startup time depends on [the JVM in containers]({{ site.baseurl }}/ops/jvm-in-containers/). On the Spring side, see [Actuator]({{ site.baseurl }}/boot/actuator/) and [packaging and startup]({{ site.baseurl }}/boot/packaging-startup/).

**Where it shows up.** CrashLoopBackOff from aggressive liveness probes, 502s during deployments, cascading restarts during dependency outages, and slow-starting services never becoming ready.

</details>

## The idea

- **Liveness checks only the process itself** (is the app responsive?), never external dependencies.
- **Readiness can include critical dependencies** sparingly, so a pod that can't serve is taken out of rotation, but be careful: if all pods depend on one database, all become unready together.
- **Startup probe** with a generous window (for example up to 2 minutes) so liveness doesn't kill a booting JVM.
- **Graceful shutdown:** `server.shutdown=graceful`, a timeout shorter than `terminationGracePeriodSeconds`, and a short preStop sleep so load balancers stop routing before the app stops accepting.
- **Probe on the management port** if you separate it, and keep probes cheap.

## In code

```yaml
# application.yaml
server:
  shutdown: graceful
spring:
  lifecycle:
    timeout-per-shutdown-phase: 20s
management:
  endpoint:
    health:
      probes: { enabled: true }
      group:
        readiness: { include: "readinessState,db" }    # liveness stays process-only
  server: { port: 8081 }
```

```yaml
# container spec
ports: [{ containerPort: 8080 }, { name: mgmt, containerPort: 8081 }]
startupProbe:
  httpGet: { path: /actuator/health/liveness, port: mgmt }
  periodSeconds: 5
  failureThreshold: 24          # up to 2 minutes to start
livenessProbe:
  httpGet: { path: /actuator/health/liveness, port: mgmt }
  periodSeconds: 10
  failureThreshold: 3
readinessProbe:
  httpGet: { path: /actuator/health/readiness, port: mgmt }
  periodSeconds: 5
  failureThreshold: 2
lifecycle:
  preStop: { sleep: { seconds: 5 } }   # let endpoints and load balancers catch up
terminationGracePeriodSeconds: 35
```

## Pitfalls & production gotchas

- **Database checks in liveness**, restarting the fleet during a database incident.
- **No startup probe**, so slow starts are killed in a loop.
- **No graceful shutdown or preStop delay**, causing 502s and dropped requests on every deploy.
- **Grace period shorter than the shutdown timeout**, so SIGKILL cuts off draining.
- **Expensive health checks** run every few seconds by many pods.

## Interview angle

> **Liveness vs readiness?** Liveness failing restarts the container; readiness failing removes it from traffic without restarting.
>
> **Should a liveness probe check the database?** No; a database outage would restart all pods without fixing anything. Keep liveness about the process itself.
>
> **How do you avoid dropped requests during deployments?** Readiness-gated rolling updates, graceful shutdown, a preStop delay, and a termination grace period longer than the shutdown timeout.

## My notes

<p class="empty">Nothing here yet.</p>

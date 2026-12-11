---
layout: concept
track: sd
n: 4
slug: load-balancing
title: "Load Balancing"
gist: "Spread requests across healthy instances at layer 4 or layer 7, with health checks, sensible algorithms and connection draining."
layers: [container, filter]
permalink: /sd/load-balancing/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A **load balancer** sits in front of a group of instances, distributes requests among them, and stops sending traffic to unhealthy ones. It's what makes horizontal scaling and zero-downtime deployments work.

Load balancers operate at different layers. **Layer 4** balancers route TCP or UDP connections by address and port: fast and protocol-agnostic. **Layer 7** balancers understand HTTP: they route by path or header, terminate TLS, retry, and apply rate limits. Real systems have several layers: DNS or anycast across regions, a cloud load balancer at the edge, an ingress or gateway, and client-side balancing between services.

**Words you'll meet below**

- **L4 / L7 load balancing**: transport level / application (HTTP) level.
- **Round robin / least connections / weighted**: distribution algorithms.
- **Consistent hashing**: mapping keys to nodes so few keys move when nodes change.
- **Health check**: probing instances to remove unhealthy ones.
- **Connection draining**: letting in-flight requests finish before removing an instance.
- **Global server load balancing (GSLB)**: routing users to regions via DNS or anycast.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Hardware load balancers gave way to software (HAProxy, NGINX, Envoy) and managed cloud balancers. Service meshes and gRPC clients do client-side balancing between services.

**In this track.** Balancers front [stateless services]({{ site.baseurl }}/sd/scalability-basics/), route between regions in [multi-region designs]({{ site.baseurl }}/sd/multi-region/), and use consistent hashing like [sharding]({{ site.baseurl }}/sd/sharding/). Kubernetes networking is in [the ops track]({{ site.baseurl }}/ops/k8s-networking/); gateways in [API gateway]({{ site.baseurl }}/micro/api-gateway/).

**Where it shows up.** Cloud load balancer configs, ingress controllers, uneven load across pods, and 502s during deployments.

</details>

## The idea

- **Least connections or least outstanding requests** usually beat round robin for uneven request costs.
- **Health checks** aligned with readiness; remove instances quickly, add them back carefully.
- **Draining** on deployments and scale-down.
- **Timeouts and retries** at the balancer configured consistently with services (avoid retry storms).
- **Long-lived connections** (HTTP/2, gRPC, WebSockets) need L7 or client-side balancing, or load stays uneven.
- **Consistent hashing** when requests for the same key should hit the same node (caches, partitions).

## In code

```text
Request path for shop.acme.com
DNS (latency-based) -> region us-east
  -> Cloud L7 load balancer (TLS, WAF)
     -> Ingress / Gateway (path routing: /api/orders -> orders)
        -> Kubernetes Service -> orders pods (readiness-gated)
           -> orders calls inventory via client-side balancing (gRPC, round robin over endpoints)
```

```yaml
# Envoy-style cluster settings (conceptual)
lb_policy: LEAST_REQUEST
health_checks:
  - http_health_check: { path: /actuator/health/readiness }
    interval: 5s
    unhealthy_threshold: 2
    healthy_threshold: 3
outlier_detection:
  consecutive_5xx: 5
  base_ejection_time: 30s
```

## Pitfalls & production gotchas

- **Uneven load with long-lived connections** balanced only at connect time.
- **Health checks too shallow** (process up, app broken) or too deep (dependency checks ejecting all instances).
- **Retries at every layer**, multiplying load during incidents.
- **No draining**, dropping requests on deploys.

## Interview angle

> **L4 vs L7 load balancing?** L4 routes connections by IP and port; L7 understands HTTP and can route by path or header, terminate TLS and retry.
>
> **Which algorithm would you use?** Least outstanding requests for varied request costs; consistent hashing when key affinity matters.
>
> **Why is gRPC load balancing tricky?** HTTP/2 multiplexes many requests on one long-lived connection, so connection-level balancing sends everything to one instance.

## My notes

<p class="empty">Nothing here yet.</p>

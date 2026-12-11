---
layout: concept
track: micro
n: 7
slug: service-discovery
title: "Service Discovery & Load Balancing"
gist: "How services find healthy instances of each other as they scale and move: DNS in Kubernetes, registries like Eureka, and client-side balancing."
layers: [client, container]
permalink: /micro/service-discovery/
---

<div class="intro" markdown="1">

**New to this? Start here.**

In a cloud environment, service instances come and go: autoscaling adds pods, deploys replace them, failures restart them on other machines. Hard-coding addresses doesn't work. **Service discovery** answers "where are the healthy instances of the inventory service right now?".

In **Kubernetes**, it's built in: each service gets a stable DNS name (`inventory.shop.svc.cluster.local`) and a virtual IP that balances across ready pods. Outside Kubernetes, services register with a **registry** (Eureka, Consul) and clients look them up, often balancing requests themselves.

**Words you'll meet below**

- **Service registry**: a database of service instances and their addresses (Eureka, Consul).
- **Server-side discovery**: a load balancer or proxy finds the instance (Kubernetes Services).
- **Client-side discovery**: the client looks up instances and picks one (Spring Cloud LoadBalancer).
- **Health check / readiness**: whether an instance should receive traffic.
- **Load-balancing algorithm**: round robin, least requests, random, weighted.
- **DNS caching**: clients remembering resolved addresses, sometimes too long.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Netflix's Eureka and Ribbon defined client-side discovery for Spring Cloud. Kubernetes made platform-level discovery the default, and service meshes add smarter load balancing (per request, with retries and outlier detection). Many Spring Cloud discovery features are unnecessary on Kubernetes.

**In this track.** Discovery feeds the [API gateway]({{ site.baseurl }}/micro/api-gateway/) (`lb://` routes) and service clients; readiness comes from [Actuator health]({{ site.baseurl }}/boot/actuator/); the [service mesh]({{ site.baseurl }}/micro/service-mesh/) takes over balancing and retries. Long-lived HTTP/2 connections complicate balancing (see [gRPC]({{ site.baseurl }}/api/grpc/)).

**Where it shows up.** Kubernetes Service manifests, `spring-cloud-starter-kubernetes` or Eureka on VMs, and "traffic goes to a pod that's shutting down" issues during deploys.

</details>

## The idea

- **On Kubernetes**, call services by DNS name; don't add Eureka.
- **Readiness probes** decide whether a pod gets traffic; make them reflect the ability to serve (not deep dependency checks that cascade).
- **Graceful shutdown**: stop accepting new requests and finish in-flight ones before exiting (`server.shutdown=graceful`), and allow time for endpoints to update (a `preStop` sleep).
- **Client-side balancing** (Spring Cloud LoadBalancer) when you have a registry or need per-request balancing.
- **Connection reuse** can defeat balancing: a client with keep-alive connections may stick to a few pods; HTTP/1.1 pools spread across connections, gRPC needs L7 balancing.
- **JVM DNS cache**: set `networkaddress.cache.ttl` low (Java's default is 30 seconds without a security manager).

## In code

```yaml
# Kubernetes Service: stable name and virtual IP for ready pods
apiVersion: v1
kind: Service
metadata: { name: inventory, namespace: shop }
spec:
  selector: { app: inventory }
  ports: [ { port: 80, targetPort: 8080 } ]
```

```yaml
# application.yml of a caller
inventory:
  base-url: http://inventory.shop.svc.cluster.local
server:
  shutdown: graceful
spring:
  lifecycle:
    timeout-per-shutdown-phase: 20s
management:
  endpoint:
    health:
      probes:
        enabled: true                 # /actuator/health/liveness and /readiness
```

```java
// outside Kubernetes: client-side balancing via a registry
@Bean @LoadBalanced
RestClient.Builder lbBuilder() { return RestClient.builder(); }

RestClient inventory = lbBuilder.baseUrl("http://inventory").build();   // "inventory" resolved via the registry
```

## Pitfalls & production gotchas

- **Readiness checks that include every dependency**: one database blip marks all pods unready and the whole service disappears.
- **No graceful shutdown**, causing errors on every deploy.
- **Eureka on Kubernetes**, duplicating what the platform does and adding a failure point.
- **Sticky long-lived connections** concentrating load on a few pods after scaling up.
- **Hard-coded IPs** in configuration.

## Interview angle

> **How does service discovery work in Kubernetes?** Each Service gets a DNS name and virtual IP that routes to ready pods selected by labels.
>
> **Client-side vs server-side discovery?** The client queries a registry and balances itself, versus a load balancer or proxy doing it for the client.
>
> **Why do errors spike during deploys and how do you fix it?** Pods are killed while still receiving traffic or with in-flight requests; use readiness probes, graceful shutdown and a short pre-stop delay.

## My notes

<p class="empty">Nothing here yet.</p>

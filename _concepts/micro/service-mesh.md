---
layout: concept
track: micro
n: 19
slug: service-mesh
title: "Service Mesh"
gist: "A proxy beside every service that handles mTLS, retries, timeouts, traffic shifting and telemetry for service-to-service calls, outside your code."
layers: [client, container]
permalink: /micro/service-mesh/
---

<div class="intro" markdown="1">

**New to this? Start here.**

In a fleet of services, every team ends up implementing the same things in every service: TLS between services, retries, timeouts, load balancing, metrics for each call. In different languages and library versions, done slightly differently each time.

A **service mesh** moves these concerns into the infrastructure. A small proxy (usually **Envoy**) runs next to each service, or a per-node component in newer designs, and all traffic between services flows through these proxies. A **control plane** configures them centrally: encrypt everything with mTLS, retry this route twice, send 5% of traffic to the new version, record latency for every call.

**Words you'll meet below**

- **Data plane**: the proxies handling traffic.
- **Control plane**: the component configuring the proxies (Istio's istiod, Linkerd's control plane).
- **Sidecar**: a proxy container in the same pod as the service.
- **Ambient / sidecarless mode**: per-node proxies instead of one per pod.
- **mTLS**: mutual TLS between services, automated by the mesh.
- **Traffic shifting**: routing percentages of traffic to different versions.
- **Outlier detection**: ejecting unhealthy instances from load balancing.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Linkerd and Istio (both CNCF projects) are the main meshes; Cilium offers mesh features based on eBPF. Meshes trade operational complexity for consistency across languages; for small fleets, libraries and the platform's basics are often enough.

**In this track.** A mesh can take over [service discovery]({{ site.baseurl }}/micro/service-discovery/) balancing, [timeouts and retries]({{ site.baseurl }}/micro/timeouts-retries/), circuit-breaking-like [outlier detection]({{ site.baseurl }}/micro/circuit-breaker/), and [mTLS]({{ site.baseurl }}/sec/tls/). It complements, not replaces, the north-south [API gateway]({{ site.baseurl }}/micro/api-gateway/).

**Where it shows up.** Kubernetes platforms with many teams and languages, zero-trust security requirements, canary releases, and golden-signal metrics without code changes.

</details>

## The idea

- **Gains:** uniform mTLS and identity, per-request L7 load balancing, retries and timeouts as config, traffic splitting, consistent telemetry, authorization policies between services.
- **Costs:** operational complexity, extra latency per hop (small, but real), resource overhead, and debugging another layer.
- **Don't double up:** if the mesh retries, don't also retry in code on the same calls; agree which layer owns which policy.
- **Application still owns business-level resilience**: fallbacks, idempotency and timeouts that depend on business context.
- **Adopt when** you have many services, multiple languages, or strict zero-trust requirements; skip for a handful of Spring services.

## In code

```yaml
# Istio: timeout, retries and a 90/10 canary for the inventory service
apiVersion: networking.istio.io/v1
kind: VirtualService
metadata: { name: inventory }
spec:
  hosts: [ inventory ]
  http:
    - timeout: 1s
      retries: { attempts: 2, perTryTimeout: 400ms, retryOn: "connect-failure,reset,503" }
      route:
        - destination: { host: inventory, subset: v1 }
          weight: 90
        - destination: { host: inventory, subset: v2 }
          weight: 10
---
# require mTLS for all workloads in the namespace
apiVersion: security.istio.io/v1
kind: PeerAuthentication
metadata: { name: default, namespace: shop }
spec:
  mtls: { mode: STRICT }
```

## Pitfalls & production gotchas

- **Adopting a mesh for three services**, spending more time on the mesh than the product.
- **Retries in both the mesh and the app**, multiplying calls.
- **Startup ordering**: the app starts before its sidecar is ready and fails its first calls (use the mesh's hold-until-proxy-ready option).
- **Job pods** that never finish because the sidecar keeps running (native sidecar containers in recent Kubernetes fix this).
- **Assuming the mesh makes apps resilient**: it can't provide fallbacks or idempotency.

## Interview angle

> **What does a service mesh do?** Handles service-to-service networking (mTLS, retries, timeouts, load balancing, traffic shifting, telemetry) in proxies managed by a control plane, outside application code.
>
> **When would you not use one?** With few services, one language and a small team; libraries and platform features are simpler.
>
> **Gateway vs mesh?** A gateway manages north-south traffic into the system; a mesh manages east-west traffic between services.

## My notes

<p class="empty">Nothing here yet.</p>

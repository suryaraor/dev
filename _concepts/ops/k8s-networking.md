---
layout: concept
track: ops
n: 9
slug: k8s-networking
title: "Kubernetes Networking: Services, Ingress & Gateway API"
gist: "Services give pods stable names inside the cluster; Ingress or Gateway API routes external HTTP traffic with TLS; network policies restrict who can talk to whom."
layers: [container, filter]
permalink: /ops/k8s-networking/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Inside a cluster, every pod gets its own IP, but pods come and go. A **Service** provides a stable virtual IP and DNS name (`orders.shop.svc.cluster.local`) that load-balances across healthy pods. That's how services call each other.

From outside, HTTP traffic enters through an **Ingress** (the classic API, implemented by controllers like NGINX or cloud load balancers) or the newer **Gateway API**, which is more expressive (header-based routing, traffic splitting) and role-oriented. TLS terminates there, often with certificates from **cert-manager**. **NetworkPolicies** act as a firewall between pods, so a compromised pod can't reach everything.

**Words you'll meet below**

- **ClusterIP / NodePort / LoadBalancer**: Service types for internal, node-port and cloud load balancer access.
- **Cluster DNS**: names like `service.namespace.svc.cluster.local`.
- **Ingress / Ingress controller**: HTTP routing rules / the proxy that implements them.
- **Gateway API**: the successor to Ingress (`Gateway`, `HTTPRoute`).
- **cert-manager**: automates TLS certificates (for example from Let's Encrypt).
- **NetworkPolicy**: allowed traffic between pods and namespaces.
- **Headless service**: DNS returning pod IPs directly (for stateful sets and clients doing their own balancing).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The Ingress API stayed simple and leaned on controller-specific annotations; Gateway API (GA in 2023) standardises richer routing and is supported by most controllers and service meshes. The ingress-nginx project announced its retirement, pushing many teams to Gateway API implementations.

**In this track.** Services underpin [Kubernetes basics]({{ site.baseurl }}/ops/kubernetes-basics/); traffic splitting supports [canary releases]({{ site.baseurl }}/ops/deployment-strategies/). The microservices track covers the same ideas from the application's view: [API gateway]({{ site.baseurl }}/micro/api-gateway/), [service discovery]({{ site.baseurl }}/micro/service-discovery/) and [service mesh]({{ site.baseurl }}/micro/service-mesh/). TLS details are in [TLS]({{ site.baseurl }}/sec/tls/).

**Where it shows up.** Ingress YAML, DNS names in Spring configuration, 502s from misrouted paths, forwarded-header problems, and security reviews asking about east-west traffic.

</details>

## The idea

- **Services by DNS name** in config (`http://inventory.shop.svc.cluster.local` or just `http://inventory` within the namespace).
- **One entry point** (Ingress or Gateway) per domain, with TLS from cert-manager.
- **Forwarded headers:** set `server.forward-headers-strategy=framework` (or native) so Spring builds correct URLs and redirects behind the proxy.
- **Timeouts and body size** limits at the ingress aligned with the app.
- **Default-deny NetworkPolicies**, then allow what each service needs.
- **Gateway API** for new setups, especially if you need traffic splitting or header routing.

## In code

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata: { name: shop, namespace: shop }
spec:
  parentRefs: [{ name: public-gateway, namespace: infra }]
  hostnames: ["shop.acme.com"]
  rules:
    - matches: [{ path: { type: PathPrefix, value: /api/orders } }]
      backendRefs: [{ name: orders, port: 80 }]
    - matches: [{ path: { type: PathPrefix, value: / } }]
      backendRefs: [{ name: web, port: 80 }]
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: { name: orders-allow, namespace: shop }
spec:
  podSelector: { matchLabels: { app: orders } }
  policyTypes: [Ingress]
  ingress:
    - from:
        - namespaceSelector: { matchLabels: { kubernetes.io/metadata.name: infra } }   # the gateway
        - podSelector: { matchLabels: { app: checkout } }
      ports: [{ port: 8080 }]
```

```properties
# Spring Boot behind the gateway
server.forward-headers-strategy=framework
```

## Pitfalls & production gotchas

- **Wrong redirect URLs** (http instead of https, internal hostnames) without forwarded-header handling.
- **Ingress timeouts shorter than the app's**, producing 504s for slow but valid requests.
- **No NetworkPolicies**, so any pod can reach any database.
- **Exposing services with `LoadBalancer` type** one by one instead of a shared gateway.
- **Hard-coding pod IPs** or relying on them.

## Interview angle

> **How do pods find each other in Kubernetes?** Through Services, which provide stable virtual IPs and DNS names that load-balance across matching pods.
>
> **Ingress vs Gateway API?** Both route external HTTP traffic; Gateway API is the newer, more expressive, role-oriented standard with built-in traffic splitting and header matching.
>
> **What does a NetworkPolicy do?** It restricts which pods and namespaces may send traffic to selected pods, like a firewall inside the cluster.

## My notes

<p class="empty">Nothing here yet.</p>

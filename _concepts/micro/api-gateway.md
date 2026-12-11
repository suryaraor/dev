---
layout: concept
track: micro
n: 6
slug: api-gateway
title: "API Gateways & Backend for Frontend"
gist: "One entry point for clients that routes, authenticates, rate-limits and shapes traffic, without becoming a place for business logic."
layers: [client, filter]
permalink: /micro/api-gateway/
---

<div class="intro" markdown="1">

**New to this? Start here.**

With many services, clients shouldn't need to know every service's address, handle authentication with each, or make ten calls to render a page. An **API gateway** sits at the edge: clients talk only to it, and it routes each request to the right service.

Because all traffic passes through it, the gateway is also the natural place for **cross-cutting concerns**: TLS termination, token validation, rate limiting, CORS, request logging, and sometimes response aggregation. A **backend for frontend** (BFF) is a gateway tailored to one client type (the web app, the mobile app), shaping APIs for its screens.

**Words you'll meet below**

- **API gateway**: the single entry point routing client requests to services.
- **Routing predicate / filter**: a rule deciding where a request goes / a transformation applied on the way.
- **Edge concerns**: TLS, authentication, rate limits, CORS, logging.
- **BFF**: a backend for frontend, a gateway or service dedicated to one client.
- **Aggregation**: combining several service responses into one for the client.
- **Ingress**: Kubernetes' entry point for HTTP traffic, often a simpler alternative.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Options range from cloud-managed gateways (AWS API Gateway, Azure API Management) to self-hosted (Kong, Envoy-based gateways, Spring Cloud Gateway) and Kubernetes Ingress or Gateway API controllers. Netflix and SoundCloud popularised the BFF pattern.

**In this track.** The gateway is the [strangler facade]({{ site.baseurl }}/micro/decomposition/), enforces [rate limits]({{ site.baseurl }}/api/rate-limiting/) and relays tokens as a [BFF]({{ site.baseurl }}/sec/oauth2-login/), and locates services via [service discovery]({{ site.baseurl }}/micro/service-discovery/). East-west (service-to-service) traffic is the domain of the [service mesh]({{ site.baseurl }}/micro/service-mesh/).

**Where it shows up.** Spring Cloud Gateway projects, the `/api` entry point of the Vue frontend, partner API front doors, and canary routing during releases.

</details>

## The idea

- **Gateways handle edge concerns, not business logic.** Logic in the gateway becomes a shared bottleneck that every team must change.
- **Validate tokens at the gateway and again in services** (defence in depth); the gateway can reject garbage early.
- **One BFF per client type** if their needs differ a lot; otherwise one general gateway.
- **Aggregation** in a BFF is fine for screen-shaped responses; keep it thin, or use GraphQL.
- **High availability:** the gateway is on every request path; run several instances, keep it stateless, set timeouts on every route.

## In code

```yaml
spring:
  cloud:
    gateway:
      server:
        webmvc:
          routes:
            - id: orders
              uri: lb://orders                           # load-balanced via discovery
              predicates: [ "Path=/api/orders/**" ]
              filters:
                - StripPrefix=1
                - name: CircuitBreaker
                  args: { name: orders, fallbackUri: "forward:/fallback/orders" }
                - TokenRelay=
            - id: catalogue
              uri: lb://catalogue
              predicates: [ "Path=/api/products/**", "Method=GET" ]
              filters: [ StripPrefix=1 ]
```

```java
// a thin BFF endpoint shaping one screen
@GetMapping("/bff/order-page/{id}")
OrderPage page(@PathVariable String id) {
    var order = orders.get(id);
    var shipment = shipping.forOrder(id);                  // in parallel in practice, with timeouts
    return new OrderPage(order.id(), order.status(), order.total(), shipment.eta(), shipment.trackingUrl());
}
```

## Pitfalls & production gotchas

- **Business logic in the gateway** ("just add a discount rule here").
- **A single gateway team** becoming a bottleneck for every route change; use config-as-code owned by service teams.
- **No timeouts** on routes, so one slow service ties up gateway resources.
- **Trusting the gateway completely**, with services accepting any internal call.
- **Gateway as an aggregation monolith**, calling ten services per request.

## Interview angle

> **What does an API gateway do?** Provides a single entry point, routing requests to services and handling edge concerns like TLS, authentication, rate limiting and CORS.
>
> **What is a BFF?** A backend tailored to one frontend, shaping and aggregating APIs for its specific screens.
>
> **What shouldn't go in a gateway?** Business logic and domain rules.

## My notes

<p class="empty">Nothing here yet.</p>

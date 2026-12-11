---
layout: concept
track: api
n: 1
slug: rest-principles
title: "REST Principles & the Richardson Maturity Model"
gist: "Resources identified by URLs, manipulated through a uniform HTTP interface, stateless between requests."
layers: [client, controller]
permalink: /api/rest-principles/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**REST** is a style for designing web APIs, described by Roy Fielding in 2000. The core idea: everything your API exposes is a **resource** (an order, a customer, a list of invoices) with its own URL, and clients act on resources using the standard HTTP methods (`GET`, `POST`, `PUT`, `DELETE`) rather than inventing their own verbs.

Most "REST APIs" are really "JSON over HTTP", and that's fine. But knowing the actual principles (statelessness, uniform interface, cacheability) helps you make consistent decisions, and explains why some designs feel natural to clients and others fight the web.

**Words you'll meet below**

- **Resource**: anything with an identity your API exposes, addressed by a URL.
- **Representation**: a format of a resource sent over the wire, usually JSON.
- **Uniform interface**: using standard HTTP methods with consistent meaning for every resource.
- **Stateless**: each request carries everything needed; the server keeps no client session between requests.
- **Richardson Maturity Model**: levels 0 to 3 describing how fully an API uses HTTP.
- **HATEOAS**: hypermedia as the engine of application state, responses containing links to next actions.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** REST won over SOAP and XML-RPC because it reuses the web's infrastructure: URLs, caches, proxies, browsers. Its alternatives today are [gRPC]({{ site.baseurl }}/api/grpc/) for internal high-performance calls and [GraphQL]({{ site.baseurl }}/api/graphql/) for flexible client queries. Most public APIs (Stripe, GitHub, Twilio) are pragmatic REST.

**In this track.** This page sets the vocabulary. The rest of the track covers [HTTP semantics]({{ site.baseurl }}/api/http-semantics/), [status codes]({{ site.baseurl }}/api/status-codes/), [resource modelling]({{ site.baseurl }}/api/resource-modeling/), and the operational parts: [versioning]({{ site.baseurl }}/api/versioning/), [idempotency]({{ site.baseurl }}/api/idempotency/), [caching]({{ site.baseurl }}/api/http-caching/) and [OpenAPI]({{ site.baseurl }}/api/openapi/).

**Where it shows up.** Every Spring [REST controller]({{ site.baseurl }}/boot/rest-controllers/), every frontend calling a backend, and design reviews arguing about whether `/getOrders` is RESTful (it isn't).

</details>

## The idea

Richardson Maturity Model:

- **Level 0:** one endpoint, one method, actions in the body (`POST /api` with `{"action": "getOrder"}`). SOAP-style.
- **Level 1:** resources with their own URLs (`/orders/42`), but still one method for everything.
- **Level 2:** resources plus proper HTTP methods and status codes. **This is where most good APIs are.**
- **Level 3:** hypermedia: responses include links telling the client what it can do next.

Constraints that matter in practice:

- **Stateless:** no server-side session per client; authentication travels with each request (a token). This is what lets you scale horizontally.
- **Cacheable:** responses say whether they can be cached.
- **Uniform interface:** the same verbs mean the same thing everywhere.
- **Layered:** clients can't tell if they talk to the server, a cache or a gateway.

## In code

```http
GET /api/orders/42 HTTP/1.1
Accept: application/json
Authorization: Bearer eyJ...

HTTP/1.1 200 OK
Content-Type: application/json
ETag: "v7"
Cache-Control: private, max-age=0

{
  "id": 42,
  "status": "OPEN",
  "total": "64.92",
  "_links": {
    "self":   { "href": "/api/orders/42" },
    "pay":    { "href": "/api/orders/42/payment", "method": "POST" },
    "cancel": { "href": "/api/orders/42", "method": "DELETE" }
  }
}
```

The `_links` block (level 3, HAL style via Spring HATEOAS) is optional; many APIs stop at level 2 and document actions in OpenAPI instead.

## Pitfalls & production gotchas

- **Verbs in URLs** (`/createOrder`, `/orders/42/delete`) duplicate what HTTP methods already say.
- **Server-side sessions** for API clients tie them to one instance and break horizontal scaling.
- **Dogma.** Some operations don't map to CRUD; it's fine to model them as sub-resources or actions (see [resource modelling]({{ site.baseurl }}/api/resource-modeling/)).
- **Ignoring HTTP features** (caching, conditional requests) and rebuilding them in JSON.

## Interview angle

> **What makes an API RESTful?** Resources with URLs, a uniform interface of standard methods and status codes, statelessness, cacheability; optionally hypermedia.
>
> **What is the Richardson Maturity Model?** Levels from a single RPC endpoint (0), to resources (1), to HTTP verbs and codes (2), to hypermedia (3).
>
> **Why does statelessness matter?** Any instance can serve any request, so you can scale horizontally and recover from instance failure.

## My notes

<p class="empty">Nothing here yet.</p>

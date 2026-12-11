---
layout: concept
track: api
n: 4
slug: resource-modeling
title: "Resource Modelling & URL Design"
gist: "Nouns for resources, plural collections, shallow nesting, query parameters for filtering, and sub-resources for actions that aren't CRUD."
layers: [client, controller]
permalink: /api/resource-modeling/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Good URLs read like a map of your domain: `/customers/7/orders` is obviously customer 7's orders, `/orders?status=OPEN` is obviously the open ones. Clients can guess them, logs are readable, and gateways can route and secure by path.

**Resource modelling** is deciding what your resources are, how they relate, and how to express operations that aren't simple create-read-update-delete, like "cancel an order" or "send a password reset". The rules of thumb are simple; the judgement is in applying them to your domain.

**Words you'll meet below**

- **Collection**: a resource that contains others, such as `/orders`.
- **Item / instance**: one member, such as `/orders/42`.
- **Sub-resource**: a resource that belongs to another, such as `/orders/42/lines`.
- **Controller resource**: a resource representing an action, such as `/orders/42/cancellation`.
- **Path parameter vs query parameter**: identifies a resource / filters, sorts or shapes the result.
- **Slug**: a human-readable identifier in a URL.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** URL design is information architecture for machines. It reflects your domain model (domain-driven design's aggregates often map well to resources), and it outlives implementations: URLs end up in clients, bookmarks, docs and partner integrations, so changing them later is expensive.

**In this track.** It applies the [REST principles]({{ site.baseurl }}/api/rest-principles/) and [HTTP methods]({{ site.baseurl }}/api/http-semantics/). Filtering and sorting parameters connect to [pagination]({{ site.baseurl }}/api/pagination-filtering/); stable URLs matter for [versioning]({{ site.baseurl }}/api/versioning/) and [evolution]({{ site.baseurl }}/api/api-evolution/).

**Where it shows up.** `@RequestMapping` paths in [controllers]({{ site.baseurl }}/boot/rest-controllers/), API gateway routing rules, security rules by path, and OpenAPI tags.

</details>

## The idea

- **Nouns, plural:** `/orders`, `/orders/42`; not `/getOrder`.
- **Lowercase, hyphens:** `/shipping-methods`, not `/shippingMethods` or underscores.
- **Nest only for real containment**, and at most one level: `/customers/7/orders` is fine; `/customers/7/orders/42/lines/3/product` is not. Address items directly once you have their id (`/orders/42`).
- **Query parameters** for filtering, sorting, paging and field selection: `/orders?status=OPEN&sort=-createdAt`.
- **Actions that aren't CRUD:** model them as a sub-resource you create (`POST /orders/42/cancellation`, `POST /payments/9/refunds`) or, pragmatically, as `POST /orders/42/cancel`. Be consistent.
- **Ids:** opaque, stable, not sequential if guessing them matters (UUIDs or prefixed ids like `ord_8f3k2`).

## In code

```text
GET    /api/customers/7                    one customer
GET    /api/customers/7/orders?status=OPEN customer 7's open orders
POST   /api/orders                         create an order (server assigns id)
GET    /api/orders/42                      one order, addressed directly
PATCH  /api/orders/42                      change shipping address
POST   /api/orders/42/cancellation         cancel (an action modelled as a resource)
POST   /api/payments/9/refunds             create a refund for payment 9
GET    /api/orders?createdAfter=2026-12-01&sort=-createdAt&limit=20
```

## Pitfalls & production gotchas

- **Mirroring database tables** (`/order_line_items`) exposes internal structure; model what clients need.
- **Deep nesting** forces clients to know every parent id and creates many routes for the same thing.
- **Sequential ids in public URLs** let anyone enumerate your data; combine with proper authorisation either way.
- **Mixed conventions** (`/Orders`, `/order-lines`, `/customerAddress`) make APIs feel careless and are hard to secure by pattern.
- **Trailing slashes and case**: pick one form; Spring 6 no longer treats `/orders/` as `/orders`.

## Interview angle

> **How would you design URLs for orders and their lines?** `/orders`, `/orders/{id}`, `/orders/{id}/lines`, with filters as query parameters.
>
> **How do you model "cancel order" in REST?** As a state change (`PATCH` status), a sub-resource (`POST /orders/{id}/cancellation`), or pragmatically `POST /orders/{id}/cancel`.
>
> **Path parameter or query parameter?** Path to identify a resource; query to filter, sort, page or shape the response.

## My notes

<p class="empty">Nothing here yet.</p>

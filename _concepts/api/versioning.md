---
layout: concept
track: api
n: 8
slug: versioning
title: "API Versioning"
gist: "Version only for breaking changes, pick one scheme (usually the URL), and run old and new versions side by side during migration."
layers: [client, controller]
permalink: /api/versioning/
---

<div class="intro" markdown="1">

**New to this? Start here.**

APIs change. Most changes (adding a field, adding an endpoint) don't break anyone. Some do: renaming a field, changing a type, removing an endpoint, changing what a status means. Clients you don't control (mobile apps in users' pockets, partner integrations) can't all update on your schedule.

**Versioning** lets old and new contracts exist side by side: `/v1/orders` keeps working while `/v2/orders` has the new shape. The best strategy is to version rarely, by evolving compatibly most of the time, and to have a clear process for the breaking changes you can't avoid.

**Words you'll meet below**

- **Breaking change**: a change that makes existing clients fail or misbehave.
- **URI versioning**: the version in the path, such as `/v2/orders`.
- **Header / media-type versioning**: the version in a header or `Accept: application/vnd.acme.v2+json`.
- **Date-based versioning**: clients pin a dated version (Stripe's model).
- **Deprecation**: announcing that a version or field will be removed.
- **Sunset**: the date after which it stops working (the `Sunset` header, RFC 8594).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Every widely used API has had to answer this. Stripe pins each account to a dated version and translates internally; GitHub and many others use major versions in the URL or headers. The common lesson: breaking changes are expensive for everyone, so design to avoid them.

**In this track.** Versioning is the last resort after [compatible evolution]({{ site.baseurl }}/api/api-evolution/). Each version needs its own [OpenAPI]({{ site.baseurl }}/api/openapi/) contract. Stable [URLs]({{ site.baseurl }}/api/resource-modeling/) and tolerant [payloads]({{ site.baseurl }}/api/payload-design/) reduce how often you need it.

**Where it shows up.** Mobile apps that can't be force-upgraded, partner integrations, internal services in a microservice fleet (where consumer-driven contract tests help), and API gateways routing versions to different deployments.

</details>

## The idea

- **Choose one scheme.** URI versioning (`/v1`) is the most visible and easiest to route, cache and test; header versioning keeps URLs clean but is harder to use from a browser. Spring Framework 7 adds first-class API versioning support for either.
- **Major versions only**: `/v1`, `/v2`. Additive changes don't need a new version.
- **Run versions side by side**, sharing the service layer; translate at the edge (v1 DTOs mapped from the same domain objects).
- **Deprecate deliberately:** announce, add `Deprecation` and `Sunset` headers, monitor who still calls v1, contact them, then remove.
- **Internal APIs:** with consumer-driven contract tests, you can often evolve without versions at all.

## In code

```java
@RestController
@RequestMapping("/api/v1/orders")
class OrderControllerV1 {
    @GetMapping("/{id}")
    ResponseEntity<OrderV1> get(@PathVariable long id) {
        return ResponseEntity.ok()
                .header("Deprecation", "@1767225600")                            // RFC 9745 style date
                .header("Sunset", "Wed, 30 Jun 2027 00:00:00 GMT")
                .header("Link", "</api/v2/orders/" + id + ">; rel=\"successor-version\"")
                .body(OrderV1.from(service.find(id)));
    }
}

@RestController
@RequestMapping("/api/v2/orders")
class OrderControllerV2 {
    @GetMapping("/{id}")
    OrderV2 get(@PathVariable long id) { return OrderV2.from(service.find(id)); }   // same service, new shape
}
```

## Pitfalls & production gotchas

- **Versioning every small change** multiplies code paths to maintain and test.
- **Forked implementations** per version drift apart; keep one domain and map at the edge.
- **No usage data.** You can't retire v1 if you don't know who calls it; log client ids per version.
- **Silent breaking changes** within a version (changing a field's meaning) are worse than a new version.
- **Versioning the whole API** when one endpoint changed; per-resource versions can be acceptable.

## Interview angle

> **How would you version a REST API?** Avoid breaking changes; when needed, a major version in the URL (or header), both versions served from the same domain logic, with deprecation and sunset headers.
>
> **What counts as a breaking change?** Removing or renaming fields or endpoints, changing types or meanings, adding required inputs, tightening validation, changing error codes.
>
> **URI vs header versioning?** URI is explicit, cacheable and easy to route and test; headers keep URLs stable but are less visible.

## My notes

<p class="empty">Nothing here yet.</p>

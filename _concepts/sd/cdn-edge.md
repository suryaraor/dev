---
layout: concept
track: sd
n: 6
slug: cdn-edge
title: "CDNs & the Edge"
gist: "Serve static and cacheable content from locations near users, offload origin servers, and run light logic at the edge."
layers: [client, container]
permalink: /sd/cdn-edge/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A user in Sydney loading assets from a server in Virginia pays about 200 ms per round trip, several times over. A **content delivery network** (CDN) keeps copies of content at **edge** locations around the world, so most requests are answered nearby, quickly, without reaching your servers.

CDNs are obvious for static assets (JavaScript bundles, images, videos), but they also cache API responses that are public and cacheable, absorb traffic spikes and DDoS attacks, terminate TLS close to users, and increasingly run code at the edge for redirects, A/B routing, authentication checks and personalisation.

**Words you'll meet below**

- **CDN**: a network of edge servers caching content close to users.
- **Origin**: your servers, the source of truth for content.
- **Edge location / PoP**: a CDN point of presence.
- **Cache key**: what identifies a cached response (URL, some headers, query params).
- **Purge / invalidation**: removing content from CDN caches.
- **Origin shield**: an intermediate cache layer reducing origin load.
- **Edge functions**: code running at CDN locations.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** CDNs (Akamai from the late 1990s, then CloudFront, Cloudflare, Fastly) now carry a large share of internet traffic. Edge compute platforms let teams move simple logic closer to users.

**In this track.** CDNs extend [caching]({{ site.baseurl }}/sd/caching-strategies/) to the network edge, take load off [load balancers]({{ site.baseurl }}/sd/load-balancing/) and origins, and matter for [multi-region]({{ site.baseurl }}/sd/multi-region/) and [file storage]({{ site.baseurl }}/sd/file-storage/) designs. HTTP caching headers are in [HTTP caching]({{ site.baseurl }}/api/http-caching/); SPA asset deployment in [deploying the SPA]({{ site.baseurl }}/web/deploying-spa/).

**Where it shows up.** Frontend asset delivery, product images, video, public API responses, traffic spikes from marketing campaigns, and DDoS protection.

</details>

## The idea

- **Static assets**: content-hashed file names, cached for a year, `immutable`.
- **HTML and API responses**: cache only what's public; use short TTLs or `stale-while-revalidate`; include only necessary parts in the cache key.
- **Personalised content**: don't cache at the CDN, or split pages into a cacheable shell plus personalised API calls.
- **Images**: resize and convert at the edge (image CDNs).
- **Origin protection**: origin shield, request collapsing, only accept traffic from the CDN.
- **Purge on change** for content that can't wait for TTL.

## In code

```http
GET /api/products/TEA-001
200 OK
Cache-Control: public, max-age=60, stale-while-revalidate=300
Surrogate-Key: product-TEA-001 category-oolong
Vary: Accept-Encoding
```

```java
// tag responses so the CDN can purge by product when it changes
@GetMapping("/api/products/{sku}")
ResponseEntity<ProductView> product(@PathVariable String sku) {
    return ResponseEntity.ok()
        .cacheControl(CacheControl.maxAge(Duration.ofSeconds(60)).cachePublic().staleWhileRevalidate(Duration.ofMinutes(5)))
        .header("Surrogate-Key", "product-" + sku)
        .body(catalog.get(sku));
}

@TransactionalEventListener
void purge(ProductChanged e) { cdn.purgeByTag("product-" + e.sku()); }
```

## Pitfalls & production gotchas

- **Caching personalised or authenticated responses** publicly (data leaks).
- **Cache keys including every query parameter or cookie**, destroying hit ratio.
- **Origin reachable directly**, bypassing CDN protection.
- **Long TTLs without purge** on content that changes.

## Interview angle

> **What does a CDN do?** Caches content at edge locations near users to reduce latency and origin load, and protects origins from spikes and attacks.
>
> **Can you cache API responses at a CDN?** Yes, if they're public and tolerate short staleness; personalised responses shouldn't be cached there.
>
> **How do you update cached content?** Content-hashed URLs for assets; TTLs plus purge (by URL or tag) for dynamic content.

## My notes

<p class="empty">Nothing here yet.</p>

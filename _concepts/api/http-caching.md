---
layout: concept
track: api
n: 11
slug: http-caching
title: "HTTP Caching"
gist: "Cache-Control headers let browsers, CDNs and proxies reuse responses safely, cutting latency and load."
layers: [client, controller]
permalink: /api/http-caching/
---

<div class="intro" markdown="1">

**New to this? Start here.**

The fastest request is the one that never reaches your server. HTTP has a complete caching system built in: your response says how long it may be reused and by whom, and browsers, CDNs and proxies follow those instructions.

The main tool is the **`Cache-Control`** header. `max-age=3600` means "reuse this for an hour". `private` means "only the user's own browser may store it". `no-store` means "never store it". When a cached copy expires, the client can **revalidate** it cheaply with an ETag and get a `304 Not Modified` instead of the full body.

**Words you'll meet below**

- **`Cache-Control`**: the header controlling who may cache a response and for how long.
- **Fresh / stale**: within / past its allowed lifetime.
- **`public` / `private`**: any cache may store it / only the end user's browser.
- **`no-cache` vs `no-store`**: always revalidate before reuse / never store at all.
- **Revalidation**: asking the server whether a stale copy is still good (ETag or `Last-Modified`).
- **`Vary`**: which request headers make responses differ (such as `Accept-Encoding` or `Authorization`).
- **CDN**: a content delivery network, caching responses close to users.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** HTTP caching (RFC 9111) is why the web scales: CDNs like Cloudflare and CloudFront serve most static and much dynamic content without touching origin servers. Application-level caches ([Spring's cache abstraction]({{ site.baseurl }}/boot/caching/), Redis) sit behind it; HTTP caching is the outermost layer.

**In this track.** It relies on [safe methods]({{ site.baseurl }}/api/http-semantics/) (`GET`) and on ETags from [conditional requests]({{ site.baseurl }}/api/conditional-requests/). Getting `private` wrong is a security issue for anything behind authentication.

**Where it shows up.** Static assets of the Vue frontend (cache forever with hashed file names), public catalogue APIs behind a CDN, reference data endpoints, and the incident where a CDN cached one user's account page for everyone.

</details>

## The idea

Recipes:

| Content | Header |
|---|---|
| Hashed static assets (`app.3f9a2c.js`) | `public, max-age=31536000, immutable` |
| `index.html` of a single-page app | `no-cache` (always revalidate) |
| Public reference data | `public, max-age=300, stale-while-revalidate=60` |
| User-specific API responses | `private, no-cache` (plus ETag) or `no-store` |
| Sensitive data (tokens, personal data) | `no-store` |

- Only `GET` (and `HEAD`) responses are normally cached.
- `stale-while-revalidate` serves a slightly stale copy instantly while refreshing in the background.
- CDNs can use `s-maxage` for shared caches separately from `max-age` for browsers.
- Invalidation is hard; prefer short lifetimes or versioned URLs over purging.

## In code

```java
@GetMapping("/api/countries")
ResponseEntity<List<Country>> countries() {
    return ResponseEntity.ok()
            .cacheControl(CacheControl.maxAge(Duration.ofHours(1)).cachePublic().staleWhileRevalidate(Duration.ofMinutes(5)))
            .body(refData.countries());
}

@GetMapping("/api/me/orders")
ResponseEntity<List<OrderView>> myOrders() {
    return ResponseEntity.ok().cacheControl(CacheControl.noStore()).body(service.mine());
}
```

```yaml
# static resources served by Spring Boot
spring:
  web:
    resources:
      cache:
        cachecontrol:
          max-age: 365d
          cache-public: true
      chain:
        strategy:
          content:
            enabled: true          # content-hashed URLs, so long max-age is safe
```

## Pitfalls & production gotchas

- **Caching authenticated responses as `public`** lets a CDN serve one user's data to another.
- **Missing `Vary`** when responses differ by header (language, encoding) serves the wrong variant.
- **`no-cache` mistaken for "don't cache"**; it means "revalidate first". Use `no-store` for sensitive data.
- **Spring Security's defaults** add `Cache-Control: no-cache, no-store` to secured responses; override deliberately where caching is safe.
- **Long `max-age` on non-hashed files** means users keep old JavaScript after a deploy.

## Interview angle

> **`no-cache` vs `no-store`?** `no-cache` may store but must revalidate before use; `no-store` must not store at all.
>
> **How do you cache static frontend assets?** Content-hashed file names with a one-year `max-age` and `immutable`, and `no-cache` on `index.html`.
>
> **What's the risk of caching API responses at a CDN?** Serving private or per-user data to other users if `private`, `Vary` and authentication aren't handled correctly.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: sd
n: 15
slug: design-url-shortener
title: "Worked Design: URL Shortener"
gist: "A read-heavy key-value system: generate short unique codes, redirect with very low latency via caching, and count clicks asynchronously."
layers: [client, controller, service, db]
permalink: /sd/design-url-shortener/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A URL shortener turns `https://shop.acme.com/campaigns/winter-2026/oolong?utm_source=newsletter` into `acme.sh/k7Q2xZ` and redirects anyone who visits the short link. It's a classic design exercise because it's small enough to finish yet touches id generation, read-heavy scaling, caching, and analytics.

The shape: writes (creating links) are rare; reads (redirects) are very frequent and must be fast; click statistics are useful but can be slightly delayed. That points to a simple key-value lookup, heavily cached, with click events processed asynchronously.

**Words you'll meet below**

- **Short code**: the identifier in the short URL.
- **Base62**: encoding with digits and upper- and lowercase letters.
- **301 vs 302 redirect**: permanent (cacheable by browsers) / temporary (each visit hits you).
- **Custom alias**: a user-chosen code.
- **Click analytics**: counts by time, referrer, country, device.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Services like bit.ly handle billions of redirects; marketing teams rely on them for tracking. The same design applies to invite links, share links and QR codes.

**In this track.** It applies [estimation]({{ site.baseurl }}/sd/estimation/), [ID generation]({{ site.baseurl }}/sd/id-generation/), [caching]({{ site.baseurl }}/sd/caching-strategies/), [CDN and edge]({{ site.baseurl }}/sd/cdn-edge/) and [async processing]({{ site.baseurl }}/sd/async-queues/). Abuse prevention links to [rate limiting]({{ site.baseurl }}/api/rate-limiting/).

**Where it shows up.** Marketing campaign links, QR codes on packaging, invite and share links in apps.

</details>

## The idea

**Requirements**: create short links (optional custom alias, optional expiry); redirect quickly (p99 under 50 ms at the edge); click statistics within minutes; 100M redirects per day, 1M new links per day; links live for years.

**Estimates**: redirects about 1,200/s average, 10,000/s peak; creates about 12/s; storage 1M/day × 500 B ≈ 180 GB/year, trivial for a database; hot links fit in cache.

**Design**:

- **Create**: `POST /links` → generate a 7-character base62 code (62^7 ≈ 3.5 trillion), insert with a unique constraint; retry on collision. Random codes avoid enumeration.
- **Redirect**: `GET /{code}` → look up in Redis (then the database on a miss) → `302` with `Location`; use 302 if you need every click counted, 301 if not.
- **Edge**: popular links cached at the CDN or edge functions with short TTLs.
- **Clicks**: the redirect handler emits a click event (fire-and-forget to Kafka); consumers aggregate counts per link per hour.
- **Abuse**: rate-limit creation, scan destination URLs against malware lists, allow takedowns.

## In code

```java
@RestController
class RedirectController {
    private final LinkCache cache;          // Redis + DB fallback
    private final KafkaTemplate<String, Click> clicks;

    @GetMapping("/{code:[0-9A-Za-z]{7}}")
    ResponseEntity<Void> redirect(@PathVariable String code, HttpServletRequest req) {
        Link link = cache.find(code).filter(Link::isActive).orElseThrow(NotFoundException::new);
        clicks.send("link.clicks", code, Click.of(code, req.getHeader("Referer"), Instant.now()));   // async
        return ResponseEntity.status(HttpStatus.FOUND).location(URI.create(link.target())).build();
    }
}
```

```sql
CREATE TABLE link (
  code        char(7) PRIMARY KEY,
  target      text NOT NULL,
  owner_id    uuid NOT NULL,
  created_at  timestamptz NOT NULL DEFAULT now(),
  expires_at  timestamptz
);
CREATE TABLE link_clicks_hourly (code char(7), hour timestamptz, clicks bigint, PRIMARY KEY (code, hour));
```

## Pitfalls & production gotchas

- **Sequential codes** letting anyone enumerate all links.
- **Synchronous click counting** in the redirect path (a database write per click).
- **301 redirects** cached by browsers, silently losing analytics and preventing target changes.
- **Open redirect abuse** for phishing without scanning and takedown.

## Interview angle

> **How do you generate short codes?** Random base62 codes of fixed length with a uniqueness check (or a counter encoded in base62, accepting guessability), sized for the expected number of links.
>
> **How do you make redirects fast?** Cache code-to-URL mappings in Redis and at the edge, and keep analytics off the critical path.
>
> **301 or 302?** 302 if you need to count every click or change targets; 301 reduces load but browsers cache it.

## My notes

<p class="empty">Nothing here yet.</p>

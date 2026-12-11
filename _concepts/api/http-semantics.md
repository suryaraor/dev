---
layout: concept
track: api
n: 2
slug: http-semantics
title: "HTTP Methods: Safe, Idempotent & Cacheable"
gist: "GET reads, POST creates or processes, PUT replaces, PATCH modifies, DELETE removes, and each has guarantees clients and proxies rely on."
layers: [client, controller]
permalink: /api/http-semantics/
---

<div class="intro" markdown="1">

**New to this? Start here.**

HTTP methods aren't just labels; each carries promises. A **safe** method like `GET` must not change anything, so browsers, crawlers and caches can call it freely. An **idempotent** method like `PUT` or `DELETE` has the same effect whether it's sent once or five times, so clients can safely retry after a timeout.

Those promises are what let the web's infrastructure work: retries in HTTP clients, prefetching in browsers, caching in CDNs. If your `GET /orders/42/cancel` cancels an order, a link previewer or a cache warm-up can cancel it too.

**Words you'll meet below**

- **Safe**: doesn't change server state (`GET`, `HEAD`, `OPTIONS`).
- **Idempotent**: repeating the request has the same effect as sending it once (`GET`, `PUT`, `DELETE`, plus safe methods).
- **Cacheable**: responses may be stored and reused (`GET`, `HEAD`, and `POST` only with explicit headers).
- **`PUT` vs `PATCH`**: replace the whole resource / apply a partial change.
- **JSON Merge Patch / JSON Patch**: two standard formats for `PATCH` bodies (RFC 7396 / RFC 6902).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** These semantics come from the HTTP specification (RFC 9110) and apply equally to REST APIs, web pages and proxies. They are the foundation for retries, caching and resilience across distributed systems, the same reason [message consumers](https://suryarao.in/msds/ds/queues/) should be idempotent.

**In this track.** Method choice drives [status codes]({{ site.baseurl }}/api/status-codes/) and [caching]({{ site.baseurl }}/api/http-caching/). `POST` isn't idempotent, which is why [idempotency keys]({{ site.baseurl }}/api/idempotency/) exist; `PUT` and `PATCH` interact with [ETags]({{ site.baseurl }}/api/conditional-requests/).

**Where it shows up.** `@GetMapping`, `@PutMapping` and friends in [controllers]({{ site.baseurl }}/boot/rest-controllers/), retry settings in [HTTP clients]({{ site.baseurl }}/boot/http-clients/), and CSRF protection (which assumes `GET` is safe).

</details>

## The idea

| Method | Purpose | Safe | Idempotent | Typical success |
|---|---|---|---|---|
| `GET` | Read a resource or collection | yes | yes | 200 |
| `HEAD` | Like `GET`, headers only | yes | yes | 200 |
| `POST` | Create in a collection, or run a process | no | no | 201, 200, 202 |
| `PUT` | Create or fully replace at a known URL | no | yes | 200, 204, 201 |
| `PATCH` | Partially update | no | not necessarily | 200, 204 |
| `DELETE` | Remove | no | yes | 204, 200 |
| `OPTIONS` | Capabilities (CORS preflight) | yes | yes | 204 |

Idempotent describes the **effect on the server**, not the response: a second `DELETE` may return 404, and that's fine.

## In code

```http
PUT /api/customers/7/address          # full replacement: send every field
Content-Type: application/json

{"line1": "1 Main St", "city": "Overland Park", "state": "KS", "zip": "66210"}
```

```http
PATCH /api/customers/7                # merge patch: only what changes; null removes
Content-Type: application/merge-patch+json

{"phone": "+1-913-555-0100", "nickname": null}
```

```java
@PatchMapping(path = "/{id}", consumes = "application/merge-patch+json")
CustomerView patch(@PathVariable long id, @RequestBody JsonNode patch) {
    return service.applyMergePatch(id, patch);     // distinguish "absent" from "null"
}
```

## Pitfalls & production gotchas

- **State changes on `GET`** (`GET /unsubscribe?id=...`) get triggered by crawlers, link previews and prefetching.
- **`PUT` treated as partial update**: missing fields get wiped by one client and preserved by another; be explicit.
- **Absent vs null in `PATCH`**: a DTO with `null` fields can't tell "not sent" from "clear it"; use JSON Merge Patch handling or `Optional`-aware DTOs.
- **Bodies on `GET`** are allowed by some servers and dropped by proxies; put query input in the query string.
- **Retrying `POST` automatically** in clients or gateways causes duplicates.

## Interview angle

> **What's the difference between safe and idempotent?** Safe means no state change; idempotent means repeated calls have the same effect as one. All safe methods are idempotent; `PUT` and `DELETE` are idempotent but not safe.
>
> **`PUT` vs `POST` for creation?** `PUT` when the client knows the URL (idempotent); `POST` to a collection when the server assigns the id.
>
> **Is `PATCH` idempotent?** Not by definition; a merge patch setting values usually is, an "increment" patch isn't.

## My notes

<p class="empty">Nothing here yet.</p>

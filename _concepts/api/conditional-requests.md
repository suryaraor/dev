---
layout: concept
track: api
n: 10
slug: conditional-requests
title: "ETags & Conditional Requests"
gist: "Version tokens in headers let clients avoid lost updates (If-Match) and skip re-downloading unchanged data (If-None-Match)."
layers: [client, controller]
permalink: /api/conditional-requests/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Two people edit the same customer record in different browser tabs. Both load version 7. The first saves; the second saves a moment later and silently overwrites the first person's change. That's a **lost update**, and the database alone can't stop it, because the second save is a perfectly valid request.

HTTP has a built-in fix. Each response carries an **ETag**, a token identifying that version of the resource. When saving, the client sends it back in **`If-Match`**. If the resource has changed since, the server refuses with `412 Precondition Failed`. The same ETags let a client ask "has this changed?" with **`If-None-Match`** and get a tiny `304 Not Modified` instead of the full body.

**Words you'll meet below**

- **ETag**: an opaque version identifier for a representation, in the `ETag` header.
- **Strong vs weak ETag**: byte-for-byte identical / semantically equivalent (`W/"..."`).
- **`If-Match`**: perform this change only if the current ETag matches (optimistic concurrency).
- **`If-None-Match`**: return the body only if the ETag differs (caching).
- **`412 Precondition Failed`**: the condition didn't hold.
- **`428 Precondition Required`**: the server insists on a conditional request.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Conditional requests are HTTP's version of optimistic concurrency control, the same idea as compare-and-swap and version columns. They have been in HTTP since 1.1 and are used by everything from CDNs to Kubernetes' API (`resourceVersion`).

**In this track.** `If-Match` brings [optimistic locking]({{ site.baseurl }}/jpa/optimistic-locking/) to the API boundary, across requests where database transactions can't reach. `If-None-Match` is the validation half of [HTTP caching]({{ site.baseurl }}/api/http-caching/). Error responses follow the [error contract]({{ site.baseurl }}/api/error-contracts/).

**Where it shows up.** Edit forms, collaborative tools, configuration APIs, mobile apps saving bandwidth, and Spring's `ShallowEtagHeaderFilter` and `ResponseEntity.eTag(...)`.

</details>

## The idea

- Derive the ETag from the entity's `@Version` (cheap and exact), or from a hash of the response body (generic but requires building the body).
- **Updates:** require `If-Match` on `PUT`, `PATCH` and `DELETE` for resources edited by several people; reply `428` if missing, `412` if stale.
- **Reads:** `If-None-Match` returning `304` saves bandwidth; it doesn't save server work unless the ETag is cheap to compute without building the body.
- Spring's `ShallowEtagHeaderFilter` computes ETags from response bodies automatically (bandwidth only).

## In code

```java
@GetMapping("/customers/{id}")
ResponseEntity<CustomerView> get(@PathVariable long id, WebRequest request) {
    Customer c = service.find(id);
    String etag = "\"" + c.getVersion() + "\"";
    if (request.checkNotModified(etag)) return null;                  // Spring sends 304
    return ResponseEntity.ok().eTag(etag).body(CustomerView.from(c));
}

@PutMapping("/customers/{id}")
ResponseEntity<CustomerView> update(@PathVariable long id,
                                    @RequestHeader(value = HttpHeaders.IF_MATCH, required = false) String ifMatch,
                                    @Valid @RequestBody UpdateCustomer body) {
    if (ifMatch == null) return ResponseEntity.status(HttpStatus.PRECONDITION_REQUIRED).build();   // 428
    long expected = Long.parseLong(ifMatch.replace("\"", ""));
    Customer saved = service.update(id, expected, body);   // throws on version mismatch -> 412 in @ControllerAdvice
    return ResponseEntity.ok().eTag("\"" + saved.getVersion() + "\"").body(CustomerView.from(saved));
}
```

## Pitfalls & production gotchas

- **ETags from body hashes** still build the whole response; for real savings, use versions or last-modified timestamps.
- **Gateways and compression** may turn strong ETags weak; `If-Match` requires strong comparison.
- **Ignoring `If-Match`** on the server makes the header decorative.
- **Collections:** ETags for lists change with any item; often not worth it.
- **CORS:** browsers only expose `ETag` to JavaScript if you list it in `Access-Control-Expose-Headers`.

## Interview angle

> **How do you prevent lost updates in a REST API?** ETags with `If-Match` on writes, backed by a version column; stale writes get 412.
>
> **What does `If-None-Match` do?** Lets the server reply 304 Not Modified if the client's cached version is current.
>
> **Strong vs weak ETags?** Strong means byte-identical and is required for `If-Match`; weak means equivalent and is fine for cache validation.

## My notes

<p class="empty">Nothing here yet.</p>

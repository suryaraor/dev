---
layout: concept
track: api
n: 3
slug: status-codes
title: "Status Codes That Mean Something"
gist: "Use the status line to say what happened, so clients, gateways and monitoring can react without parsing the body."
layers: [client, controller]
permalink: /api/status-codes/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Every HTTP response starts with a three-digit **status code**. `200` means fine, `404` means not found, `500` means the server broke. Clients branch on it, gateways retry or don't based on it, dashboards count errors by it.

An API that returns `200 OK` with `{"error": "not found"}` in the body forces every client to parse bodies to learn what happened, and makes monitoring blind. Picking the right code is a small decision that pays off everywhere, and you only need about fifteen of them.

**Words you'll meet below**

- **2xx**: success.
- **3xx**: redirection or "not modified".
- **4xx**: client error; the request was wrong and retrying unchanged won't help.
- **5xx**: server error; the request may succeed later.
- **`Location` header**: where a newly created resource (201) or redirect target lives.
- **`Retry-After`**: how long to wait before retrying (429, 503).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Status codes are defined in RFC 9110 and shared by every HTTP client, proxy and monitoring tool. The 4xx/5xx split is especially important in distributed systems: retries should target 5xx and 429, never 400s. SLOs and error budgets usually count 5xx as failures and 4xx as the client's problem.

**In this track.** Codes follow from [method semantics]({{ site.baseurl }}/api/http-semantics/) and pair with a [standard error body]({{ site.baseurl }}/api/error-contracts/). `409` and `412` come from [conditional requests]({{ site.baseurl }}/api/conditional-requests/), `429` from [rate limiting]({{ site.baseurl }}/api/rate-limiting/), `202` from [long-running operations]({{ site.baseurl }}/api/long-running/).

**Where it shows up.** `ResponseEntity` and `@ResponseStatus` in [controllers]({{ site.baseurl }}/boot/rest-controllers/), [`@ControllerAdvice`]({{ site.baseurl }}/boot/exception-handling/) mappings, retry policies, and alerting rules.

</details>

## The idea

The working set:

| Code | Use when |
|---|---|
| 200 OK | Success with a body |
| 201 Created | A resource was created; include `Location` |
| 202 Accepted | Accepted for asynchronous processing |
| 204 No Content | Success, nothing to return |
| 304 Not Modified | Conditional `GET`, client's copy is current |
| 400 Bad Request | Malformed request or failed validation |
| 401 Unauthorized | Not authenticated (missing or invalid credentials) |
| 403 Forbidden | Authenticated but not allowed |
| 404 Not Found | No such resource (or hiding one the caller can't see) |
| 405 Method Not Allowed | Wrong method for this URL |
| 409 Conflict | State conflict: duplicate, wrong state for this action |
| 412 Precondition Failed | `If-Match` ETag didn't match |
| 415 / 406 | Unsupported request type / can't produce requested type |
| 422 Unprocessable Content | Well-formed but violates a business rule |
| 429 Too Many Requests | Rate limited; include `Retry-After` |
| 500 Internal Server Error | Unexpected server failure |
| 502 / 503 / 504 | Bad upstream / temporarily unavailable / upstream timeout |

## In code

```java
@PostMapping("/orders/{id}/cancel")
ResponseEntity<Void> cancel(@PathVariable long id) {
    return switch (service.cancel(id)) {
        case CANCELLED -> ResponseEntity.noContent().build();                     // 204
        case ALREADY_SHIPPED -> ResponseEntity.status(HttpStatus.CONFLICT).build(); // 409
        case NOT_FOUND -> ResponseEntity.notFound().build();                       // 404
    };
}
```

## Pitfalls & production gotchas

- **200 for errors** breaks clients, caches and monitoring.
- **401 vs 403 confusion**: 401 means "who are you?", 403 means "I know who you are, and no".
- **500 for client mistakes** (an unparseable date) pages the on-call engineer for someone else's bug; validate and return 400.
- **404 vs 403 for others' resources**: returning 403 confirms the resource exists; many APIs return 404 to avoid leaking that.
- **Inventing codes** (like 299 or 599); clients won't understand them.

## Interview angle

> **400 vs 422?** 400 for malformed or invalid input; 422 for well-formed input that breaks a business rule. Many APIs use 400 for both; be consistent.
>
> **401 vs 403?** 401 means unauthenticated; 403 means authenticated but not authorised.
>
> **Which errors should a client retry?** 5xx (except 501), 429 after `Retry-After`, and network timeouts, but only for idempotent requests or with an idempotency key.

## My notes

<p class="empty">Nothing here yet.</p>

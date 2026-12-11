---
layout: concept
track: api
n: 6
slug: error-contracts
title: "Error Contracts with Problem Details"
gist: "One documented error shape for every endpoint, with a machine-readable type, human message, field errors and a trace id."
layers: [client, controller]
permalink: /api/error-contracts/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Clients need to handle errors as reliably as successes: show "card declined" to the user, highlight the invalid field, retry when the service is busy. That only works if every endpoint reports errors the **same way**.

**Problem Details** (RFC 9457) is the standard JSON shape for HTTP API errors: a `type` URI that identifies the kind of problem, a short `title`, the `status`, a human-readable `detail`, and any extra fields you need, like a list of invalid fields or a trace id. Spring supports it natively.

**Words you'll meet below**

- **Problem Details**: the RFC 9457 error format, media type `application/problem+json`.
- **`type`**: a URI identifying the problem kind, ideally linking to documentation.
- **`detail`**: an explanation of this specific occurrence.
- **Extension members**: extra fields, such as `errors` or `traceId`.
- **Error code**: a stable machine-readable identifier clients can switch on.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Before RFC 7807 (2016, updated by 9457), every API invented its own error shape. Standardising lets gateways, SDKs and frontends handle errors generically. Large APIs (Stripe, Google) publish error catalogues so client developers know every possible failure.

**In this track.** It pairs with [status codes]({{ site.baseurl }}/api/status-codes/) (the status line says what class of problem; the body says which) and is part of the API contract in [OpenAPI]({{ site.baseurl }}/api/openapi/). Errors from [rate limiting]({{ site.baseurl }}/api/rate-limiting/) and [conditional requests]({{ site.baseurl }}/api/conditional-requests/) use the same shape.

**Where it shows up.** Spring's `ProblemDetail` and [`@ControllerAdvice`]({{ site.baseurl }}/boot/exception-handling/), [validation]({{ site.baseurl }}/boot/validation/) failures, frontend form error display, and support tickets ("please send us the traceId").

</details>

## The idea

- **Every** error response uses `application/problem+json`, including 404s from unknown URLs and 500s.
- `type` URIs are stable and documented; clients switch on `type` (or a `code` extension), never on `detail` text.
- **Validation errors** list each field with a pointer and message.
- **Always include a correlation or trace id** so a client report can be matched to server logs.
- **Never leak internals**: no stack traces, SQL or class names. Log them server-side.
- Document each endpoint's possible problems in OpenAPI.

## In code

```json
{
  "type": "https://api.acme.com/problems/validation",
  "title": "Your request has invalid fields",
  "status": 400,
  "detail": "2 fields failed validation",
  "instance": "/api/orders",
  "traceId": "4bf92f3577b34da6a3ce929d0e0e4736",
  "errors": [
    { "pointer": "/lines/0/qty", "message": "must be greater than 0" },
    { "pointer": "/shippingAddress/zip", "message": "must match \\d{5}" }
  ]
}
```

```java
@ExceptionHandler(MethodArgumentNotValidException.class)
ProblemDetail invalid(MethodArgumentNotValidException ex) {
    ProblemDetail pd = ProblemDetail.forStatusAndDetail(HttpStatus.BAD_REQUEST,
            ex.getErrorCount() + " fields failed validation");
    pd.setType(URI.create("https://api.acme.com/problems/validation"));
    pd.setTitle("Your request has invalid fields");
    pd.setProperty("errors", ex.getFieldErrors().stream()
            .map(f -> Map.of("pointer", "/" + f.getField().replace('.', '/'), "message", f.getDefaultMessage()))
            .toList());
    pd.setProperty("traceId", Span.current().getSpanContext().getTraceId());
    return pd;
}
```

## Pitfalls & production gotchas

- **Several error shapes** in one API (Spring's default `/error` body, your custom one, the gateway's); make them all Problem Details.
- **Clients parsing `detail` text**, which then breaks when wording changes; give them a stable `type` or `code`.
- **Localised messages in the API** when the client should localise; send codes and let the UI translate.
- **Too much detail**: "user john@x.com not found" confirms an account exists; be careful with authentication-related errors.

## Interview angle

> **What is RFC 9457?** The standard "problem details" JSON format for HTTP API errors: `type`, `title`, `status`, `detail`, `instance`, plus extensions.
>
> **What should an API error response contain?** The right status code, a stable machine-readable type or code, a human message, field-level details for validation, and a trace id.
>
> **Why not return stack traces?** They leak implementation details useful to attackers and are useless to clients.

## My notes

<p class="empty">Nothing here yet.</p>

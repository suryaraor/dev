---
layout: concept
track: api
n: 5
slug: payload-design
title: "Request & Response Payload Design"
gist: "Consistent JSON: naming, types, dates, money, nulls and enums, designed for clients rather than copied from entities."
layers: [client, controller]
permalink: /api/payload-design/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Once the URLs are right, the bodies matter just as much. Is it `createdAt` or `created_at`? Is a date `"2026-12-10"` or a number of milliseconds? Is money `64.92` or `"64.92"`? Is a missing phone `null` or simply absent? Each choice is small; inconsistency across endpoints is what makes an API painful.

A good payload is designed for its consumers: shaped by what the screen or calling service needs, using a small set of conventions applied everywhere, and never just a serialised database entity.

**Words you'll meet below**

- **Payload**: the JSON body of a request or response.
- **DTO**: a class or record shaped for the API, separate from entities.
- **ISO-8601**: the standard date-time text format.
- **Envelope**: wrapping data in an outer object, such as `{"data": ..., "meta": ...}`.
- **Tolerant reader**: a client that ignores fields it doesn't know.
- **Over-fetching / under-fetching**: returning more than needed / needing several calls to get enough.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Payload conventions are what style guides (Google, Microsoft, Zalando) spend most of their pages on. Consistency matters more than any particular choice. JSON's weak type system (no dates, no decimals, one number type) is why conventions are needed at all.

**In this track.** Payloads are described by [OpenAPI]({{ site.baseurl }}/api/openapi/) schemas, carry [errors]({{ site.baseurl }}/api/error-contracts/) in a standard shape, and must evolve [compatibly]({{ site.baseurl }}/api/api-evolution/). The alternative to fixed shapes is [GraphQL]({{ site.baseurl }}/api/graphql/).

**Where it shows up.** Records and Jackson settings in Spring (see [REST controllers]({{ site.baseurl }}/boot/rest-controllers/) and [projections]({{ site.baseurl }}/jpa/projections/)), TypeScript types generated for the frontend, and money and date bugs between Java and JavaScript (see [BigDecimal]({{ site.baseurl }}/java/bigdecimal/) and [dates]({{ site.baseurl }}/java/date-time/)).

</details>

## The idea

Conventions worth fixing once:

- **Naming:** camelCase (JavaScript-friendly, Jackson's default) or snake_case; pick one for all endpoints.
- **Dates:** ISO-8601 strings; instants in UTC with `Z` (`2026-12-10T15:30:00Z`); plain dates as `2026-12-10`.
- **Money:** decimal **string** plus currency (`{"amount": "64.92", "currency": "USD"}`), never a float.
- **Ids:** strings, even if numeric internally, so you can change formats and JavaScript doesn't lose precision above 2^53.
- **Enums:** uppercase strings; document that new values may appear and clients must tolerate them.
- **Nulls:** decide whether absent and `null` mean the same; often omit nulls in responses (`NON_NULL`).
- **Collections:** return `[]`, never `null`. Top-level arrays block adding metadata later, so wrap lists: `{"items": [...], "nextCursor": "..."}`.

## In code

```java
public record OrderView(
        String id,
        String status,                       // "OPEN", "PAID", ... clients must tolerate new values
        Money total,
        Instant createdAt,
        List<LineView> lines) { }

public record Money(String amount, String currency) {
    public static Money of(BigDecimal a, Currency c) { return new Money(a.toPlainString(), c.getCurrencyCode()); }
}
```

```yaml
spring:
  jackson:
    default-property-inclusion: non_null
    serialization:
      write-dates-as-timestamps: false
    deserialization:
      fail-on-unknown-properties: false     # tolerant reader for incoming requests
```

```json
{ "id": "ord_42", "status": "OPEN",
  "total": { "amount": "64.92", "currency": "USD" },
  "createdAt": "2026-12-10T15:30:00Z",
  "lines": [ { "sku": "TEA-001", "qty": 2 } ] }
```

## Pitfalls & production gotchas

- **Serialising entities** leaks internal fields, triggers lazy loading and couples the API to the schema.
- **Large numeric ids** lose precision in JavaScript (`9007199254740993` becomes `...992`).
- **Floats for money** round in the browser.
- **Booleans that become three states** (`isActive` needing "pending"): prefer a status enum from the start.
- **Huge responses** because "the client might need it"; design per use case or offer field selection.

## Interview angle

> **How should you represent money in JSON?** A decimal string plus a currency code, never a binary floating-point number.
>
> **Why wrap lists in an object?** So you can add paging and metadata later without breaking clients.
>
> **What is the tolerant reader pattern?** Clients ignore unknown fields and handle unknown enum values, so servers can add things without breaking them.

## My notes

<p class="empty">Nothing here yet.</p>

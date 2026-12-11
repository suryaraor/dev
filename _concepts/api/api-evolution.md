---
layout: concept
track: api
n: 13
slug: api-evolution
title: "Evolving APIs Without Breaking Clients"
gist: "Additive changes, tolerant readers, expand-and-contract, deprecation with data, and consumer-driven contract tests."
layers: [client, controller]
permalink: /api/api-evolution/
---

<div class="intro" markdown="1">

**New to this? Start here.**

The best versioning strategy is to rarely need a new version. Most API changes can be made **compatibly**: add a field instead of renaming one, add an endpoint instead of changing one, accept a new optional parameter instead of requiring it.

That works only if both sides follow some rules. Servers make only **additive** changes within a version. Clients are **tolerant readers** that ignore fields they don't know. For the rare change that isn't additive, you use **expand and contract**: add the new thing, migrate clients, then remove the old thing, the same way you'd change a database column without downtime.

**Words you'll meet below**

- **Backward compatible**: old clients keep working with the new server.
- **Additive change**: adding optional fields, endpoints or parameters.
- **Tolerant reader**: a client that ignores unknown fields and handles unknown enum values.
- **Expand and contract**: add the new form, move consumers, remove the old form.
- **Consumer-driven contract**: tests written from each consumer's expectations and run against the provider (Pact, Spring Cloud Contract).
- **Postel's law**: be conservative in what you send, liberal in what you accept.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Compatibility is the central problem of any system with independent deployments: microservices, mobile apps, public APIs, database schemas, message formats. The same expand-and-contract pattern appears in [schema migrations]({{ site.baseurl }}/jpa/schema-migrations/) and in event schemas.

**In this track.** It's the alternative to [versioning]({{ site.baseurl }}/api/versioning/), enforced by [OpenAPI]({{ site.baseurl }}/api/openapi/) diffs and contract tests, and made possible by [payload design]({{ site.baseurl }}/api/payload-design/) choices like wrapping lists and treating enums as open.

**Where it shows up.** Every release of a service with clients you don't deploy together: the Vue frontend served from a CDN cache, mobile apps, partner integrations and other microservices.

</details>

## The idea

Usually safe:

- Adding an optional request field, query parameter or header.
- Adding a response field.
- Adding an endpoint or method.
- Adding an enum value (only if clients were told enums are open).
- Relaxing validation.

Usually breaking:

- Removing or renaming a field, endpoint or parameter.
- Changing a type or format (number to string, date format).
- Making an optional input required, or tightening validation.
- Changing the meaning of a field or status code.
- Changing default behaviour (sort order, page size) clients depend on.

Process for a breaking change: **expand** (add `fullName` alongside `name`), **migrate** consumers (watch usage), **contract** (remove `name` after it's unused), all within the same version where possible.

## In code

```java
// expand: both fields during migration
public record CustomerView(
        String id,
        @Deprecated(forRemoval = true) String name,   // old clients
        String fullName,                              // new clients
        String email) {
    static CustomerView from(Customer c) { return new CustomerView(c.id(), c.fullName(), c.fullName(), c.email()); }
}
```

```groovy
// Spring Cloud Contract: the consumer's expectation becomes a provider test
Contract.make {
    request { method GET(); url "/api/customers/7" }
    response {
        status 200
        headers { contentType applicationJson() }
        body(id: "7", fullName: $(anyNonBlankString()), email: $(anyEmail()))
    }
}
```

## Pitfalls & production gotchas

- **Strict clients**: a client configured with `FAIL_ON_UNKNOWN_PROPERTIES` breaks on every additive change.
- **Closed enums in clients**: a new status value crashes switch statements in old app versions.
- **Changing defaults silently**, like page size or sort order, breaks clients that relied on them.
- **"Nobody uses that field"** without data; log or measure before removing.
- **Contract tests that test the whole payload** become change detectors; assert only what each consumer actually uses.

## Interview angle

> **Which changes are backward compatible?** Adding optional inputs, response fields, endpoints, and (with tolerant clients) enum values.
>
> **How would you rename a field without breaking clients?** Expand and contract: return both, migrate consumers, then remove the old one.
>
> **What are consumer-driven contracts?** Tests derived from each consumer's actual expectations, run against the provider so it knows when it would break someone.

## My notes

<p class="empty">Nothing here yet.</p>

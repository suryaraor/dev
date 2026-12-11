---
layout: concept
track: sec
n: 6
slug: authorization
title: "Authorization: URL Rules, Method Security & Object Ownership"
gist: "Decide who may do what at three levels: URL patterns, annotated methods, and per-object checks that stop users touching others' data."
layers: [filter, controller, service]
permalink: /sec/authorization/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Once you know who the caller is, you must decide what they're allowed to do, on every request. Spring Security gives you two main tools: **URL rules** in the filter chain ("only admins under `/admin/**`") and **method security** annotations like `@PreAuthorize` on services.

Neither, on its own, answers the most important question in most business apps: may *this* user act on *this particular* order? That's **object-level authorization**, and missing it (so user A can read user B's invoice by changing an id in the URL) is the most common serious vulnerability in web APIs.

**Words you'll meet below**

- **Role / authority**: a coarse permission attached to the principal, such as `ROLE_ADMIN` or `orders:write`.
- **RBAC**: role-based access control.
- **ABAC**: attribute-based access control, decisions based on attributes of user, resource and context.
- **`@PreAuthorize` / `@PostAuthorize`**: method security expressions checked before / after the call.
- **IDOR / BOLA**: insecure direct object reference / broken object-level authorization.
- **Scope**: a permission granted to an OAuth client, such as `orders.read`.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Broken access control is number one in the OWASP Top 10 and in the OWASP API Security Top 10. Large systems move authorization into dedicated policy engines (Open Policy Agent, Cedar, Google Zanzibar-style relationship systems like OpenFGA), but the principles are the same: check on the server, close to the data, for every action.

**In this track.** Authorization uses the authorities produced by [authentication]({{ site.baseurl }}/sec/authentication/) and the scopes in [JWTs]({{ site.baseurl }}/sec/jwt/); URL rules live in the [filter chain]({{ site.baseurl }}/sec/filter-chain/); method security works through [AOP proxies]({{ site.baseurl }}/boot/aop-proxies/). It's item one in the [OWASP Top 10]({{ site.baseurl }}/sec/owasp-top-10/).

**Where it shows up.** Admin endpoints, multi-tenant SaaS (tenant isolation), customer-owned resources, and [repository queries]({{ site.baseurl }}/jpa/queries/) that should filter by owner.

</details>

## The idea

- **URL rules** for coarse access (public, authenticated, admin areas). End with `anyRequest().authenticated()` or `denyAll()`.
- **Method security** (`@EnableMethodSecurity`) for business operations: `@PreAuthorize("hasAuthority('SCOPE_orders.write')")`.
- **Object ownership:** check in the service, or better, make it impossible to load other users' objects by **scoping queries** (`findByIdAndCustomerId`).
- **Custom authorization beans** keep expressions readable: `@PreAuthorize("@orderAuth.canView(#id, authentication)")`.
- **Return 404** rather than 403 for objects the user may not see, to avoid confirming they exist.
- **Multi-tenant:** derive the tenant from the token, never from a request parameter, and filter every query by it (Hibernate filters or row-level security in PostgreSQL).

## In code

```java
@Service
class InvoiceService {
    @PreAuthorize("hasRole('CUSTOMER')")
    public Invoice get(long id, String customerId) {
        return invoices.findByIdAndCustomerId(id, customerId)       // ownership built into the query
                .orElseThrow(NotFoundException::new);
    }

    @PreAuthorize("hasRole('SUPPORT') or @invoiceAuth.isOwner(#id, authentication)")
    public void resend(long id) { mailer.resend(invoices.getReferenceById(id)); }
}

@Component("invoiceAuth")
class InvoiceAuth {
    boolean isOwner(long id, Authentication auth) {
        return invoices.existsByIdAndCustomerId(id, auth.getName());
    }
}

// controller takes the user from the token, never from the request body or query string
@GetMapping("/invoices/{id}")
InvoiceView get(@PathVariable long id, @AuthenticationPrincipal Jwt jwt) {
    return InvoiceView.from(service.get(id, jwt.getSubject()));
}
```

## Pitfalls & production gotchas

- **IDOR:** `GET /invoices/1235` returning someone else's invoice because only "is logged in" was checked.
- **Trusting ids from the request** (`?customerId=...`, a `userId` in the body) for whose data to act on.
- **Method security on private or self-invoked methods** does nothing (proxy limits, as with `@Transactional`).
- **Mass assignment:** binding request JSON straight to an entity lets users set `role` or `ownerId`; use dedicated DTOs.
- **Authorization only in the UI** (hiding the admin button) without server checks.

## Interview angle

> **What is IDOR or BOLA?** Accessing another user's object by changing its id, because the server didn't check ownership.
>
> **URL rules vs method security?** URL rules for coarse path-based access; method security for business operations closer to the data. Use both.
>
> **How do you enforce tenant isolation?** Take the tenant from the authenticated token and filter every query by it, ideally enforced centrally (Hibernate filters, row-level security).

## My notes

<p class="empty">Nothing here yet.</p>

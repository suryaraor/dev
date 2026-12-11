---
layout: concept
track: sec
n: 1
slug: security-basics
title: "Security Fundamentals: Authentication, Authorization & Threat Modelling"
gist: "Who are you, what may you do, and what could go wrong: the questions every security decision answers."
layers: [client, filter, controller, service, db]
permalink: /sec/security-basics/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Security work starts with three simple questions. **Authentication**: who is making this request? **Authorization**: is that caller allowed to do this particular thing? And **threat modelling**: what could an attacker try, and what would it cost us if they succeeded?

Most real breaches aren't clever cryptography attacks. They're an endpoint that forgot to check ownership, a password stored badly, a secret committed to Git, a library left unpatched. A clear mental model, applied consistently at every layer, prevents most of them.

**Words you'll meet below**

- **Authentication (authn)**: establishing who the caller is.
- **Authorization (authz)**: deciding what an authenticated caller may do.
- **Principal**: the authenticated identity (a user, a service).
- **CIA triad**: confidentiality, integrity, availability; the properties security protects.
- **Threat model**: a structured list of what you're protecting, from whom, and how it could be attacked.
- **Defence in depth**: several independent layers, so one failure isn't a breach.
- **Least privilege**: giving each user and component only the access it needs.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Security engineering is a discipline in its own right, with frameworks like STRIDE for threat modelling, the OWASP Top 10 for common web flaws, and standards like ISO 27001 and SOC 2 for organisations. For an application developer, the job is narrower: build software that doesn't introduce the common vulnerabilities and that uses the platform's security features correctly.

**In this track.** This page sets the vocabulary. Next come Spring Security's [filter chain]({{ site.baseurl }}/sec/filter-chain/), [authentication]({{ site.baseurl }}/sec/authentication/) and [authorization]({{ site.baseurl }}/sec/authorization/), then tokens ([OAuth 2]({{ site.baseurl }}/sec/oauth2/), [JWT]({{ site.baseurl }}/sec/jwt/)), browser defences ([CSRF]({{ site.baseurl }}/sec/csrf/), [CORS]({{ site.baseurl }}/sec/cors/), [headers]({{ site.baseurl }}/sec/security-headers/)) and the vulnerabilities in the [OWASP Top 10]({{ site.baseurl }}/sec/owasp-top-10/).

**Where it shows up.** Every endpoint you write, every design review ("who can call this?"), penetration test reports, and compliance questionnaires from customers.

</details>

## The idea

A quick STRIDE pass over any feature:

| Threat | Question | Typical control |
|---|---|---|
| **S**poofing | Can someone pretend to be another user or service? | Strong authentication, token validation |
| **T**ampering | Can data be changed in transit or at rest? | TLS, signatures, integrity checks |
| **R**epudiation | Can someone deny doing something? | Audit logs |
| **I**nformation disclosure | Can data leak to the wrong people? | Authorization, encryption, minimal responses |
| **D**enial of service | Can the feature be overloaded? | Rate limits, timeouts, quotas |
| **E**levation of privilege | Can a user gain rights they shouldn't have? | Server-side authorization on every action |

Principles that pay off everywhere:

- **Never trust the client.** Hidden fields, disabled buttons and frontend route guards are UX, not security; the server decides.
- **Deny by default.** New endpoints should require authentication unless deliberately opened.
- **Least privilege** for users, service accounts and database users.
- **Fail closed**: if the authorization check errors, refuse.
- **Keep it boring**: use the framework's security features rather than writing your own crypto or auth.

## In code

```java
// the questions on one endpoint
@DeleteMapping("/orders/{id}")
@PreAuthorize("hasRole('CUSTOMER')")                       // authz: role
ResponseEntity<Void> cancel(@PathVariable long id, @AuthenticationPrincipal Jwt jwt) {   // authn: who
    Order order = orders.find(id).orElseThrow(NotFound::new);
    if (!order.customerId().equals(jwt.getSubject()))      // authz: ownership, the check most often forgotten
        throw new NotFound();                              // don't reveal that it exists
    orders.cancel(order);
    audit.record("order.cancelled", jwt.getSubject(), id); // repudiation
    return ResponseEntity.noContent().build();
}
```

## Pitfalls & production gotchas

- **Checking the role but not the ownership** (any customer can cancel any order) is the most common serious API flaw.
- **Security only at the gateway**: internal services that trust any caller become an open door once anything inside is compromised.
- **Security by obscurity**: unguessable URLs and undocumented endpoints get discovered.
- **Treating security as a final review step** rather than a question asked at design time.

## Interview angle

> **Authentication vs authorization?** Authentication establishes who you are; authorization decides what you may do.
>
> **What is defence in depth?** Several independent controls (network, gateway, service, database permissions) so a single failure doesn't become a breach.
>
> **How would you threat-model a new feature?** List assets and entry points, walk through STRIDE, and decide controls and residual risks.

## My notes

<p class="empty">Nothing here yet.</p>

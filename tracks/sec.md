---
layout: track
slug: sec
title: "Application Security & Spring Security"
permalink: /sec/
---

## Why this track

Most breaches don't involve clever cryptography. They come from an endpoint that forgot to check who owns the data, a token stored where any script can read it, a secret committed to Git, or a dependency nobody patched. This track builds a working mental model of Spring Security (the filter chain, authentication, authorization), the modern token world (OAuth 2, OpenID Connect, JWTs, the BFF pattern), the browser defences (CSRF, CORS, security headers), and the vulnerabilities that show up in every pen-test report.

### At a glance

| | |
|---|---|
| Stack | Spring Security 6.4 with Spring Boot 3.4, an OIDC provider such as Keycloak or Okta |
| Prerequisites | [Spring Boot](../boot/) and [API Design](../api/) |
| The one-sentence summary | Deny by default, check ownership on the server for every action, and let the framework do the crypto |

### Track map

**1 · Foundations**: [Authentication, authorization & threat modelling](security-basics/) · [The filter chain](filter-chain/) · [Authentication in Spring](authentication/) · [Storing passwords](password-storage/)

**2 · Sessions, tokens & access**: [Sessions vs tokens](sessions-vs-tokens/) · [Authorization & ownership](authorization/)

**3 · OAuth 2 & OpenID Connect**: [OAuth 2](oauth2/) · [OpenID Connect](oidc/) · [JWTs](jwt/) · [Resource servers](resource-server/) · [OAuth login & the BFF](oauth2-login/)

**4 · The browser**: [CSRF](csrf/) · [CORS](cors/) · [Security headers](security-headers/) · [XSS](xss/)

**5 · Vulnerabilities & operations**: [Injection](injection/) · [OWASP Top 10](owasp-top-10/) · [Secrets management](secrets-management/) · [TLS & mTLS](tls/) · [Testing security](security-testing/)

## My notes

<p class="empty">Nothing here yet.</p>

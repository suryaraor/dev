---
layout: concept
track: sec
n: 14
slug: security-headers
title: "Security Headers: CSP, HSTS & Friends"
gist: "A handful of response headers that tell browsers to enforce HTTPS, block framing, stop MIME sniffing and restrict which scripts may run."
layers: [client, filter]
permalink: /sec/security-headers/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Browsers have powerful built-in defences, but many are opt-in: your responses have to ask for them through **security headers**. One header tells the browser "only ever talk to this site over HTTPS". Another says "don't let other sites put this page in an iframe" (stopping clickjacking). The most powerful, **Content Security Policy**, says "only run scripts from these sources", which can neutralise most cross-site scripting attacks.

Spring Security adds sensible defaults automatically. CSP is the one you must design yourself, because it depends on how your frontend loads scripts and styles.

**Words you'll meet below**

- **HSTS** (`Strict-Transport-Security`): forces HTTPS for a domain for a set time.
- **CSP** (`Content-Security-Policy`): allowlists sources for scripts, styles, images and connections.
- **Nonce**: a random value per response allowing specific inline scripts under CSP.
- **Clickjacking**: tricking users into clicking a hidden framed page; stopped by `frame-ancestors` or `X-Frame-Options`.
- **`X-Content-Type-Options: nosniff`**: stops browsers guessing content types.
- **`Referrer-Policy` / `Permissions-Policy`**: limit referrer leakage / browser features like camera.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Security headers are cheap, high-value hardening checked by every scanner (securityheaders.com, Mozilla Observatory, ZAP). CSP Level 3 with nonces and `strict-dynamic` is the modern approach; allowlisting domains has proven easy to bypass.

**In this track.** Headers are written by a filter in the [filter chain]({{ site.baseurl }}/sec/filter-chain/); CSP is the main backup defence against [XSS]({{ site.baseurl }}/sec/xss/); HSTS completes [TLS]({{ site.baseurl }}/sec/tls/). Caching headers for secured responses relate to [HTTP caching]({{ site.baseurl }}/api/http-caching/).

**Where it shows up.** Spring Security's `headers()` config, the reverse proxy or CDN in front of the Vue app, and penetration test findings like "missing CSP".

</details>

## The idea

Spring Security's defaults: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Cache-Control: no-cache, no-store` on secured responses, and HSTS on HTTPS requests.

Add:

- **CSP**, starting with `Content-Security-Policy-Report-Only` to see what would break, then enforce. A good baseline for a Vite-built Vue app: `default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self' https://api.acme.com; frame-ancestors 'none'; base-uri 'self'; object-src 'none'`.
- **HSTS** with a long `max-age`, `includeSubDomains`, and eventually preload.
- **`Referrer-Policy: strict-origin-when-cross-origin`** and a restrictive `Permissions-Policy`.
- Set headers on the **HTML responses** (wherever the frontend is served: CDN, nginx or Spring), not just the API.

## In code

```java
http.headers(h -> h
    .contentSecurityPolicy(csp -> csp.policyDirectives(
        "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; " +
        "connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; object-src 'none'"))
    .httpStrictTransportSecurity(hsts -> hsts.includeSubDomains(true).maxAgeInSeconds(31_536_000))
    .referrerPolicy(r -> r.policy(ReferrerPolicyHeaderWriter.ReferrerPolicy.STRICT_ORIGIN_WHEN_CROSS_ORIGIN))
    .permissionsPolicyHeader(p -> p.policy("camera=(), microphone=(), geolocation=()")));
```

```text
HTTP/1.1 200 OK
Strict-Transport-Security: max-age=31536000 ; includeSubDomains
Content-Security-Policy: default-src 'self'; script-src 'self'; frame-ancestors 'none'; object-src 'none'
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
Referrer-Policy: strict-origin-when-cross-origin
```

## Pitfalls & production gotchas

- **`'unsafe-inline'` and `'unsafe-eval'`** in `script-src` remove most of CSP's protection against XSS.
- **Enforcing CSP without a report-only phase** breaks analytics, fonts or embedded widgets in production.
- **HSTS preload** is hard to undo; every subdomain must support HTTPS first.
- **Headers set on the API but not on the HTML** that's actually rendered by the browser.
- **Overriding Spring's `Cache-Control`** globally and caching personal pages.

## Interview angle

> **What does CSP do?** Restricts where a page may load scripts, styles and other resources from, so injected scripts don't run.
>
> **What is HSTS?** A header telling browsers to use only HTTPS for the domain for a period, preventing downgrade and cookie-stripping attacks.
>
> **How do you prevent clickjacking?** `frame-ancestors 'none'` (CSP) or `X-Frame-Options: DENY`.

## My notes

<p class="empty">Nothing here yet.</p>

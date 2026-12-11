---
layout: concept
track: sec
n: 12
slug: csrf
title: "CSRF: Cross-Site Request Forgery"
gist: "A malicious site makes the victim's browser send an authenticated request to your app; tokens and SameSite cookies stop it."
layers: [client, filter]
permalink: /sec/csrf/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Browsers attach cookies automatically to every request to a site, no matter which page triggered it. So if you're logged in to your bank, a malicious page you visit could contain a hidden form that posts to `bank.com/transfer`, and your browser would send your session cookie along. The bank sees a valid, authenticated request. That's **cross-site request forgery**.

The defences: require a secret **CSRF token** on every state-changing request (the attacker's page can't read it), and mark session cookies **`SameSite`** so browsers don't send them on cross-site requests. Spring Security enables CSRF protection by default for exactly this reason.

**Words you'll meet below**

- **CSRF**: tricking a browser into sending an authenticated request the user didn't intend.
- **CSRF token**: a per-session secret the server requires in a header or form field.
- **Synchronizer token pattern**: the token stored server-side and compared on each request.
- **Double-submit cookie**: the token in a cookie readable by the app and echoed in a header.
- **`SameSite`**: a cookie attribute (`Strict`, `Lax`, `None`) controlling cross-site sending.
- **Same-site vs same-origin**: same registrable domain / same scheme, host and port.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** CSRF was once in the OWASP Top 10 on its own; `SameSite=Lax` becoming the browser default greatly reduced it, but it isn't a complete defence (same-site subdomains, older browsers, `GET` side effects). It only affects **ambient** credentials (cookies, basic auth); APIs authenticated with bearer headers aren't vulnerable because browsers don't add those automatically.

**In this track.** Needed whenever you use cookie [sessions]({{ site.baseurl }}/sec/sessions-vs-tokens/), including a [BFF]({{ site.baseurl }}/sec/oauth2-login/); configured in the [filter chain]({{ site.baseurl }}/sec/filter-chain/). It's different from [CORS]({{ site.baseurl }}/sec/cors/), which is often confused with it.

**Where it shows up.** 403 errors on `POST` after adding Spring Security, the Vue app needing to send `X-XSRF-TOKEN`, and the debate about whether to `csrf().disable()` (only for stateless bearer-token APIs).

</details>

## The idea

- **Keep it on** for any app where browsers authenticate with cookies.
- **Disable it only** for stateless APIs that authenticate purely with `Authorization` headers.
- **SPAs:** `CookieCsrfTokenRepository.withHttpOnlyFalse()` sets an `XSRF-TOKEN` cookie; the frontend reads it and sends `X-XSRF-TOKEN` (Axios does this automatically). Spring Security 6 uses masked (BREACH-protected) tokens by default; follow the SPA configuration in the reference docs.
- **Session cookies:** `SameSite=Lax` (or `Strict`), `Secure`, `HttpOnly`.
- **Never change state on `GET`**: `SameSite=Lax` still sends cookies on top-level `GET` navigations.

## In code

```html
<!-- the attack: on evil.example, auto-submits with the victim's cookies -->
<form action="https://shop.acme.com/account/email" method="POST" id="f">
  <input type="hidden" name="email" value="attacker@evil.example">
</form>
<script>document.getElementById('f').submit()</script>
```

```java
// server-rendered app: on by default, Thymeleaf adds the hidden _csrf field to forms
http.csrf(Customizer.withDefaults());

// SPA with cookie session: token in a readable cookie, echoed in a header
http.csrf(c -> c
        .csrfTokenRepository(CookieCsrfTokenRepository.withHttpOnlyFalse())
        .csrfTokenRequestHandler(new SpaCsrfTokenRequestHandler()));
```

```typescript
// Vue + fetch: read the cookie and send it back
const token = document.cookie.split('; ').find(c => c.startsWith('XSRF-TOKEN='))?.split('=')[1];
await fetch('/api/account/email', {
  method: 'POST', credentials: 'include',
  headers: { 'Content-Type': 'application/json', 'X-XSRF-TOKEN': decodeURIComponent(token ?? '') },
  body: JSON.stringify({ email }),
});
```

## Pitfalls & production gotchas

- **Disabling CSRF "because it caused 403s"** on a cookie-authenticated app.
- **Thinking CORS protects against CSRF**: simple form posts aren't blocked by CORS at all.
- **State changes via `GET`** bypass both tokens and `SameSite=Lax`.
- **Subdomain takeover**: a compromised `blog.acme.com` is same-site with `shop.acme.com`, so `SameSite` doesn't help there; tokens do.
- **Logging in via CSRF** (login CSRF) to the attacker's account; protect the login form too.

## Interview angle

> **What is CSRF?** A malicious site causes the victim's browser to send an authenticated request (with cookies) to your app.
>
> **When can you safely disable CSRF protection?** When the API is stateless and authenticated only via headers like `Authorization: Bearer`, which browsers don't attach automatically.
>
> **Does `SameSite` make CSRF tokens unnecessary?** It greatly reduces risk but doesn't cover same-site attackers or `GET` side effects; defence in depth keeps tokens.

## My notes

<p class="empty">Nothing here yet.</p>

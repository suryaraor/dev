---
layout: concept
track: sec
n: 5
slug: sessions-vs-tokens
title: "Sessions vs Tokens"
gist: "Server-side sessions with a cookie, or self-contained tokens in a header: the trade-offs in revocation, scaling and browser security."
layers: [client, filter]
permalink: /sec/sessions-vs-tokens/
---

<div class="intro" markdown="1">

**New to this? Start here.**

After a user logs in, each following request needs to prove who they are without sending the password again. There are two broad approaches.

With a **session**, the server remembers the login (in memory, Redis or a database) and gives the browser a random **session id** in a cookie. With a **token**, the server gives the client a signed, self-contained token (usually a JWT) containing the user's identity and expiry, which the client sends with every request in a header. Sessions are easy to revoke and work naturally with browsers; tokens need no server-side storage and suit APIs and mobile apps. Each has security trade-offs.

**Words you'll meet below**

- **Session**: server-side state for a logged-in user, referenced by an id.
- **Session cookie**: a cookie carrying the session id, ideally `HttpOnly`, `Secure`, `SameSite`.
- **Bearer token**: a token sent in `Authorization: Bearer ...`; whoever holds it is authenticated.
- **Stateless authentication**: the server keeps no per-user login state.
- **Revocation**: invalidating a login before it naturally expires.
- **BFF (backend for frontend)**: a server-side component that holds tokens and gives the browser only a session cookie.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The "JWT in localStorage" pattern spread with single-page apps, and is now discouraged for sensitive apps because any XSS can steal the token. Current guidance (IETF's OAuth 2.0 for Browser-Based Apps) prefers a BFF: tokens stay on the server, the browser holds an `HttpOnly` session cookie. Tokens remain the norm for mobile apps and service-to-service calls.

**In this track.** Tokens are covered in [JWT]({{ site.baseurl }}/sec/jwt/) and [resource servers]({{ site.baseurl }}/sec/resource-server/); browser sessions with [OAuth login]({{ site.baseurl }}/sec/oauth2-login/). Cookie-based sessions need [CSRF]({{ site.baseurl }}/sec/csrf/) protection; token storage in browsers is an [XSS]({{ site.baseurl }}/sec/xss/) question.

**Where it shows up.** Spring Session with Redis, the Vue frontend's login flow, mobile apps, and statelessness required for [horizontal scaling]({{ site.baseurl }}/api/rest-principles/).

</details>

## The idea

| | Server session + cookie | Self-contained token (JWT) |
|---|---|---|
| State | On the server (shared store when scaled) | In the token |
| Revocation | Delete the session, immediate | Hard: wait for expiry, or keep a deny list |
| Browser security | `HttpOnly` cookie, not readable by JavaScript; needs CSRF defence | If stored in JavaScript-readable storage, XSS can steal it |
| Cross-domain / mobile | Cookies are awkward across domains | Easy: just a header |
| Size | Tiny cookie | Hundreds of bytes to kilobytes per request |

Practical recommendation:

- **Browser apps:** session cookie (`HttpOnly`, `Secure`, `SameSite=Lax`) via a BFF or Spring Session; tokens stay server-side.
- **Mobile apps and third-party API clients:** short-lived access tokens plus refresh tokens.
- **Service-to-service:** short-lived tokens (client credentials) or mTLS.

## In code

```yaml
# Spring Session backed by Redis: any instance can serve any user
spring:
  session:
    redis:
      namespace: shop:session
    timeout: 30m
server:
  servlet:
    session:
      cookie:
        http-only: true
        secure: true
        same-site: lax
        name: SESSION
```

```java
// on logout or password change: revoke all of a user's sessions
@Autowired FindByIndexNameSessionRepository<? extends Session> sessions;

void logoutEverywhere(String username) {
    sessions.findByPrincipalName(username).keySet().forEach(sessions::deleteById);
}
```

## Pitfalls & production gotchas

- **Long-lived JWTs** that can't be revoked: a stolen token works until it expires. Keep access tokens short (minutes).
- **Tokens in `localStorage`** are exposed to any injected script.
- **In-memory sessions** with several instances log users out when the load balancer switches pods; use a shared store or sticky sessions.
- **Session fixation:** always issue a new session id after login (Spring does by default).
- **Not invalidating sessions** on password change or account disable.

## Interview angle

> **Sessions or JWTs?** Sessions for browser apps (easy revocation, `HttpOnly` cookies); short-lived tokens for APIs, mobile and service calls.
>
> **How do you revoke a JWT?** Keep them short-lived and use refresh tokens that can be revoked, or maintain a deny list of token ids.
>
> **What is the BFF pattern?** A server-side component that performs OAuth, keeps tokens, and gives the browser only a secure session cookie.

## My notes

<p class="empty">Nothing here yet.</p>

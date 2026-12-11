---
layout: concept
track: sec
n: 11
slug: oauth2-login
title: "OAuth Login & the Backend-for-Frontend"
gist: "Let Spring handle the OIDC login dance on the server, keep tokens out of the browser, and give the Vue app only an HttpOnly session cookie."
layers: [client, filter]
permalink: /sec/oauth2-login/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A single-page app like a Vue frontend needs its users to log in, and it needs to call APIs that expect access tokens. The tempting approach is to run the OAuth flow in JavaScript and keep tokens in the browser. Any cross-site scripting bug then lets an attacker steal those tokens and use them from anywhere.

The safer, now-recommended approach is a **backend for frontend** (BFF). A small server-side component (often Spring Boot with `oauth2Login`, or Spring Cloud Gateway) performs the login, stores the tokens in the server-side session, and gives the browser only a secure session cookie. When the frontend calls `/api/...`, the BFF attaches the access token and forwards the request.

**Words you'll meet below**

- **`oauth2Login`**: Spring Security's OIDC/OAuth relying-party support.
- **Confidential client**: a client that can keep a secret (a server), unlike a browser app.
- **BFF**: backend for frontend, a server-side companion to a specific frontend.
- **Token relay**: the BFF adding the user's access token to proxied API calls.
- **`OAuth2AuthorizedClient`**: Spring's holder for a user's access and refresh tokens.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The IETF's "OAuth 2.0 for Browser-Based Applications" guidance ranks the BFF as the most secure architecture for SPAs. It also simplifies the frontend: no token refresh logic, no storage decisions, and logout is just ending a session.

**In this track.** It combines [OIDC]({{ site.baseurl }}/sec/oidc/) login, server-side [sessions]({{ site.baseurl }}/sec/sessions-vs-tokens/) with [CSRF]({{ site.baseurl }}/sec/csrf/) protection, and [resource servers]({{ site.baseurl }}/sec/resource-server/) behind it. It reduces the impact of [XSS]({{ site.baseurl }}/sec/xss/).

**Where it shows up.** Spring Cloud Gateway's `TokenRelay` filter, Spring Boot apps serving the Vue build, and the "where do I store the JWT in my SPA?" question (answer: don't).

</details>

## The idea

1. Browser loads the Vue app from the BFF's domain (or a domain sharing cookies).
2. Unauthenticated API call gets 401; the app navigates to `/oauth2/authorization/acme`.
3. BFF runs authorization code + PKCE with the identity provider, stores tokens in the session, sets an `HttpOnly`, `Secure`, `SameSite` session cookie.
4. App calls `/api/orders` with the cookie; the BFF relays it with `Authorization: Bearer <token>`, refreshing tokens as needed.
5. Logout: the app posts to `/logout`; BFF clears the session and optionally ends the provider session.

Because the browser now authenticates with a cookie, **CSRF protection is required** on the BFF.

## In code

```java
@Bean
SecurityFilterChain bff(HttpSecurity http) throws Exception {
    return http
        .authorizeHttpRequests(a -> a
            .requestMatchers("/", "/index.html", "/assets/**", "/login/**", "/oauth2/**").permitAll()
            .anyRequest().authenticated())
        .oauth2Login(Customizer.withDefaults())
        .exceptionHandling(e -> e.defaultAuthenticationEntryPointFor(
                new HttpStatusEntryPoint(HttpStatus.UNAUTHORIZED), req -> req.getRequestURI().startsWith("/api/")))
        .csrf(c -> c.csrfTokenRepository(CookieCsrfTokenRepository.withHttpOnlyFalse())
                    .csrfTokenRequestHandler(new SpaCsrfTokenRequestHandler()))   // as in Spring Security's SPA docs
        .logout(l -> l.logoutSuccessHandler(oidcLogoutSuccessHandler()))
        .build();
}
```

```yaml
# Spring Cloud Gateway as the BFF: proxy /api/** to the orders service with the user's token
spring:
  cloud:
    gateway:
      server:
        webmvc:
          routes:
            - id: orders
              uri: http://orders:8080
              predicates: [ "Path=/api/orders/**" ]
              filters: [ TokenRelay= ]
```

## Pitfalls & production gotchas

- **Forgetting CSRF** once you switch from bearer headers to cookies.
- **Session store** must be shared (Redis) when the BFF runs on several instances, and it now holds tokens: secure it.
- **Login redirects for XHR calls**: APIs should get 401, not an HTML redirect to the provider.
- **Cookie domains**: the frontend and BFF must be same-site for `SameSite` cookies to be sent.
- **Refresh failures** need a clean "session expired, log in again" path in the frontend.

## Interview angle

> **How should a SPA handle OAuth tokens?** Ideally not at all: a BFF performs the login, keeps tokens server-side, and gives the browser an `HttpOnly` session cookie.
>
> **What does Spring's `oauth2Login` do?** Implements the OIDC relying party: redirects to the provider, handles the callback, validates the ID token and creates an authenticated session.
>
> **What new risk does the BFF bring?** Cookie-based authentication, so CSRF protection becomes necessary.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: sec
n: 7
slug: oauth2
title: "OAuth 2: Delegated Authorization"
gist: "A standard way for an app to get a limited access token to an API on a user's behalf, without ever seeing the user's password."
layers: [client, filter]
permalink: /sec/oauth2/
---

<div class="intro" markdown="1">

**New to this? Start here.**

You want a scheduling app to read your Google Calendar. In the old days you'd give the app your Google password, a terrible idea. **OAuth 2** solves this: the app sends you to Google, you log in *at Google* and approve "read calendar", and Google gives the app an **access token** limited to that permission. The app never sees your password, and you can revoke it any time.

The same framework now secures most APIs, including your own microservices: an **authorization server** (Keycloak, Okta, Entra ID, Spring Authorization Server) issues tokens, **clients** obtain them through standard **flows**, and **resource servers** (your APIs) accept them.

**Words you'll meet below**

- **Resource owner**: the user who owns the data.
- **Client**: the application wanting access.
- **Authorization server**: issues tokens after authenticating the user and getting consent.
- **Resource server**: the API that accepts access tokens.
- **Access token / refresh token**: short-lived credential for API calls / longer-lived credential to get new access tokens.
- **Scope**: a named permission requested by the client, such as `calendar.read`.
- **Grant type (flow)**: how the client obtains a token: authorization code, client credentials, and so on.
- **PKCE**: proof key for code exchange, protecting the authorization code flow.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** OAuth 2.0 (RFC 6749, 2012) is the authorization framework of the modern web, and OAuth 2.1 consolidates its best practices: authorization code with PKCE for every client, no implicit or password grants. [OpenID Connect]({{ site.baseurl }}/sec/oidc/) adds login on top. It is about **authorization** (what a client may access), which is why OIDC was needed for authentication.

**In this track.** Tokens are usually [JWTs]({{ site.baseurl }}/sec/jwt/) validated by a [resource server]({{ site.baseurl }}/sec/resource-server/); browser apps use the [OAuth login]({{ site.baseurl }}/sec/oauth2-login/) client support; [sessions vs tokens]({{ site.baseurl }}/sec/sessions-vs-tokens/) covers where tokens live.

**Where it shows up.** "Sign in with Google", partner API access, microservice-to-microservice calls (client credentials), and the Keycloak or Okta tenant your company uses.

</details>

## The idea

Which flow:

| Situation | Flow |
|---|---|
| User logs in to a web app, SPA (via BFF) or mobile app | Authorization code + PKCE |
| Service calling another service, no user | Client credentials |
| Device without a browser (TV, CLI) | Device authorization grant |
| Keep a session going | Refresh token (rotated) |
| Service calling another service on the user's behalf | Token exchange (RFC 8693) |

Authorization code + PKCE, step by step:

1. Client creates a random `code_verifier` and sends its hash (`code_challenge`) with the user to the authorization server.
2. User logs in and consents there.
3. Authorization server redirects back to the client with a one-time `code`.
4. Client exchanges the `code` plus `code_verifier` for tokens (server-to-server).
5. Client calls APIs with `Authorization: Bearer <access token>`.

Deprecated: **implicit** flow (tokens in URLs) and **password** grant (client sees the password).

## In code

```http
GET https://auth.acme.com/oauth2/authorize?response_type=code
    &client_id=shop-web&redirect_uri=https://shop.acme.com/login/oauth2/code/acme
    &scope=openid%20orders.read&state=xyz&code_challenge=E9Melhoa2Owv...&code_challenge_method=S256

POST https://auth.acme.com/oauth2/token
Content-Type: application/x-www-form-urlencoded

grant_type=authorization_code&code=SplxlOBeZQQYbYS6WxSbIA&redirect_uri=...&client_id=shop-web&code_verifier=dBjftJeZ4CVP...
```

```yaml
# a service calling another service with client credentials
spring:
  security:
    oauth2:
      client:
        registration:
          inventory:
            provider: acme
            client-id: order-service
            client-secret: ${INVENTORY_CLIENT_SECRET}
            authorization-grant-type: client_credentials
            scope: inventory.read
        provider:
          acme:
            issuer-uri: https://auth.acme.com
```

```java
@Bean
RestClient inventoryClient(RestClient.Builder b, OAuth2AuthorizedClientManager manager) {
    var interceptor = new OAuth2ClientHttpRequestInterceptor(manager);
    interceptor.setClientRegistrationIdResolver(req -> "inventory");      // token fetched and cached automatically
    return b.baseUrl("https://inventory.internal").requestInterceptor(interceptor).build();
}
```

## Pitfalls & production gotchas

- **Treating OAuth as login**: an access token says the client may call an API, not who the user is; use OIDC's ID token for login.
- **Missing `state` or PKCE** opens the flow to CSRF and code interception.
- **Over-broad scopes** (`admin`) granted to clients that need one permission.
- **Client secrets in frontends or mobile apps**; public clients can't keep secrets, so they use PKCE.
- **Redirect URI wildcards** let attackers receive codes on their own domains; register exact URIs.

## Interview angle

> **What problem does OAuth 2 solve?** Letting a client access an API on a user's behalf with a limited, revocable token, without sharing the user's password.
>
> **Which flow for a SPA or mobile app? For service-to-service?** Authorization code with PKCE; client credentials.
>
> **What is PKCE for?** It binds the authorization code to the client that started the flow, so an intercepted code can't be exchanged by someone else.

## My notes

<p class="empty">Nothing here yet.</p>

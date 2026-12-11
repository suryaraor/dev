---
layout: concept
track: sec
n: 8
slug: oidc
title: "OpenID Connect: Login on Top of OAuth"
gist: "OIDC adds an ID token and a standard user-info endpoint to OAuth 2, turning delegated authorization into single sign-on."
layers: [client, filter]
permalink: /sec/oidc/
---

<div class="intro" markdown="1">

**New to this? Start here.**

OAuth 2 tells an app "you may call this API". It doesn't say who the user is in a standard way. Before OpenID Connect, every provider bolted on its own login extension, and many apps misused access tokens as proof of identity, which caused real vulnerabilities.

**OpenID Connect** (OIDC) standardises login. It adds an **ID token**, a signed JWT telling the client who logged in, when and how, plus a **discovery document** and a **UserInfo** endpoint. One protocol now powers "Sign in with Google/Microsoft/Apple" and enterprise single sign-on with Okta or Entra ID.

**Words you'll meet below**

- **OpenID Provider (OP)**: the identity provider that authenticates users.
- **Relying party (RP)**: the application relying on the provider for login.
- **ID token**: a JWT about the authentication event, for the client, not for APIs.
- **Claims**: statements in a token, such as `sub`, `email`, `name`.
- **`sub`**: the stable unique user id at that provider.
- **Discovery**: `/.well-known/openid-configuration`, listing the provider's endpoints and keys.
- **SSO**: single sign-on, one login across many apps.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** OIDC (2014) replaced SAML for most new integrations, though SAML is still common in enterprise SSO. Federation (your app trusting the company's identity provider) means you stop storing passwords, get MFA and account lifecycle for free, and users get one login.

**In this track.** OIDC runs the [authorization code flow]({{ site.baseurl }}/sec/oauth2/) with the `openid` scope; ID tokens are [JWTs]({{ site.baseurl }}/sec/jwt/); Spring's [OAuth login]({{ site.baseurl }}/sec/oauth2-login/) implements the relying party. It removes most [password storage]({{ site.baseurl }}/sec/password-storage/) concerns.

**Where it shows up.** Company SSO for internal tools, social login in consumer apps, Keycloak realms in development, and `spring.security.oauth2.client` configuration.

</details>

## The idea

- Request the `openid` scope (plus `profile`, `email`) in the authorization code flow.
- **Validate the ID token**: signature (keys from the provider's JWKS), `iss`, `aud` equal to your client id, `exp`, and `nonce` matching what you sent.
- **Identify users by `iss` + `sub`**, never by email (emails change and can be reused, and not every provider verifies them).
- **ID token vs access token:** the ID token is for your app to learn who logged in; the access token is for calling APIs. Don't send ID tokens to APIs.
- **Logout:** ending your session doesn't end the provider's; use RP-initiated logout if you need single logout.

## In code

```yaml
spring:
  security:
    oauth2:
      client:
        registration:
          acme:
            client-id: shop-web
            client-secret: ${OIDC_CLIENT_SECRET}
            scope: openid, profile, email
        provider:
          acme:
            issuer-uri: https://auth.acme.com/realms/shop     # discovery fills in the endpoints
```

```json
{
  "iss": "https://auth.acme.com/realms/shop",
  "sub": "f3a9c2d4-7b1e-4c55-9a0f-2e8d1c6b7a90",
  "aud": "shop-web",
  "exp": 1765382400, "iat": 1765378800,
  "nonce": "n-0S6_WzA2Mj",
  "auth_time": 1765378790,
  "amr": ["pwd", "otp"],
  "email": "pat@example.com", "email_verified": true, "name": "Pat Lee"
}
```

```java
@GetMapping("/me")
Map<String, Object> me(@AuthenticationPrincipal OidcUser user) {
    return Map.of("id", user.getSubject(), "name", user.getFullName(), "email", user.getEmail());
}
```

## Pitfalls & production gotchas

- **Linking accounts by email** lets someone who controls an unverified email at one provider take over an account.
- **Using access tokens for login** from providers whose access tokens weren't meant for your app.
- **Skipping `nonce` and `aud` checks** in hand-written validation; use the library.
- **Clock skew** between servers makes fresh tokens look expired or not yet valid; allow a small leeway.
- **Assuming single logout** happens automatically.

## Interview angle

> **What does OIDC add to OAuth 2?** An ID token describing the authenticated user, standard claims, discovery and a UserInfo endpoint: authentication on top of delegated authorization.
>
> **ID token vs access token?** The ID token tells the client who logged in; the access token authorises API calls and is meant for the resource server.
>
> **How should you identify a user from OIDC?** By issuer plus `sub`, not by email.

## My notes

<p class="empty">Nothing here yet.</p>

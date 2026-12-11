---
layout: concept
track: sec
n: 9
slug: jwt
title: "JSON Web Tokens"
gist: "A signed, base64-encoded JSON document carrying claims; easy to verify anywhere, impossible to revoke on its own, and full of validation traps."
layers: [client, filter]
permalink: /sec/jwt/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A **JWT** (pronounced "jot") is a compact string of three base64url parts separated by dots: a **header** (which algorithm signed it), a **payload** of claims (who the user is, which scopes, when it expires), and a **signature**. Anyone can read the payload; only the issuer, holding the private key, can produce a valid signature.

That makes JWTs convenient for distributed systems: any service with the issuer's public key can verify a token locally, with no database call. It also creates their weaknesses: they can't be revoked before expiry without extra machinery, and sloppy validation has led to famous vulnerabilities.

**Words you'll meet below**

- **JWS**: a signed JWT (the usual kind); **JWE**: an encrypted one.
- **Claims**: payload fields: `iss` (issuer), `sub` (subject), `aud` (audience), `exp` (expiry), `iat` (issued at), `scope`.
- **RS256 / ES256 / HS256**: RSA, elliptic-curve, or shared-secret HMAC signatures.
- **JWKS**: JSON Web Key Set, the issuer's published public keys, identified by `kid`.
- **Key rotation**: replacing signing keys periodically while old tokens remain verifiable.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** JWT (RFC 7519) is part of the JOSE family of standards and is used by OAuth servers, OIDC, Kubernetes service accounts and many SaaS APIs. Historic library bugs (accepting `alg: none`, confusing RSA public keys with HMAC secrets) mean you should always use a well-maintained library with an explicit algorithm allowlist.

**In this track.** JWTs are the usual format for [OAuth access tokens]({{ site.baseurl }}/sec/oauth2/) and always for [OIDC ID tokens]({{ site.baseurl }}/sec/oidc/); a [resource server]({{ site.baseurl }}/sec/resource-server/) validates them. The revocation problem is part of [sessions vs tokens]({{ site.baseurl }}/sec/sessions-vs-tokens/).

**Where it shows up.** `Authorization: Bearer eyJ...` headers between the frontend, gateway and services, jwt.io in a debugging session, and `@AuthenticationPrincipal Jwt` in controllers.

</details>

## The idea

Validation checklist (Spring's `NimbusJwtDecoder` does all of this when configured with an issuer):

- Signature valid with a key from the trusted issuer's JWKS; **algorithm from an allowlist**, never from the token alone.
- `iss` is exactly the expected issuer.
- `aud` contains *this* API (otherwise a token for another service would work here).
- `exp` in the future, `nbf` in the past, with small clock skew.
- Required claims present; map scopes or roles to authorities.

Design rules:

- **Short-lived access tokens** (5 to 15 minutes) plus refresh tokens.
- **Asymmetric signatures** (RS256, ES256) so resource servers only hold public keys.
- **Small payloads**: ids and scopes, not whole user profiles. Remember they are readable by anyone.
- **Don't put secrets or personal data** in the payload.

## In code

```text
eyJhbGciOiJSUzI1NiIsImtpZCI6ImsxIn0.eyJpc3MiOiJodHRwczovL2F1dGguYWNtZS5jb20iLCJzdWIiOiI0MiIsImF1ZCI6Im9yZGVycy1hcGkiLCJzY29wZSI6Im9yZGVycy5yZWFkIiwiZXhwIjoxNzY1MzgyNDAwfQ.<signature>

header  {"alg":"RS256","kid":"k1"}
payload {"iss":"https://auth.acme.com","sub":"42","aud":"orders-api","scope":"orders.read","exp":1765382400}
```

```java
@Bean
JwtDecoder jwtDecoder() {
    NimbusJwtDecoder decoder = JwtDecoders.fromIssuerLocation("https://auth.acme.com");   // JWKS + iss check
    OAuth2TokenValidator<Jwt> audience = new JwtClaimValidator<List<String>>("aud",
            aud -> aud != null && aud.contains("orders-api"));
    decoder.setJwtValidator(new DelegatingOAuth2TokenValidator<>(
            JwtValidators.createDefaultWithIssuer("https://auth.acme.com"), audience));
    return decoder;
}
```

## Pitfalls & production gotchas

- **Not checking `aud`**: a token issued for any service in the company works on yours.
- **Decoding without verifying** (reading claims from an unverified token to make decisions).
- **HS256 with a shared secret** across many services means any of them can forge tokens.
- **Long expiry** with no revocation strategy.
- **Huge tokens** (all roles and groups) blowing past header size limits at proxies (often 8 KB).

## Interview angle

> **What's inside a JWT?** A header with the algorithm and key id, a base64url JSON payload of claims, and a signature over both.
>
> **How do you validate a JWT?** Verify the signature with the issuer's key and an allowed algorithm, then check `iss`, `aud`, `exp` and `nbf`.
>
> **Are JWTs encrypted?** Signed JWTs are only encoded; anyone can read them. Encryption (JWE) is separate and rarely needed if you keep payloads non-sensitive.

## My notes

<p class="empty">Nothing here yet.</p>

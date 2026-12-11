---
layout: concept
track: sec
n: 3
slug: authentication
title: "Authentication in Spring Security"
gist: "Filters extract credentials, an AuthenticationManager verifies them through providers, and the result lands in the SecurityContext."
layers: [filter, service, db]
permalink: /sec/authentication/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Authentication answers "who is this?". A user might present a username and password, a session cookie, a bearer token, a client certificate, or come back from a Google login. Spring Security handles all of these with the same small set of building blocks.

An authentication **filter** pulls credentials out of the request and wraps them in an unauthenticated `Authentication` object. The **`AuthenticationManager`** passes it to the **`AuthenticationProvider`** that knows how to check that kind of credential: compare a password hash, validate a JWT signature, and so on. On success, a fully authenticated `Authentication` (with the user's authorities) goes into the `SecurityContext`, and the rest of the request can ask who the caller is.

**Words you'll meet below**

- **`Authentication`**: the object representing credentials before, and the principal plus authorities after, authentication.
- **`AuthenticationManager` / `ProviderManager`**: tries the configured providers in turn.
- **`AuthenticationProvider`**: verifies one kind of credential.
- **`UserDetailsService`**: loads a user (username, password hash, authorities) by name.
- **`GrantedAuthority`**: a permission or role attached to the principal, such as `ROLE_ADMIN`.
- **MFA**: multi-factor authentication, requiring a second factor beyond the password.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Modern applications increasingly don't handle passwords at all: they delegate login to an identity provider (Okta, Entra ID, Keycloak, Auth0, Google) using [OpenID Connect]({{ site.baseurl }}/sec/oidc/), and only validate tokens. Passkeys (WebAuthn) are replacing passwords entirely for consumer logins. Knowing the internal model still matters, because every option plugs into it.

**In this track.** Authentication runs inside the [filter chain]({{ site.baseurl }}/sec/filter-chain/), relies on [password storage]({{ site.baseurl }}/sec/password-storage/) when you do handle passwords, and produces the authorities used by [authorization]({{ site.baseurl }}/sec/authorization/). Token-based variants are the [resource server]({{ site.baseurl }}/sec/resource-server/) and [OAuth login]({{ site.baseurl }}/sec/oauth2-login/).

**Where it shows up.** Login pages, API keys for partners, service-to-service tokens, `@AuthenticationPrincipal` in [controllers]({{ site.baseurl }}/boot/rest-controllers/), and user tables loaded through [JPA]({{ site.baseurl }}/jpa/spring-data-repos/).

</details>

## The idea

- **Choose the mechanism by client:** browser users usually log in via OIDC with a session; APIs accept bearer tokens; machine clients use client credentials or mTLS; partners might use API keys.
- **A custom `UserDetailsService`** loads your users if you store them yourself.
- **Custom credentials** (API keys, signed headers): write a filter that builds an `Authentication` and a provider that verifies it, or a simpler `OncePerRequestFilter` that sets the context.
- **Account protections:** lock or slow down after failed attempts, offer MFA, and log every login success and failure.
- **Generic error messages**: "invalid username or password", never "user not found".

## In code

```java
@Service
class DbUserDetailsService implements UserDetailsService {
    private final UserRepository users;
    DbUserDetailsService(UserRepository users) { this.users = users; }

    @Override
    public UserDetails loadUserByUsername(String email) {
        AppUser u = users.findByEmailIgnoreCase(email)
                .orElseThrow(() -> new UsernameNotFoundException("not found"));  // reported generically
        return User.withUsername(u.email())
                .password(u.passwordHash())
                .roles(u.roles().toArray(String[]::new))
                .accountLocked(u.isLocked())
                .build();
    }
}

// API key authentication for partner calls
class ApiKeyFilter extends OncePerRequestFilter {
    @Override
    protected void doFilterInternal(HttpServletRequest req, HttpServletResponse res, FilterChain chain)
            throws ServletException, IOException {
        String key = req.getHeader("X-Api-Key");
        if (key != null) {
            partners.findByKeyHash(sha256(key)).ifPresent(p -> {
                var auth = new UsernamePasswordAuthenticationToken(p.id(), null, List.of(new SimpleGrantedAuthority("ROLE_PARTNER")));
                SecurityContextHolder.getContext().setAuthentication(auth);
            });
        }
        chain.doFilter(req, res);
    }
}
```

## Pitfalls & production gotchas

- **Revealing which part was wrong** ("unknown email") lets attackers enumerate accounts.
- **Storing API keys in plain text**; store a hash, like passwords, and show the key only once.
- **No brute-force protection** on login endpoints; rate-limit and add lockout or delays.
- **Building your own login protocol** instead of using OIDC and an identity provider.
- **Forgetting to clear the context** in custom filters on pooled threads (Spring's own filters do this for you).

## Interview angle

> **How does authentication flow in Spring Security?** A filter extracts credentials, the `AuthenticationManager` delegates to a matching `AuthenticationProvider`, and the authenticated result is stored in the `SecurityContext`.
>
> **What does a `UserDetailsService` do?** Loads a user's username, password hash, status and authorities for password-based authentication.
>
> **How would you add API key authentication?** A filter that reads the key, looks up its hash, and sets an `Authentication` with the partner's authorities.

## My notes

<p class="empty">Nothing here yet.</p>

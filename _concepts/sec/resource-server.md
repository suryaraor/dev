---
layout: concept
track: sec
n: 10
slug: resource-server
title: "Securing APIs as an OAuth Resource Server"
gist: "Spring Boot validates bearer tokens from your identity provider and turns scopes and roles into authorities, with a few lines of config."
layers: [filter, controller]
permalink: /sec/resource-server/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Your REST APIs are **resource servers** in OAuth terms: they receive requests carrying an access token and decide whether to serve them. Spring Boot makes the basic setup almost trivial: point it at your issuer, and every request must carry a valid JWT signed by that issuer.

The real work is in the details: checking the token was meant for this API (audience), mapping the provider's claims (scopes, Keycloak roles, Entra groups) to Spring authorities, returning proper 401s, and passing tokens on when your API calls other services.

**Words you'll meet below**

- **Resource server**: an API that accepts and validates access tokens.
- **Bearer token**: an access token presented in the `Authorization` header.
- **`issuer-uri`**: the identity provider's URL; Spring discovers keys from it.
- **`JwtAuthenticationConverter`**: maps JWT claims to granted authorities.
- **Opaque token / introspection**: a non-JWT token checked by calling the authorization server.
- **Token relay**: forwarding the user's token to downstream services.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** In a microservice architecture, every service validates tokens itself (zero trust), even behind a gateway. Opaque tokens with introspection trade a network call for instant revocation; JWTs trade revocation for local validation. Many teams validate JWTs at each service and use short expiry.

**In this track.** It applies [JWT validation]({{ site.baseurl }}/sec/jwt/) inside the [filter chain]({{ site.baseurl }}/sec/filter-chain/) and feeds [authorization]({{ site.baseurl }}/sec/authorization/). Tokens come from the [OAuth flows]({{ site.baseurl }}/sec/oauth2/).

**Where it shows up.** Every secured Spring Boot API, gateway token relay, Keycloak role mapping, and [integration tests]({{ site.baseurl }}/sec/security-testing/) that need fake tokens.

</details>

## The idea

- Minimum config: `spring.security.oauth2.resourceserver.jwt.issuer-uri`. Add `audiences` (Boot 3.x supports it as a property) so tokens for other APIs are rejected.
- **Authorities:** by default `scope` becomes `SCOPE_xxx`; customise to read roles from provider-specific claims.
- **Stateless:** no sessions, CSRF usually disabled for pure bearer-token APIs.
- **Errors:** missing or invalid token gives 401 with `WWW-Authenticate: Bearer error="invalid_token"`; insufficient scope gives 403.
- **Calling other services:** relay the user's token (if the downstream API accepts it) or use token exchange or client credentials.

## In code

```yaml
spring:
  security:
    oauth2:
      resourceserver:
        jwt:
          issuer-uri: https://auth.acme.com/realms/shop
          audiences: orders-api
```

```java
@Bean
SecurityFilterChain api(HttpSecurity http) throws Exception {
    return http
        .authorizeHttpRequests(a -> a
            .requestMatchers(HttpMethod.GET, "/api/orders/**").hasAuthority("SCOPE_orders.read")
            .requestMatchers("/api/orders/**").hasAuthority("SCOPE_orders.write")
            .requestMatchers("/api/admin/**").hasRole("ADMIN")
            .anyRequest().authenticated())
        .oauth2ResourceServer(o -> o.jwt(j -> j.jwtAuthenticationConverter(keycloakRoles())))
        .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
        .csrf(c -> c.disable())
        .build();
}

// Keycloak puts realm roles under realm_access.roles
Converter<Jwt, AbstractAuthenticationToken> keycloakRoles() {
    var scopes = new JwtGrantedAuthoritiesConverter();
    return jwt -> {
        Collection<GrantedAuthority> auths = new ArrayList<>(scopes.convert(jwt));
        Map<String, Object> realm = jwt.getClaimAsMap("realm_access");
        if (realm != null)
            ((List<?>) realm.getOrDefault("roles", List.of()))
                .forEach(r -> auths.add(new SimpleGrantedAuthority("ROLE_" + r.toString().toUpperCase())));
        return new JwtAuthenticationToken(jwt, auths, jwt.getSubject());
    };
}
```

## Pitfalls & production gotchas

- **No audience check**, so any token from the realm works.
- **Startup coupling:** with `issuer-uri`, the app contacts the provider at startup; set `jwk-set-uri` too, or accept that the provider must be up.
- **Trusting gateway-added headers** (`X-User-Id`) instead of validating the token in each service.
- **Role prefix confusion:** `hasRole("ADMIN")` checks `ROLE_ADMIN`; `hasAuthority` checks the exact string.
- **Logging the `Authorization` header** in access logs or error reports.

## Interview angle

> **How do you secure a Spring Boot REST API with JWTs?** Configure it as an OAuth2 resource server with the issuer URI and audience, map claims to authorities, and apply URL or method rules.
>
> **JWT vs opaque tokens at the resource server?** JWTs validate locally (fast, hard to revoke); opaque tokens need introspection calls (slower, instantly revocable).
>
> **Should internal services trust the gateway?** No; each service should validate tokens itself, so a compromised internal component can't call anything freely.

## My notes

<p class="empty">Nothing here yet.</p>

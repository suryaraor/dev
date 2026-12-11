---
layout: concept
track: sec
n: 2
slug: filter-chain
title: "The Spring Security Filter Chain"
gist: "Security in Spring is a chain of servlet filters in front of your controllers; knowing their order explains almost every behaviour."
layers: [filter]
permalink: /sec/filter-chain/
---

<div class="intro" markdown="1">

**New to this? Start here.**

When you add Spring Security to a Boot application, suddenly every endpoint requires a login. That isn't magic in your controllers. Spring Security installs a single servlet filter that delegates to a **chain of security filters**, and every request passes through them before it reaches the `DispatcherServlet`.

Each filter has one job: read a session or token, handle a login form, check CSRF, decide whether the request is allowed, turn security exceptions into 401 or 403 responses. You configure the chain with a `SecurityFilterChain` bean; you can have several chains for different URL patterns (an API with tokens, an admin UI with sessions).

**Words you'll meet below**

- **`DelegatingFilterProxy` / `FilterChainProxy`**: the servlet filter that hands requests to Spring Security's chains.
- **`SecurityFilterChain`**: an ordered list of security filters for requests matching a pattern.
- **`SecurityContextHolder`**: where the current `Authentication` lives for the request (a `ThreadLocal`).
- **`AuthorizationFilter`**: the filter that enforces URL authorization rules.
- **`ExceptionTranslationFilter`**: turns authentication and access errors into 401 / 403 or a login redirect.
- **`HttpSecurity`**: the builder DSL for configuring a chain.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Intercepting requests in a pipeline before application code is how most web frameworks do security (Express middleware, ASP.NET Core middleware, Django middleware). Spring Security is the de facto standard for Java and is deliberately pluggable: nearly every behaviour is a filter or strategy you can replace.

**In this track.** The chain runs [authentication]({{ site.baseurl }}/sec/authentication/) and [authorization]({{ site.baseurl }}/sec/authorization/), implements [CSRF]({{ site.baseurl }}/sec/csrf/) and [CORS]({{ site.baseurl }}/sec/cors/) handling, adds [security headers]({{ site.baseurl }}/sec/security-headers/), and hosts the [resource server]({{ site.baseurl }}/sec/resource-server/) and [OAuth login]({{ site.baseurl }}/sec/oauth2-login/) features.

**Where it shows up.** The servlet [filter layer]({{ site.baseurl }}/boot/filters-interceptors/) of every secured app, debugging "why do I get 403?", and the request flow described in [the request lifecycle]({{ site.baseurl }}/boot/dispatcher-servlet/). The security context is a `ThreadLocal`, with the propagation issues in [scoped values]({{ site.baseurl }}/conc/scoped-values/).

</details>

## The idea

The order of the main filters (simplified):

1. `SecurityContextHolderFilter`: loads the security context (for example from the session).
2. `HeaderWriterFilter`: adds security headers.
3. `CorsFilter`: handles CORS and preflight requests.
4. `CsrfFilter`: checks CSRF tokens on state-changing requests.
5. `LogoutFilter`.
6. Authentication filters: `BearerTokenAuthenticationFilter`, `UsernamePasswordAuthenticationFilter`, `OAuth2LoginAuthenticationFilter`, and so on.
7. `AnonymousAuthenticationFilter`: sets an anonymous principal if none.
8. `ExceptionTranslationFilter`: catches security exceptions from below.
9. `AuthorizationFilter`: checks your `authorizeHttpRequests` rules.

Then the `DispatcherServlet`, your controller, and method security (`@PreAuthorize`) around service calls.

- **Several chains:** annotate with `@Order` and give each a `securityMatcher`; the first matching chain handles the request.
- **Debugging:** `logging.level.org.springframework.security=TRACE` prints each filter and decision; `@EnableWebSecurity(debug = true)` prints the chain (never in production).

## In code

```java
@Configuration
@EnableWebSecurity
@EnableMethodSecurity
class SecurityConfig {

    @Bean @Order(1)
    SecurityFilterChain api(HttpSecurity http) throws Exception {
        return http
            .securityMatcher("/api/**")
            .authorizeHttpRequests(a -> a
                .requestMatchers(HttpMethod.GET, "/api/public/**").permitAll()
                .requestMatchers("/api/admin/**").hasRole("ADMIN")
                .anyRequest().authenticated())
            .oauth2ResourceServer(o -> o.jwt(Customizer.withDefaults()))
            .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
            .csrf(c -> c.disable())                          // stateless bearer-token API, see the CSRF page
            .build();
    }

    @Bean @Order(2)
    SecurityFilterChain web(HttpSecurity http) throws Exception {
        return http
            .authorizeHttpRequests(a -> a
                .requestMatchers("/", "/assets/**", "/actuator/health").permitAll()
                .anyRequest().authenticated())
            .oauth2Login(Customizer.withDefaults())
            .build();
    }
}
```

## Pitfalls & production gotchas

- **Rule order:** `requestMatchers` are checked top to bottom; an early `anyRequest().permitAll()` or a broad matcher shadows later rules.
- **Missing `securityMatcher`** on the first chain makes it catch everything, so the second chain never runs.
- **`web.ignoring()`** skips the whole chain, including security headers; prefer `permitAll()`.
- **Error pages:** a 500 forwarded to `/error` may be blocked by security and show up as a 401 or 403; permit `/error`.
- **Context lost on async threads** (`@Async`, `CompletableFuture`) unless propagated.

## Interview angle

> **How does Spring Security intercept requests?** A servlet filter (`FilterChainProxy`) runs an ordered chain of security filters before the `DispatcherServlet`.
>
> **Where is the current user stored?** In the `SecurityContextHolder`, by default a `ThreadLocal` for the request thread.
>
> **Why might you configure two filter chains?** Different security models for different paths, such as stateless JWT for `/api/**` and session login for the web UI.

## My notes

<p class="empty">Nothing here yet.</p>

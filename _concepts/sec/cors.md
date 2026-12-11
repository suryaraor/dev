---
layout: concept
track: sec
n: 13
slug: cors
title: "CORS: Cross-Origin Resource Sharing"
gist: "The browser's rule for letting JavaScript on one origin read responses from another; a relaxation of the same-origin policy, not a security wall."
layers: [client, filter]
permalink: /sec/cors/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Browsers enforce the **same-origin policy**: JavaScript loaded from `https://app.acme.com` can't read responses from `https://api.acme.com`, because that's a different origin. This stops a malicious page from reading your email or bank data through your logged-in browser.

When you *want* your frontend on one origin to call your API on another, the API must opt in with **CORS** headers, telling the browser which origins may read its responses. For some requests the browser first sends a **preflight** `OPTIONS` request to ask permission. CORS errors are among the most common frontend-backend integration headaches, and misconfigured CORS can open real holes.

**Words you'll meet below**

- **Origin**: scheme + host + port, such as `https://app.acme.com:443`.
- **Same-origin policy**: the browser rule restricting cross-origin reads.
- **`Access-Control-Allow-Origin`**: the header naming which origin may read the response.
- **Preflight**: an `OPTIONS` request the browser sends before "non-simple" requests.
- **Credentialed request**: a cross-origin request that includes cookies (`credentials: 'include'`).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** CORS is enforced only by browsers. `curl`, Postman, mobile apps and servers ignore it entirely, so it is not an access control for your API: it protects *users' browsers* from having their data read by other sites. Authentication and authorization still do the real protecting.

**In this track.** CORS runs early in the [filter chain]({{ site.baseurl }}/sec/filter-chain/) and is often confused with [CSRF]({{ site.baseurl }}/sec/csrf/). Serving the frontend from the same origin (for example via a [BFF]({{ site.baseurl }}/sec/oauth2-login/) or a reverse proxy) avoids CORS entirely.

**Where it shows up.** The Vue dev server on `localhost:5173` calling Spring on `localhost:8080`, separate API subdomains, and "No 'Access-Control-Allow-Origin' header" console errors.

</details>

## The idea

- **Simple requests** (`GET`, `POST` with form or text content types, no custom headers) go straight through; the browser just hides the response if not allowed.
- **Preflighted requests** (JSON content type, `PUT`/`DELETE`, custom headers like `Authorization`) send `OPTIONS` first; the server must answer with the allowed methods and headers.
- **Credentials:** to send cookies cross-origin, the server must return `Access-Control-Allow-Credentials: true` and a **specific** origin (not `*`).
- **Configure in Spring Security** (`http.cors(...)` with a `CorsConfigurationSource`) so preflights are handled before authentication.
- **Development:** use the Vite dev server proxy so the browser sees one origin, rather than loosening production CORS.

## In code

```java
@Bean
CorsConfigurationSource corsConfigurationSource(@Value("${app.cors.origins}") List<String> origins) {
    CorsConfiguration c = new CorsConfiguration();
    c.setAllowedOrigins(origins);                          // exact origins, from config per environment
    c.setAllowedMethods(List.of("GET", "POST", "PUT", "PATCH", "DELETE"));
    c.setAllowedHeaders(List.of("Authorization", "Content-Type", "X-XSRF-TOKEN"));
    c.setExposedHeaders(List.of("ETag", "Location"));
    c.setAllowCredentials(true);
    c.setMaxAge(Duration.ofHours(1));                      // cache preflight results
    UrlBasedCorsConfigurationSource source = new UrlBasedCorsConfigurationSource();
    source.registerCorsConfiguration("/api/**", c);
    return source;
}
// in the filter chain
http.cors(Customizer.withDefaults());
```

```typescript
// vite.config.ts: same-origin in development, no CORS needed
export default defineConfig({
  server: { proxy: { '/api': 'http://localhost:8080' } },
});
```

## Pitfalls & production gotchas

- **Reflecting any `Origin`** with credentials allowed lets any website read authenticated responses: a real vulnerability.
- **`*` with credentials** is rejected by browsers, so people "fix" it by reflecting the origin, see above.
- **Preflight blocked by security** (401 on `OPTIONS`) when CORS is configured in MVC but not in the security chain.
- **Thinking CORS secures the API**: any non-browser client ignores it.
- **Regex origin patterns** like `*.acme.com` matching `evil-acme.com` if written carelessly.

## Interview angle

> **What is CORS?** A browser mechanism letting servers opt in to cross-origin reads by JavaScript, relaxing the same-origin policy.
>
> **What triggers a preflight?** Non-simple requests: methods other than `GET`/`HEAD`/`POST`, JSON content types, or custom headers such as `Authorization`.
>
> **Does CORS protect your API from unauthorised clients?** No; only browsers enforce it. It protects users' browsers, not your server.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: web
n: 20
slug: deploying-spa
title: "Building & Deploying the SPA with Spring Boot"
gist: "Serve the Vite build from Spring Boot or a CDN, fall back to index.html for client routes, cache hashed assets forever, and keep it same-origin with the API."
layers: [client, container]
permalink: /web/deploying-spa/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A built Vue app is just static files: `index.html`, hashed JavaScript and CSS, images. You can serve them two common ways. **From the Spring Boot app** itself (the build output copied into `static/` and packaged in the jar), which is simple and keeps the frontend and API on the same origin. Or **from a CDN or object storage**, with a reverse proxy or gateway routing `/api` to the backend, which scales static delivery and lets frontend and backend deploy independently.

Either way, three details make or break it: requests to client-side routes like `/orders/981` must return `index.html`; hashed assets get long cache lifetimes while `index.html` is always revalidated; and the browser should see the app and the API on one origin to avoid CORS and cookie problems.

**Words you'll meet below**

- **Static assets**: the built files served as-is.
- **History fallback**: returning `index.html` for unknown non-API paths.
- **frontend-maven-plugin**: runs Node, npm and the Vite build inside the Maven build.
- **CDN**: a content delivery network serving files from edge locations.
- **Immutable caching**: `Cache-Control: max-age=31536000, immutable` for hashed files.
- **Same-origin deployment**: app and API under one domain, typically routed by path.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Packaging the SPA in the Spring Boot jar is popular for internal and smaller apps; separate deployment behind a CDN suits public, high-traffic apps and independent team release cycles. Platforms like Netlify and Vercel automate the CDN route; a gateway or ingress handles path routing in Kubernetes.

**In this track.** It ships the [Vite]({{ site.baseurl }}/web/vite/) build, depends on [Vue Router's]({{ site.baseurl }}/web/vue-router/) history fallback, applies [HTTP caching]({{ site.baseurl }}/api/http-caching/) and [security headers]({{ site.baseurl }}/sec/security-headers/), and keeps [auth cookies and CSRF]({{ site.baseurl }}/web/auth-in-spa/) simple by staying same-origin. Containers and pipelines are in [building images]({{ site.baseurl }}/ops/dockerfile-java/) and [CI/CD pipelines]({{ site.baseurl }}/ops/ci-pipelines/).

**Where it shows up.** `pom.xml` frontend build steps, `WebMvcConfigurer` resource handlers, nginx or ingress configs, CDN cache invalidation, and "users see the old version" tickets.

</details>

## The idea

- **Option A (in the jar):** build the frontend during `mvn package`, copy `dist/` into `target/classes/static`, add a fallback controller for client routes. One artifact, same origin by construction.
- **Option B (CDN):** upload `dist/` to object storage behind a CDN; the CDN or gateway routes `/api/*` to Spring. Deploy frontend and backend separately; keep the API backward compatible.
- **Caching:** hashed assets one year + `immutable`; `index.html` `no-cache`.
- **Fallback only for page routes**: never return `index.html` for `/api/**` or missing asset files (return 404 there).
- **Security headers** (CSP, HSTS) on `index.html`.
- **Version visibility**: include a build id in the app to debug "which version is the user running?".

## In code

```xml
<!-- pom.xml: build the Vue app inside the Maven build -->
<plugin>
  <groupId>com.github.eirslett</groupId>
  <artifactId>frontend-maven-plugin</artifactId>
  <configuration><workingDirectory>web</workingDirectory><nodeVersion>v22.12.0</nodeVersion></configuration>
  <executions>
    <execution><id>node</id><goals><goal>install-node-and-npm</goal></goals></execution>
    <execution><id>ci</id><goals><goal>npm</goal></goals><configuration><arguments>ci</arguments></configuration></execution>
    <execution><id>build</id><goals><goal>npm</goal></goals><phase>generate-resources</phase>
      <configuration><arguments>run build</arguments></configuration></execution>
  </executions>
</plugin>
<!-- plus maven-resources-plugin copying web/dist into ${project.build.outputDirectory}/static -->
```

```java
// history fallback: page routes (no dot, not /api) return index.html
@Controller
class SpaController {
    @GetMapping({ "/", "/{path:^(?!api$)[^\\.]*}", "/{path:^(?!api$)[^\\.]*}/**" })
    String index() { return "forward:/index.html"; }
}
```

```yaml
spring:
  web:
    resources:
      cache:
        cachecontrol:
          max-age: 365d
          cache-public: true
# index.html served with no-cache via a small filter or resource handler override
```

## Pitfalls & production gotchas

- **404 on refresh** of deep links without a fallback.
- **Fallback swallowing API 404s**, returning HTML to `fetch` calls (confusing JSON parse errors).
- **Long caching of `index.html`**, so users keep loading old bundles after a release.
- **Deleting old assets on deploy** while users still have the old `index.html` open; keep previous assets for a while.
- **Separate origins by accident** (app on `www`, API on `api`), dragging in CORS and cookie complexity.

## Interview angle

> **How do you serve a Vue SPA from Spring Boot?** Build it in the Maven build, package `dist` as static resources, and forward non-API, non-file routes to `index.html`.
>
> **How should SPA assets be cached?** Content-hashed files for a year with `immutable`; `index.html` with `no-cache` so new releases are picked up.
>
> **Jar or CDN?** The jar is simplest and same-origin; a CDN gives faster global delivery and independent frontend releases at the cost of more routing setup.

## My notes

<p class="empty">Nothing here yet.</p>

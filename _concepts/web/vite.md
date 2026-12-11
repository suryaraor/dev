---
layout: concept
track: web
n: 16
slug: vite
title: "Vite: Dev Server, Builds & Environment Config"
gist: "Instant dev server with hot module replacement, optimised production builds, a proxy to Spring, and env variables baked in at build time."
layers: [client]
permalink: /web/vite/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**Vite** is the build tool for modern Vue apps. In development, it serves your source files directly to the browser as ES modules, so the dev server starts instantly and **hot module replacement** (HMR) updates the page in milliseconds when you save a file, keeping component state.

For production, `vite build` bundles, tree-shakes, minifies and splits your code into **content-hashed** files that can be cached forever. Two things trip up backend developers: configuring the **dev proxy** to the Spring app, and understanding that `import.meta.env` variables are **baked in at build time**, not read at runtime like Spring properties.

**Words you'll meet below**

- **Dev server**: Vite's local server with on-demand compilation.
- **HMR**: hot module replacement, updating changed modules without a full reload.
- **Bundle / chunk**: output JavaScript files; chunks are split for lazy loading.
- **Tree shaking**: removing unused code from bundles.
- **`import.meta.env`**: build-time environment variables (only `VITE_`-prefixed ones are exposed).
- **Content hash**: a hash in file names (`index-3f9a2c.js`) that changes when content changes.
- **Rolldown**: the Rust-based bundler Vite is adopting for builds.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Vite (by Vue's creator) replaced webpack-based tooling for most new projects across Vue, React, Svelte and others. Its ecosystem includes Vitest for tests. The shift to native ES modules in development and Rust-based tooling for builds made frontend tooling dramatically faster.

**In this track.** Vite builds what [deploying the SPA]({{ site.baseurl }}/web/deploying-spa/) ships; its proxy makes [API calls]({{ site.baseurl }}/web/api-calls/) same-origin in development; code splitting supports [web performance]({{ site.baseurl }}/web/web-performance/); [Vitest]({{ site.baseurl }}/web/testing-frontend/) shares its config.

**Where it shows up.** `vite.config.ts`, `.env.*` files, `npm run dev` beside `./mvnw spring-boot:run`, and CI building the frontend into the Spring Boot jar or a container.

</details>

## The idea

- **Dev proxy** `/api`, `/oauth2`, `/login`, `/logout` to Spring, so cookies and CSRF behave as in production.
- **Env variables are public and static:** anything in `VITE_*` ends up in the JavaScript bundle; never put secrets there. For per-environment runtime config, serve a small `/config.json` from the backend.
- **Path aliases** (`@` for `src`) configured in both Vite and `tsconfig`.
- **Type-check separately** (`vue-tsc --noEmit`), since Vite only strips types.
- **Analyse bundles** (rollup-plugin-visualizer) when the build grows.
- **Base path** (`base: '/app/'`) if the SPA isn't served at the root.

## In code

```typescript
// vite.config.ts
import { defineConfig } from 'vite';
import vue from '@vitejs/plugin-vue';
import { fileURLToPath, URL } from 'node:url';

export default defineConfig({
  plugins: [vue()],
  resolve: { alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) } },
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://localhost:8080',
      '/oauth2': 'http://localhost:8080',
      '/login': 'http://localhost:8080',
      '/logout': 'http://localhost:8080',
    },
  },
  build: { sourcemap: true, target: 'es2022' },
});
```

```json
{
  "scripts": {
    "dev": "vite",
    "build": "vue-tsc --noEmit && vite build",
    "preview": "vite preview",
    "test": "vitest"
  }
}
```

```typescript
// runtime config instead of build-time env for per-environment values
const config = await fetch('/config.json').then(r => r.json() as Promise<{ supportEmail: string; featureX: boolean }>);
```

## Pitfalls & production gotchas

- **Secrets in `VITE_` variables**, shipped to every browser.
- **One build per environment** because of baked-in env values, breaking "build once, deploy anywhere".
- **No type check in CI** because the Vite build "passed".
- **Proxy missing auth paths**, so login works in production but not locally (or vice versa).
- **Huge vendor chunk** from importing whole libraries (`import _ from 'lodash'`).

## Interview angle

> **Why is Vite's dev server fast?** It serves source files as native ES modules and compiles on demand, instead of bundling the whole app before starting.
>
> **Are Vite env variables secret?** No; `VITE_` variables are embedded into the client bundle at build time.
>
> **How do you call a Spring backend from the Vite dev server without CORS?** Configure the dev server proxy to forward `/api` (and auth paths) to the Spring app.

## My notes

<p class="empty">Nothing here yet.</p>

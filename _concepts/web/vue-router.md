---
layout: concept
track: web
n: 11
slug: vue-router
title: "Routing with Vue Router"
gist: "Map URLs to components in a single-page app, with nested routes, params, lazy loading and navigation guards."
layers: [client]
permalink: /web/vue-router/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A single-page app loads one HTML page, yet users expect real URLs: `/orders`, `/orders/981`, a back button that works, links they can bookmark and share. **Vue Router** maps URLs to components and swaps them without full page reloads, using the browser's History API.

Routes can be **nested** (a layout with child pages), take **params** (`/orders/:id`), be **lazy-loaded** (each page's code downloaded only when visited), and have **navigation guards** that run before entering a page, for example to redirect unauthenticated users to login.

**Words you'll meet below**

- **Route record**: a path mapped to a component, with optional name, params, children and meta.
- **`RouterView` / `RouterLink`**: where the matched component renders / a link that navigates without reloading.
- **Route params / query**: `/orders/:id` values / `?status=OPEN` values.
- **History mode**: real URLs via the History API (needs server fallback to `index.html`).
- **Navigation guard**: a hook like `beforeEach` that can allow, redirect or cancel navigation.
- **Lazy route**: a component loaded with dynamic `import()` when first needed.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Client-side routing is standard in SPAs (React Router, Angular Router). Frameworks like Nuxt generate routes from files and add server rendering. The server side matters too: deep links must return the app's `index.html`, which is a [deployment]({{ site.baseurl }}/web/deploying-spa/) concern.

**In this track.** Pages are [components]({{ site.baseurl }}/web/components/); guards check auth state from [Pinia]({{ site.baseurl }}/web/pinia/) as part of [auth in the SPA]({{ site.baseurl }}/web/auth-in-spa/); lazy routes are a key [performance]({{ site.baseurl }}/web/web-performance/) tool; URL query params can drive [reactive]({{ site.baseurl }}/web/reactivity/) filters.

**Where it shows up.** The app's `router/index.ts`, login redirects, 404 pages, deep links from emails, and "refresh gives 404 in production" issues.

</details>

## The idea

- **Name routes** and navigate by name (`{ name: 'order', params: { id } }`) to avoid hard-coded paths.
- **Lazy-load route components** except the landing page.
- **Pass params as props** (`props: true`) so page components don't depend on the router.
- **Put filters in the query string** so views are shareable and survive refresh.
- **Guards are UX, not security**: they stop users seeing pages; the API must still enforce authorization.
- **Catch-all route** for 404s.
- **Scroll behaviour**: restore positions on back navigation.

## In code

```typescript
// router/index.ts
import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router';
import { useSession } from '@/stores/session';

const routes: RouteRecordRaw[] = [
  { path: '/', name: 'home', component: () => import('@/pages/HomePage.vue') },
  {
    path: '/orders', component: () => import('@/layouts/AccountLayout.vue'), meta: { requiresAuth: true },
    children: [
      { path: '', name: 'orders', component: () => import('@/pages/OrdersPage.vue') },
      { path: ':id', name: 'order', component: () => import('@/pages/OrderPage.vue'), props: true },
    ],
  },
  { path: '/:pathMatch(.*)*', name: 'not-found', component: () => import('@/pages/NotFound.vue') },
];

export const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior: (_to, _from, saved) => saved ?? { top: 0 },
});

router.beforeEach(async to => {
  if (!to.meta.requiresAuth) return true;
  const session = useSession();
  await session.ensureLoaded();                       // asks the BFF /api/me once
  return session.user ? true : { name: 'home', query: { login: '1', redirect: to.fullPath } };
});
```

```typescript
// page component reading and writing the query string
const route = useRoute(); const router = useRouter();
const status = computed({
  get: () => (route.query.status as OrderStatus | undefined) ?? 'OPEN',
  set: s => router.replace({ query: { ...route.query, status: s } }),
});
```

## Pitfalls & production gotchas

- **404 on refresh** in production because the server doesn't fall back to `index.html` for unknown paths.
- **Relying on guards for security**.
- **Open redirects**: a `redirect` query param sending users to external sites; only allow internal paths.
- **Reusing components across param changes** (`/orders/1` to `/orders/2`) without reacting to the new param.
- **Everything eagerly imported**, making the first load huge.

## Interview angle

> **What does Vue Router's history mode need from the server?** A fallback that serves `index.html` for unknown paths so deep links and refreshes work.
>
> **What are navigation guards used for?** Redirecting or blocking navigation (auth, unsaved changes) before a route is entered; not as a security boundary.
>
> **Why lazy-load routes?** To split the bundle so each page's code downloads only when needed, speeding up the first load.

## My notes

<p class="empty">Nothing here yet.</p>

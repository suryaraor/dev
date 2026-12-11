---
layout: concept
track: web
n: 18
slug: web-performance
title: "Frontend Performance & Core Web Vitals"
gist: "Ship less JavaScript, load it lazily, avoid request waterfalls, render long lists efficiently, and measure what users feel with Core Web Vitals."
layers: [client]
permalink: /web/web-performance/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A Vue app can feel slow even when the API is fast: a 2 MB JavaScript bundle on a mid-range phone, a page that waits for three sequential requests, a table rendering 5,000 rows, an image shifting the layout as it loads. Users feel all of these.

Google's **Core Web Vitals** measure what users experience: **LCP** (how quickly the main content appears), **INP** (how quickly the page responds to interactions) and **CLS** (how much the layout jumps around). The fixes are mostly well known: ship less JavaScript, split it by route, load data in parallel, virtualise long lists, size images, and measure on real devices.

**Words you'll meet below**

- **LCP (Largest Contentful Paint)**: time until the main content renders; good under 2.5 s.
- **INP (Interaction to Next Paint)**: responsiveness to input; good under 200 ms.
- **CLS (Cumulative Layout Shift)**: visual stability; good under 0.1.
- **Code splitting**: loading code per route or feature on demand.
- **Virtual scrolling**: rendering only visible rows of long lists.
- **RUM vs lab data**: real-user measurements vs tests like Lighthouse.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Core Web Vitals affect search rankings and correlate with conversion. Server-side rendering and static generation (Nuxt) improve first paint for content sites; for logged-in business apps, bundle size, data loading and interaction performance matter most.

**In this track.** Lazy [routes]({{ site.baseurl }}/web/vue-router/), [Vite]({{ site.baseurl }}/web/vite/) bundling, parallel [async]({{ site.baseurl }}/web/event-loop/) loading, efficient [reactivity]({{ site.baseurl }}/web/reactivity/) (`shallowRef`, `computed`), and [caching headers]({{ site.baseurl }}/api/http-caching/) set when [deploying]({{ site.baseurl }}/web/deploying-spa/).

**Where it shows up.** Lighthouse reports, slow dashboards on older laptops, mobile users on poor networks, and "the app freezes when I open the big table".

</details>

## The idea

- **Bundle:** lazy routes, `defineAsyncComponent` for heavy widgets (charts, editors), import only what you use, analyse bundles regularly.
- **Data:** load in parallel, show skeletons, paginate or virtualise large lists, cache reference data.
- **Rendering:** stable keys, `computed` for derived lists, `shallowRef` for big immutable data, `v-memo` and `v-once` for hot spots.
- **Assets:** responsive images with width and height set (no CLS), modern formats (WebP/AVIF), `loading="lazy"` below the fold, preload critical fonts.
- **Caching:** hashed assets cached for a year; `index.html` revalidated.
- **Measure:** Lighthouse in CI for regressions, the `web-vitals` library for real users.

## In code

```typescript
// heavy component only when needed
const SalesChart = defineAsyncComponent(() => import('@/components/SalesChart.vue'));

// big read-only list: shallowRef + virtual scrolling (VueUse)
const rows = shallowRef<OrderView[]>([]);
const { list, containerProps, wrapperProps } = useVirtualList(rows, { itemHeight: 44 });

// report real-user Core Web Vitals to your analytics endpoint
import { onLCP, onINP, onCLS } from 'web-vitals';
const send = (m: { name: string; value: number }) => navigator.sendBeacon('/api/vitals', JSON.stringify(m));
onLCP(send); onINP(send); onCLS(send);
```

```html
<img src="/img/tea-800.webp" srcset="/img/tea-400.webp 400w, /img/tea-800.webp 800w"
     sizes="(max-width: 600px) 400px, 800px" width="800" height="600" alt="Oolong tea leaves" loading="lazy">
```

## Pitfalls & production gotchas

- **Importing whole libraries** (date libraries with every locale, icon sets) into the main bundle.
- **Rendering thousands of rows** with deep reactivity.
- **Request waterfalls** in nested components each fetching on mount.
- **Images without dimensions** causing layout shift.
- **Testing only on a fast developer laptop**; throttle CPU and network.

## Interview angle

> **What are Core Web Vitals?** LCP (loading), INP (responsiveness) and CLS (visual stability), measuring real user experience.
>
> **How do you reduce a Vue app's initial load time?** Route-level code splitting, smaller dependencies, lazy heavy components, caching hashed assets, and parallel data loading.
>
> **How do you render a 10,000-row list efficiently?** Paginate on the server, or virtualise so only visible rows render, with shallow reactivity for the data.

## My notes

<p class="empty">Nothing here yet.</p>

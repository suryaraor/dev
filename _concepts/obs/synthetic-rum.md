---
layout: concept
track: obs
n: 18
slug: synthetic-rum
title: "Synthetic Checks & Real User Monitoring"
gist: "Probe critical journeys from outside on a schedule, and measure what real browsers experience, to see the system as users do."
layers: [client]
permalink: /obs/synthetic-rum/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Server-side telemetry can look perfect while users suffer: DNS fails, a CDN serves an old bundle, a third-party script blocks the page, the TLS certificate expired, or the frontend throws a JavaScript error before any API call is made.

Two techniques close the gap. **Synthetic monitoring** runs scripted checks from outside your network on a schedule (an HTTP check, or a browser journey through login and checkout) and alerts when they fail. **Real User Monitoring** (RUM) collects performance and errors from actual users' browsers: Core Web Vitals, JavaScript errors, API call timings, linked to backend traces.

**Words you'll meet below**

- **Synthetic check**: a scripted probe run on a schedule from chosen locations.
- **Uptime / API check**: simple HTTP status and latency checks.
- **Browser check**: a scripted journey in a real browser (Playwright-based).
- **RUM**: telemetry from real users' browsers or apps.
- **Core Web Vitals**: LCP, INP and CLS user-experience metrics.
- **Frontend error tracking**: collecting JavaScript exceptions (Sentry and similar).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Synthetic monitoring is the oldest form of monitoring ("is the site up?"); modern tools run Playwright scripts globally. RUM matured with browser performance APIs; OpenTelemetry has browser instrumentation that propagates trace context into backend calls.

**In this track.** RUM extends [distributed tracing]({{ site.baseurl }}/obs/distributed-tracing/) to the browser and feeds user-centric [SLOs]({{ site.baseurl }}/obs/slos/). Frontend performance is covered in the web track ([web performance]({{ site.baseurl }}/web/web-performance/)), and browser journeys reuse ideas from [frontend testing]({{ site.baseurl }}/web/testing-frontend/).

**Where it shows up.** External uptime checks, status pages, synthetic login journeys after deploys, frontend error dashboards, and "it's slow in Australia" investigations.

</details>

## The idea

- **Synthetic checks** for critical journeys (homepage, login, search, checkout with a test account) from several regions, every few minutes; alert on consecutive failures.
- **Check certificates and DNS** expiry too.
- **Use dedicated test accounts and data**; never real payments.
- **RUM sampling** of real sessions for Web Vitals, errors and API timings; respect consent and privacy rules.
- **Propagate trace context** from browser to backend for end-to-end traces.
- **Source maps** uploaded privately so frontend stack traces are readable.

## In code

```typescript
// synthetic browser check (Playwright), run every 5 minutes from 3 regions
import { test, expect } from '@playwright/test';

test('customer can search and reach checkout', async ({ page }) => {
  await page.goto('https://shop.acme.com/');
  await page.getByRole('searchbox', { name: 'Search' }).fill('oolong');
  await page.keyboard.press('Enter');
  await expect(page.getByRole('heading', { name: /results/i })).toBeVisible({ timeout: 5000 });
  await page.getByRole('link', { name: /oolong/i }).first().click();
  await page.getByRole('button', { name: 'Add to cart' }).click();
  await page.goto('https://shop.acme.com/cart');
  await expect(page.getByRole('button', { name: 'Check out' })).toBeEnabled();
});
```

```typescript
// RUM: browser traces with OpenTelemetry, propagating context to the API
const provider = new WebTracerProvider({ resource: resourceFromAttributes({ 'service.name': 'shop-web' }) });
registerInstrumentations({
  instrumentations: [new FetchInstrumentation({ propagateTraceHeaderCorsUrls: [/shop\.acme\.com\/api/] })],
});
```

## Pitfalls & production gotchas

- **Synthetic checks only hitting `/health`**, missing broken journeys.
- **Checks from inside the cluster**, missing DNS, CDN and network failures.
- **Flaky browser checks** paging people; require consecutive failures.
- **RUM collecting personal data** without consent.
- **Minified stack traces** nobody can read.

## Interview angle

> **Synthetic monitoring vs RUM?** Synthetic runs scripted checks on a schedule for consistent, proactive detection; RUM measures what real users experience across devices and networks.
>
> **Why monitor from outside?** It catches failures server-side telemetry can't see: DNS, CDN, certificates, networking and frontend errors.
>
> **How do you connect browser performance to backend traces?** Instrument the frontend and propagate trace context headers on API calls.

## My notes

<p class="empty">Nothing here yet.</p>

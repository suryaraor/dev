---
layout: concept
track: web
n: 17
slug: testing-frontend
title: "Testing the Frontend: Vitest, Vue Test Utils & Playwright"
gist: "Unit-test logic with Vitest, test components through what users see, mock the network at the HTTP level, and cover key journeys end to end."
layers: [client]
permalink: /web/testing-frontend/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Frontend tests come in three useful sizes. **Unit tests** cover plain logic: formatting, validation, stores, composables. **Component tests** mount a Vue component, interact with it like a user (type, click) and assert what appears. **End-to-end tests** drive a real browser against the running app (and ideally a real backend) for critical journeys like login and checkout.

**Vitest** runs the first two, fast and with Vite's config; **Vue Test Utils** or **Testing Library** mounts components; **MSW** mocks the network realistically; **Playwright** runs browsers for end-to-end tests. The principle that keeps tests valuable: test behaviour users see, not implementation details.

**Words you'll meet below**

- **Vitest**: a Vite-native test runner with a Jest-compatible API.
- **Vue Test Utils / Testing Library**: mount components and query the rendered output.
- **jsdom / happy-dom**: simulated browser environments for component tests.
- **MSW (Mock Service Worker)**: intercepts HTTP requests to return mock responses.
- **Playwright**: browser automation for end-to-end tests across Chromium, Firefox and WebKit.
- **Snapshot test**: comparing output with a stored copy (use sparingly).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The "testing trophy" idea for frontends favours integration-style component tests over shallow unit tests of components. Playwright has largely displaced Selenium and Cypress for new end-to-end suites. Vitest's browser mode can also run component tests in real browsers.

**In this track.** Tests cover [components]({{ site.baseurl }}/web/components/), [composables]({{ site.baseurl }}/web/composables/), [stores]({{ site.baseurl }}/web/pinia/) and [forms]({{ site.baseurl }}/web/forms-validation/); MSW stands in for the [API]({{ site.baseurl }}/web/api-calls/). Backend-side testing is the Testing track; contract tests between frontend and backend relate to [contract testing]({{ site.baseurl }}/micro/contract-testing/).

**Where it shows up.** `*.spec.ts` files beside components, a `e2e/` Playwright folder, CI jobs running both, and flaky end-to-end suites that need care.

</details>

## The idea

- **Pure logic → unit tests** (fast, many).
- **Components → render, interact, assert on visible output**; query by role and label text, not CSS classes.
- **Network → MSW handlers** returning realistic Problem Details errors too.
- **Stores → `createPinia()` fresh per test**, or `createTestingPinia` with stubbed actions.
- **End-to-end → a handful of critical journeys** with Playwright, against a deployed or containerised stack; use stable `data-testid` only when roles don't suffice.
- **Avoid testing implementation details** (internal refs, exact markup), which makes refactoring painful.

## In code

```typescript
// OrderCard.spec.ts (Vitest + Testing Library for Vue)
import { render, screen } from '@testing-library/vue';
import userEvent from '@testing-library/user-event';
import OrderCard from './OrderCard.vue';

const order = { id: '981', status: 'OPEN', total: { amount: '64.92', currency: 'USD' }, createdAt: '2026-12-10T15:30:00Z' } as const;

test('emits cancel for open orders', async () => {
  const { emitted } = render(OrderCard, { props: { order } });
  expect(screen.getByText('$64.92', { exact: false })).toBeTruthy();
  await userEvent.click(screen.getByRole('button', { name: 'Cancel' }));
  expect(emitted().cancel).toEqual([['981']]);
});

test('hides cancel for shipped orders', () => {
  render(OrderCard, { props: { order: { ...order, status: 'SHIPPED' } } });
  expect(screen.queryByRole('button', { name: 'Cancel' })).toBeNull();
});
```

```typescript
// MSW handler used by component tests
import { http, HttpResponse } from 'msw';
export const handlers = [
  http.get('/api/orders', () => HttpResponse.json([order])),
  http.post('/api/orders/:id/cancellation', () =>
    HttpResponse.json({ type: 'https://api.acme.com/problems/already-shipped', title: 'Already shipped', status: 409 }, { status: 409 })),
];
```

```typescript
// e2e/checkout.spec.ts (Playwright)
test('customer can check out', async ({ page }) => {
  await page.goto('/products/TEA-001');
  await page.getByRole('button', { name: 'Add to cart' }).click();
  await page.getByRole('link', { name: /cart/i }).click();
  await page.getByRole('button', { name: 'Check out' }).click();
  await expect(page.getByRole('heading', { name: /order confirmed/i })).toBeVisible();
});
```

## Pitfalls & production gotchas

- **Shallow-mounting everything**, testing that components call each other rather than what users see.
- **Mocking `fetch` by hand** in every test; MSW is more realistic and reusable.
- **Hundreds of end-to-end tests**, slow and flaky; keep them for critical paths.
- **Sleeps in end-to-end tests** instead of Playwright's auto-waiting assertions.
- **Snapshot tests of large markup** that everyone updates without reading.

## Interview angle

> **How would you test a Vue component?** Render it with props, interact through accessible queries (roles, labels), and assert visible output and emitted events, mocking the network with MSW.
>
> **Unit vs component vs end-to-end tests?** Logic in isolation / a component rendered in a simulated DOM / the real app in a real browser; many, a good number, a few.
>
> **Why query by role instead of CSS selectors?** It reflects how users (and assistive technology) find elements, and survives markup refactoring.

## My notes

<p class="empty">Nothing here yet.</p>

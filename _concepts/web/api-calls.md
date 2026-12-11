---
layout: concept
track: web
n: 14
slug: api-calls
title: "Calling the Spring Backend"
gist: "A typed API client, generated from OpenAPI or hand-written, with consistent error handling, cancellation, and the Vite dev proxy for local development."
layers: [client, controller]
permalink: /web/api-calls/
---

<div class="intro" markdown="1">

**New to this? Start here.**

The Vue app's job is mostly to call your Spring APIs and present the results. Doing that well means more than sprinkling `fetch` calls in components: one **API client** module with typed functions per endpoint, consistent **error handling** (Problem Details turned into typed errors), credentials and CSRF headers applied in one place, and **cancellation** of requests that are no longer needed.

The best source of truth for the types is the backend's **OpenAPI** spec: generate TypeScript types or a full client from it in the build, and the compiler tells you when a backend change breaks the frontend.

**Words you'll meet below**

- **`fetch`**: the browser's built-in HTTP API (promise-based).
- **Axios / ofetch**: popular HTTP client libraries with interceptors.
- **API client module**: one place wrapping all endpoint calls.
- **openapi-typescript / openapi-fetch**: generating types and a typed client from OpenAPI.
- **Interceptor / middleware**: code applied to every request or response.
- **Dev proxy**: Vite forwarding `/api` to the Spring app in development.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Type-safe API boundaries are a big productivity gain: tRPC and GraphQL codegen in TypeScript stacks, OpenAPI generators for polyglot stacks. With a Spring backend, springdoc plus openapi-typescript gives end-to-end types with little effort.

**In this track.** The client returns [promises]({{ site.baseurl }}/web/event-loop/) wrapped by [composables]({{ site.baseurl }}/web/composables/) and [stores]({{ site.baseurl }}/web/pinia/); errors follow [Problem Details]({{ site.baseurl }}/api/error-contracts/) and feed [forms]({{ site.baseurl }}/web/forms-validation/); auth and CSRF details are in [auth in the SPA]({{ site.baseurl }}/web/auth-in-spa/); local development uses the [Vite proxy]({{ site.baseurl }}/web/vite/). The API itself comes from the [API track]({{ site.baseurl }}/api/openapi/).

**Where it shows up.** `src/api/` folders, generated `schema.d.ts` files, CI steps regenerating types, and bugs where the frontend still sends a field the backend renamed.

</details>

## The idea

- **Generate types** from `/v3/api-docs` in CI (`openapi-typescript`), commit or build them; use a thin typed client.
- **One fetch wrapper** applying base URL, `credentials: 'include'`, CSRF header, JSON handling and error conversion.
- **Throw typed errors** carrying Problem Details; components branch on `status` or `type`.
- **Cancellation** via `AbortSignal` passed through from composables.
- **Timeouts:** `AbortSignal.timeout(ms)` for requests that shouldn't hang.
- **No business logic in the client module**; it's a transport layer.
- **Same-origin in dev** with the Vite proxy; same-origin in production via the BFF or reverse proxy, so no CORS.

## In code

```bash
# generate types from the running Spring app (springdoc)
npx openapi-typescript http://localhost:8080/v3/api-docs -o src/api/schema.d.ts
```

```typescript
// src/api/client.ts
import createClient from 'openapi-fetch';
import type { paths } from './schema';

export class ApiError extends Error {
  constructor(public problem: ProblemDetail) { super(problem.title); }
}

function csrfToken(): string {
  return decodeURIComponent(document.cookie.match(/XSRF-TOKEN=([^;]+)/)?.[1] ?? '');
}

export const api = createClient<paths>({ baseUrl: '/api', credentials: 'include' });
api.use({
  onRequest({ request }) {
    if (request.method !== 'GET') request.headers.set('X-XSRF-TOKEN', csrfToken());
    return request;
  },
  async onResponse({ response }) {
    if (response.status === 401) window.dispatchEvent(new CustomEvent('session-expired'));
    return response;
  },
});

// typed call: path, params and response types all come from the spec
export async function getOrder(id: string, signal?: AbortSignal) {
  const { data, error } = await api.GET('/orders/{id}', { params: { path: { id } }, signal });
  if (error) throw new ApiError(error as ProblemDetail);
  return data;                                      // typed as the OrderView schema
}
```

## Pitfalls & production gotchas

- **`fetch` doesn't reject on HTTP errors**: a 500 resolves normally; check `response.ok`.
- **Hand-written types drifting** from the backend.
- **Scattered fetch calls** with inconsistent headers and error handling.
- **Leaking tokens** by storing them in `localStorage` for an "Authorization" interceptor (see the auth page).
- **No handling of 401** mid-session, leaving users on broken screens.

## Interview angle

> **How do you keep frontend types in sync with a Spring API?** Generate TypeScript types or a client from the backend's OpenAPI spec as part of the build.
>
> **Does `fetch` throw on a 404 or 500?** No; it only rejects on network errors. You must check `response.ok` or the status.
>
> **How would you structure API calls in a Vue app?** A single typed client module with shared middleware for credentials, CSRF and errors, used by composables and stores.

## My notes

<p class="empty">Nothing here yet.</p>

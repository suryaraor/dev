---
layout: concept
track: web
n: 15
slug: auth-in-spa
title: "Authentication in the Vue App"
gist: "Let a BFF or the Spring app own the login and cookie, keep tokens out of JavaScript, send CSRF tokens, and treat router guards as UX."
layers: [client, filter]
permalink: /web/auth-in-spa/
---

<div class="intro" markdown="1">

**New to this? Start here.**

How does a Vue app know who's logged in, and how do its API calls prove it? The tempting answer (run OAuth in the browser, store a JWT in `localStorage`, attach it to every request) puts the token where any injected script can steal it.

The recommended setup keeps tokens on the server. The Spring Boot **BFF** (or a gateway) handles the OpenID Connect login and stores tokens in its session; the browser gets only an `HttpOnly` session cookie. The Vue app asks `/api/me` who the user is, sends the **CSRF** token on writes, redirects to the login endpoint when it gets a 401, and uses router guards purely to give a smooth experience.

**Words you'll meet below**

- **BFF**: the backend for frontend handling login and tokens.
- **Session cookie**: `HttpOnly`, `Secure`, `SameSite` cookie the browser sends automatically.
- **`/api/me`**: an endpoint returning the current user's profile and permissions.
- **CSRF token**: read from the `XSRF-TOKEN` cookie and sent as `X-XSRF-TOKEN`.
- **Silent re-login**: redirecting to the identity provider when the session expires, often without a password prompt if the provider session is alive.
- **Permission-based UI**: showing or hiding actions based on the user's roles.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The IETF's guidance for browser-based OAuth apps recommends the BFF pattern; libraries for running OAuth in the browser still exist, mainly for apps without a backend. Passkeys are making the login step itself passwordless.

**In this track.** It applies [OAuth login & the BFF]({{ site.baseurl }}/sec/oauth2-login/), [CSRF]({{ site.baseurl }}/sec/csrf/) and [sessions vs tokens]({{ site.baseurl }}/sec/sessions-vs-tokens/) to the frontend. The session lives in a [Pinia]({{ site.baseurl }}/web/pinia/) store; [router guards]({{ site.baseurl }}/web/vue-router/) use it; the [API client]({{ site.baseurl }}/web/api-calls/) handles 401s.

**Where it shows up.** Login and logout buttons, "session expired" handling, admin-only menu items, and security reviews of the frontend.

</details>

## The idea

- **Login**: navigate the browser (full page) to the BFF's `/oauth2/authorization/<provider>`; the BFF returns to the app with a session cookie.
- **Who am I**: on startup, call `/api/me`; store the result in a session store.
- **API calls**: `credentials: 'include'`, CSRF header on non-GET requests.
- **401 handling**: clear the session store, then send the user to login, preserving the current route.
- **Logout**: `POST /logout` (with CSRF), clear stores, optionally end the identity-provider session.
- **Permissions in the UI**: hide or disable what the user can't do, but rely on the backend for enforcement.

## In code

```typescript
// stores/session.ts
export const useSession = defineStore('session', () => {
  const user = ref<{ id: string; name: string; roles: string[] } | null>(null);
  let loaded: Promise<void> | null = null;

  function ensureLoaded() {
    loaded ??= fetch('/api/me', { credentials: 'include' })
      .then(r => (r.ok ? r.json() : null))
      .then(u => { user.value = u; });
    return loaded;
  }
  function login(redirect = location.pathname) {
    sessionStorage.setItem('afterLogin', redirect.startsWith('/') ? redirect : '/');   // internal paths only
    location.assign('/oauth2/authorization/acme');                                    // full-page navigation
  }
  async function logout() {
    await fetch('/logout', { method: 'POST', credentials: 'include', headers: { 'X-XSRF-TOKEN': csrfToken() } });
    user.value = null; loaded = null;
    useCart().$reset();
    location.assign('/');
  }
  const can = (role: string) => !!user.value?.roles.includes(role);
  return { user, ensureLoaded, login, logout, can };
});

// react to 401s from anywhere
window.addEventListener('session-expired', () => useSession().login(location.pathname));
```

```java
// Spring side: who am I
@GetMapping("/api/me")
Map<String, Object> me(@AuthenticationPrincipal OidcUser user) {
    return Map.of("id", user.getSubject(), "name", user.getFullName(),
                  "roles", user.getAuthorities().stream().map(GrantedAuthority::getAuthority).toList());
}
```

## Pitfalls & production gotchas

- **Tokens in `localStorage`**, readable by any XSS.
- **Router guards as the only protection** for admin pages.
- **Login via `fetch`** instead of a full-page redirect (the OAuth redirects can't be followed by `fetch` in a usable way).
- **Open redirects** through a `redirect` parameter.
- **Cached user data after logout** on shared machines.

## Interview angle

> **Where should a Vue app keep access tokens?** Ideally nowhere: a BFF keeps tokens server-side and the browser holds an `HttpOnly` session cookie.
>
> **How does the SPA know who is logged in?** It calls an endpoint like `/api/me` that returns the current user from the server session.
>
> **Are route guards a security control?** No; they improve UX. The backend must authorise every request.

## My notes

<p class="empty">Nothing here yet.</p>

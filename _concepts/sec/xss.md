---
layout: concept
track: sec
n: 16
slug: xss
title: "XSS: Cross-Site Scripting"
gist: "Attacker-controlled script running in your users' browsers; prevented by context-aware output encoding, safe frameworks and CSP."
layers: [client, controller]
permalink: /sec/xss/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**Cross-site scripting** is injection into a web page. If a user saves a product review containing `<script>...</script>` and your page displays it without encoding, every visitor's browser runs the attacker's script, with full access to the page: it can read data, act as the user, or steal tokens kept in JavaScript-readable storage.

Modern frameworks like Vue escape text by default, which prevents most XSS. The holes appear where developers bypass that escaping (`v-html`, `innerHTML`), build URLs from input, or serve user-uploaded files as HTML. **Content Security Policy** is the safety net when something slips through.

**Words you'll meet below**

- **Stored XSS**: malicious input saved and shown to other users.
- **Reflected XSS**: input from the request echoed back in the response.
- **DOM-based XSS**: frontend code writing untrusted data into the page unsafely.
- **Output encoding**: escaping data for the context it's placed in (HTML, attribute, URL, JavaScript).
- **Sanitisation**: removing dangerous parts from HTML that must be allowed (DOMPurify, OWASP Java HTML Sanitizer).
- **`v-html`**: Vue's directive for raw HTML, which bypasses escaping.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** XSS has been among the most common web vulnerabilities for two decades. Framework auto-escaping (React, Vue, Angular, Thymeleaf) changed it from a constant risk to a mostly opt-in one, and Trusted Types in browsers can enforce safe DOM APIs. It's now grouped under "Injection" in the OWASP Top 10.

**In this track.** XSS is [injection]({{ site.baseurl }}/sec/injection/) on the output side. It's why tokens shouldn't live in `localStorage` ([sessions vs tokens]({{ site.baseurl }}/sec/sessions-vs-tokens/)) and why [CSP]({{ site.baseurl }}/sec/security-headers/) matters. Upload handling ties to [file transfer]({{ site.baseurl }}/api/file-transfer/).

**Where it shows up.** Rich-text fields (comments, descriptions), markdown rendering, error pages that echo input, user-uploaded SVGs and HTML, and links built from user-supplied URLs.

</details>

## The idea

- **Let the framework escape:** Vue's text interpolation (the double-curly-brace syntax) and `v-text`/`v-bind`, Thymeleaf's `th:text`. Avoid `v-html` and `th:utext` with untrusted data.
- **If you must render user HTML** (rich text), sanitise with an allowlist (DOMPurify on the client, OWASP Java HTML Sanitizer on the server), ideally at write time and again at render.
- **URLs:** allow only `http`/`https` schemes in user-provided links (`javascript:` URLs execute).
- **JSON APIs:** return `application/json` with `nosniff`; never build HTML strings in the backend from input.
- **Uploads:** serve user files with `Content-Disposition: attachment` or from a separate domain.
- **CSP** without `'unsafe-inline'` as defence in depth.
- **`HttpOnly` cookies** so a successful XSS can't read the session id.

## In code

```html
<!-- Vue: safe by default -->
<p v-text="review.text"></p>       <!-- text, escaped; same as double-brace interpolation -->

<!-- dangerous with untrusted data -->
<div v-html="review.html"></div>

<!-- sanitise first if HTML is required -->
<div v-html="DOMPurify.sanitize(review.html)"></div>
```

```java
// server-side sanitising of rich text at write time
PolicyFactory policy = Sanitizers.FORMATTING.and(Sanitizers.LINKS).and(Sanitizers.BLOCKS);
String safeHtml = policy.sanitize(request.descriptionHtml());

// links: allow only http(s)
static boolean safeUrl(String url) {
    try { String s = URI.create(url).getScheme(); return "https".equalsIgnoreCase(s) || "http".equalsIgnoreCase(s); }
    catch (IllegalArgumentException e) { return false; }
}
```

## Pitfalls & production gotchas

- **`v-html` "just for formatting"** with data that came from users.
- **Markdown renderers** that allow raw HTML by default.
- **`javascript:` links** in user profiles.
- **SVG uploads**, which can contain scripts when served inline.
- **Error messages echoing input** (`"Unknown product: <img src=x onerror=...>"`) in HTML responses.

## Interview angle

> **What is XSS?** Injecting script into pages viewed by other users, so it runs in their browsers with their privileges.
>
> **How do you prevent XSS?** Framework auto-escaping, avoiding raw HTML sinks, sanitising necessary HTML with an allowlist, validating URLs, and CSP as a backstop.
>
> **Why does XSS matter for token storage?** Any script on the page can read `localStorage`; `HttpOnly` cookies aren't readable by JavaScript.

## My notes

<p class="empty">Nothing here yet.</p>

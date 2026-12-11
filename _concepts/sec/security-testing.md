---
layout: concept
track: sec
n: 20
slug: security-testing
title: "Testing Security"
gist: "Prove your access rules with spring-security-test, scan dependencies and code in CI, and add dynamic scans and pen tests where risk justifies them."
layers: [client, filter, controller]
permalink: /sec/security-testing/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Security rules are code, and like any code they break when someone changes a matcher, renames a role or adds an endpoint without thinking about who may call it. Unlike most bugs, a broken access rule doesn't fail loudly; everything keeps working, for everyone, including people who shouldn't have access.

So security needs **tests**: unit and slice tests that assert who can and can't call each endpoint, automated **scans** of dependencies and code in CI, dynamic scanning of the running app, and periodic manual **penetration tests** for high-risk systems.

**Words you'll meet below**

- **spring-security-test**: Spring's support for testing with mock users, JWTs and CSRF tokens.
- **SAST**: static application security testing, scanning source code (Semgrep, CodeQL, SonarQube).
- **SCA**: scanning dependencies for known CVEs (Dependabot, OWASP Dependency-Check, Snyk, Trivy).
- **DAST**: dynamic testing of a running app (OWASP ZAP).
- **Penetration test**: a manual, expert attempt to break in.
- **Negative test**: a test asserting that something is *denied*.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** "Shift left" puts security checks into developers' daily workflow instead of a yearly audit. Automated tools catch known patterns and vulnerable libraries; access-control flaws and business-logic abuse still need tests that encode your rules and human review.

**In this track.** Tests here verify [authorization]({{ site.baseurl }}/sec/authorization/), [CSRF]({{ site.baseurl }}/sec/csrf/), [resource server]({{ site.baseurl }}/sec/resource-server/) configuration and the [OWASP]({{ site.baseurl }}/sec/owasp-top-10/) categories. Spring's test slices are covered in [testing slices]({{ site.baseurl }}/boot/testing-slices/).

**Where it shows up.** `@WebMvcTest` classes with `jwt()` and `@WithMockUser`, CI pipelines with dependency and secret scanning, and annual pen-test reports.

</details>

## The idea

- **For each endpoint, test at least:** anonymous gets 401, wrong role or scope gets 403, another user's object gets 404, right user succeeds.
- **Test CSRF** on cookie-authenticated apps: a `POST` without a token gets 403.
- **Fail closed tests:** a test that enumerates all mapped endpoints and asserts each requires authentication unless it's on an explicit public list.
- **CI scanning:** dependency scanning on every build, SAST rules for injection and crypto misuse, secret scanning, container image scanning.
- **DAST** (ZAP baseline) against a test deployment; pen tests before major launches.

## In code

```java
@WebMvcTest(InvoiceController.class)
@Import(SecurityConfig.class)
class InvoiceSecurityTest {
    @Autowired MockMvc mvc;
    @MockitoBean InvoiceService service;

    @Test void anonymousIsRejected() throws Exception {
        mvc.perform(get("/api/invoices/1")).andExpect(status().isUnauthorized());
    }

    @Test void missingScopeIsForbidden() throws Exception {
        mvc.perform(get("/api/invoices/1").with(jwt().authorities(new SimpleGrantedAuthority("SCOPE_profile"))))
           .andExpect(status().isForbidden());
    }

    @Test void otherCustomersInvoiceIsNotFound() throws Exception {
        when(service.get(1L, "alice")).thenThrow(new NotFoundException());
        mvc.perform(get("/api/invoices/1").with(jwt().jwt(j -> j.subject("alice"))
                    .authorities(new SimpleGrantedAuthority("SCOPE_invoices.read"))))
           .andExpect(status().isNotFound());
    }

    @Test @WithMockUser
    void postWithoutCsrfIsRejected() throws Exception {      // cookie-session app
        mvc.perform(post("/account/email").param("email", "x@y.z")).andExpect(status().isForbidden());
    }
}
```

```yaml
# CI excerpt (GitHub Actions)
- uses: github/codeql-action/analyze@v3
- run: ./mvnw org.owasp:dependency-check-maven:check -DfailBuildOnCVSS=7
- uses: zaproxy/action-baseline@v0.14.0
  with: { target: "https://staging.acme.com" }
```

## Pitfalls & production gotchas

- **Only happy-path tests** with an admin user, which pass even when everything is open.
- **Tests that mock security away** (`addFilters = false`) and so test nothing about access.
- **Scanner noise ignored** until real criticals get lost; triage and suppress with justification.
- **Pen tests as the only control**, once a year, while code ships daily.

## Interview angle

> **How do you test Spring Security rules?** Slice or integration tests with spring-security-test (`jwt()`, `@WithMockUser`, `csrf()`), asserting both allowed and denied cases.
>
> **SAST vs DAST vs SCA?** Source code analysis / testing the running app / scanning dependencies for known vulnerabilities.
>
> **What security tests would you write for a new endpoint?** Anonymous denied, wrong role denied, another user's data hidden, correct user allowed, and CSRF if cookies are used.

## My notes

<p class="empty">Nothing here yet.</p>

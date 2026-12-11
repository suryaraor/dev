---
layout: concept
track: sec
n: 17
slug: owasp-top-10
title: "The OWASP Top 10 for Java Developers"
gist: "The ten most critical web application risk categories, with the Spring-specific way to prevent each."
layers: [client, filter, controller, service, db]
permalink: /sec/owasp-top-10/
---

<div class="intro" markdown="1">

**New to this? Start here.**

The **OWASP Top 10** is a regularly updated list of the most critical security risks in web applications, based on data from thousands of real applications. It's the shared vocabulary of security teams, auditors and interviewers: "is this app protected against the OWASP Top 10?" is a common requirement.

It's not a checklist of specific bugs but of categories. For each, there's a practical answer in a Spring Boot application, and most of those answers are covered elsewhere in this track. This page maps the list to what you actually do.

**Words you'll meet below**

- **OWASP**: the Open Worldwide Application Security Project, a non-profit producing free security guidance.
- **Top 10**: the flagship awareness list, updated every few years (2021, 2025).
- **API Security Top 10**: a companion list specific to APIs.
- **SSRF**: server-side request forgery, making the server call URLs an attacker chooses.
- **SCA**: software composition analysis, scanning dependencies for known vulnerabilities.
- **CVE**: a public identifier for a known vulnerability.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** OWASP also publishes the ASVS (a detailed verification standard), cheat sheets for nearly every topic, and tools like ZAP and Dependency-Check. The 2025 list keeps broken access control at the top, adds software supply chain failures, and folds SSRF into broken access control.

**In this track.** Each category links to its page: [authorization]({{ site.baseurl }}/sec/authorization/), [password storage]({{ site.baseurl }}/sec/password-storage/) and [TLS]({{ site.baseurl }}/sec/tls/), [injection]({{ site.baseurl }}/sec/injection/) and [XSS]({{ site.baseurl }}/sec/xss/), [security headers]({{ site.baseurl }}/sec/security-headers/), [secrets]({{ site.baseurl }}/sec/secrets-management/), [authentication]({{ site.baseurl }}/sec/authentication/), and [security testing]({{ site.baseurl }}/sec/security-testing/).

**Where it shows up.** Penetration test reports, customer security questionnaires, secure coding training and interviews.

</details>

## The idea

The 2025 list (with Spring practices):

1. **Broken access control:** object-level checks, deny by default, tenant isolation, and SSRF protection (allowlist outbound destinations). See [authorization]({{ site.baseurl }}/sec/authorization/).
2. **Security misconfiguration:** Actuator endpoints exposed, default credentials, verbose errors, permissive CORS, debug mode. Lock down `management.endpoints.web.exposure`.
3. **Software supply chain failures:** vulnerable or malicious dependencies and build pipeline compromise. Dependabot or Renovate, OWASP Dependency-Check or Snyk, pinned versions, signed artifacts, SBOMs.
4. **Cryptographic failures:** TLS everywhere, correct password hashing, no home-made crypto, encrypt sensitive data at rest.
5. **Injection:** parameterised queries, output encoding, no input evaluation (SQL, XSS, commands, SpEL).
6. **Insecure design:** threat modelling, business-rule abuse limits (rate limits on coupons, OTPs).
7. **Authentication failures:** MFA, brute-force protection, secure session handling, delegate to an identity provider.
8. **Software and data integrity failures:** unsigned updates, unsafe deserialisation (never Java-deserialise untrusted data; restrict Jackson polymorphic typing).
9. **Logging and alerting failures:** log security events (logins, access denied), alert on them, never log secrets.
10. **Mishandling of exceptional conditions:** failing open on errors, leaking stack traces, inconsistent error handling. Fail closed; use a single error contract.

## In code

```yaml
# misconfiguration hardening for Actuator
management:
  endpoints:
    web:
      exposure:
        include: health, info, prometheus
  endpoint:
    health:
      show-details: when-authorized
server:
  error:
    include-stacktrace: never
    include-message: never
```

```java
// SSRF guard for user-supplied webhook URLs
static void assertPublicHttps(URI uri) throws UnknownHostException {
    if (!"https".equals(uri.getScheme())) throw new BadRequestException("https only");
    for (InetAddress a : InetAddress.getAllByName(uri.getHost()))
        if (a.isLoopbackAddress() || a.isSiteLocalAddress() || a.isLinkLocalAddress() || a.isAnyLocalAddress())
            throw new BadRequestException("internal addresses not allowed");   // also re-check at connect time
}
```

## Pitfalls & production gotchas

- **Treating the list as complete**: it covers categories, not every risk in your domain.
- **Scanner-driven security**: tools find misconfigurations and known CVEs, rarely access control flaws, which need tests and reviews.
- **Exposed Actuator** (`/actuator/env`, `/actuator/heapdump`) leaking secrets: a very common real finding.
- **Java deserialisation** of untrusted input, the root of many critical CVEs.

## Interview angle

> **What's number one in the OWASP Top 10 and how do you prevent it?** Broken access control: deny by default and check authorization, including object ownership, on the server for every action.
>
> **Give an example of security misconfiguration in Spring Boot.** Exposing all Actuator endpoints, including `env` and `heapdump`, without authentication.
>
> **What is SSRF?** Making a server fetch a URL chosen by the attacker, often to reach internal services or cloud metadata endpoints.

## My notes

<p class="empty">Nothing here yet.</p>

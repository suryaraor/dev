---
layout: concept
track: boot
n: 6
slug: profiles
title: "Profiles & Environments"
gist: "Named profiles switch on extra configuration and beans for a given environment, without changing the build."
layers: [container]
permalink: /boot/profiles/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Your laptop uses an in-memory or local database; production uses a managed PostgreSQL with connection limits and TLS. You don't want two builds for that.

A **profile** is a name, such as `dev` or `prod`, that you activate when the application starts. Spring then loads the matching configuration file (`application-prod.yml`) on top of the base one, and creates any beans marked with `@Profile("prod")`. Same jar, different behaviour.

**Words you'll meet below**

- **Profile**: a named set of configuration and beans, switched on at startup.
- **Active profile**: the profiles currently switched on, set with `spring.profiles.active`.
- **Profile group**: one name that switches on several profiles together.
- **`@Profile`**: an annotation that registers a bean only when a profile is active.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Every serious deployment has several environments (local, CI, staging, production). Profiles are Spring's way of expressing them, in the same spirit as Rails environments or Node's `NODE_ENV`. Modern practice keeps the differences small and pushes most of them into [externalized configuration]({{ site.baseurl }}/boot/externalized-config/) supplied by the platform.

**In this track.** Profiles sit on top of [externalized configuration]({{ site.baseurl }}/boot/externalized-config/) and act like a switch for [auto-configuration]({{ site.baseurl }}/boot/auto-configuration/) and your own [`@Configuration` classes]({{ site.baseurl }}/boot/component-scan/). [Test slices]({{ site.baseurl }}/boot/testing-slices/) often activate a `test` profile.

**Where it shows up.** Local development with Docker Compose or Testcontainers, CI pipelines, and the occasional production incident where a `dev` setting (like `ddl-auto: create-drop`, see [schema migrations]({{ site.baseurl }}/jpa/schema-migrations/)) was active in the wrong place.

</details>

## The idea

- Activate with `spring.profiles.active=prod` (environment variable `SPRING_PROFILES_ACTIVE=prod`).
- `application-{profile}.yml` loads after `application.yml`, so its values win.
- One YAML file can hold several documents separated by `---`, each with `spring.config.activate.on-profile`.
- Profile groups: `spring.profiles.group.prod=prod-db,prod-observability`.
- `spring.profiles.default` applies when nothing is active.

## In code

```yaml
# application.yml
spring:
  datasource:
    url: jdbc:postgresql://localhost:5432/shop
---
spring:
  config:
    activate:
      on-profile: prod
  datasource:
    url: ${DB_URL}
    hikari:
      maximum-pool-size: 30
```

```java
@Configuration
class NotifierConfig {
    @Bean @Profile("!prod")
    Notifier logNotifier() { return msg -> log.info("would send: {}", msg); }

    @Bean @Profile("prod")
    Notifier smsNotifier(SmsClient sms) { return sms::send; }
}
```

## Pitfalls & production gotchas

- **Too many profiles.** `dev`, `dev2`, `qa`, `uat`, `perf`, `prod-east`... each a full copy of config. Keep profiles for differences in *kind* (which beans exist) and use environment variables for differences in *value*.
- **Testing a different app than you ship.** If `prod` swaps out half the beans, your tests (run under `test`) don't cover production wiring. Keep profile-specific beans rare.
- **`spring.profiles.active` inside a profile file** is not allowed in Boot 2.4+; use groups.
- **No profile active in production.** Then `default` applies; make sure that is safe, or fail fast when it isn't set.

## Interview angle

> **How do you configure different environments in Spring Boot?** Profile-specific property files plus environment variables, with `@Profile` for the few beans that differ.
>
> **What does `@Profile("!prod")` mean?** Register the bean whenever `prod` is not active.
>
> **What's a profile group?** One profile name that activates several others, introduced in Boot 2.4.

## My notes

<p class="empty">Nothing here yet.</p>

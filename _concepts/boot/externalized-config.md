---
layout: concept
track: boot
n: 5
slug: externalized-config
title: "Externalized Configuration & @ConfigurationProperties"
gist: "Settings live outside the code, in files, environment variables and secrets, and bind to typed, validated Java objects."
layers: [container]
permalink: /boot/externalized-config/
---

<div class="intro" markdown="1">

**New to this? Start here.**

The same build of your application should run on your laptop, in test and in production. What changes is the **configuration**: database URLs, credentials, timeouts, feature switches.

Spring Boot reads settings from many places (an `application.yml` file, environment variables, command-line arguments, mounted secrets) and merges them, with a fixed rule for which source wins. You can read a single value with `@Value`, but the better way is `@ConfigurationProperties`: a small typed class that receives a whole group of related settings and can validate them at startup.

**Words you'll meet below**

- **Property**: a key and value, such as `server.port=8080`.
- **Property source**: one place properties come from: a file, environment variables, system properties and so on.
- **Relaxed binding**: `SHOP_PAYMENT_TIMEOUT`, `shop.payment.timeout` and `shop.payment-timeout` all mean the same setting.
- **`@ConfigurationProperties`**: binds a prefix of properties onto a Java object.
- **`Environment`**: Spring's view of all property sources and active profiles.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The [Twelve-Factor App](https://12factor.net/config) says: store config in the environment, never in code. That rule is what makes one immutable artifact promotable from test to production, a key part of [reproducible](https://suryarao.in/msds/pds/reproducibility/) delivery. Kubernetes ConfigMaps and Secrets, Vault and AWS Parameter Store are all ways of feeding that environment.

**In this track.** [Profiles]({{ site.baseurl }}/boot/profiles/) layer extra property files on top. Most [auto-configuration]({{ site.baseurl }}/boot/auto-configuration/) conditions are decided by properties. [Bean Validation]({{ site.baseurl }}/boot/validation/) is what lets a properties class fail fast on a bad value.

**Where it shows up.** Every deployment pipeline. Most production incidents involving "works on my machine" are configuration, and most leaked credentials are secrets committed to `application.yml`.

</details>

## The idea

Common sources, highest priority first:

1. Command-line arguments (`--server.port=9090`).
2. `SPRING_APPLICATION_JSON`.
3. OS environment variables.
4. Java system properties.
5. Profile-specific files (`application-prod.yml`), outside the jar before inside it.
6. `application.yml` / `application.properties`, outside the jar before inside it.
7. Defaults in code.

`spring.config.import` pulls in extra sources such as `configtree:/run/secrets/` (Kubernetes secret mounts) or Vault.

## In code

```yaml
# application.yml
shop:
  payment:
    base-url: https://payments.example.com
    timeout: 3s
    retries: 2
```

```java
@ConfigurationProperties(prefix = "shop.payment")
@Validated
public record PaymentProperties(
        @NotNull URI baseUrl,
        @DurationUnit(ChronoUnit.SECONDS) Duration timeout,
        @Min(0) @Max(5) int retries) { }

@SpringBootApplication
@ConfigurationPropertiesScan
public class ShopApplication { /* ... */ }

@Service
class PaymentClient {
    PaymentClient(PaymentProperties props) { /* props.timeout() is a Duration */ }
}
```

In production, override with an environment variable: `SHOP_PAYMENT_TIMEOUT=5s`.

## Pitfalls & production gotchas

- **Secrets in the repo.** Keep `application.yml` free of passwords; read them from the environment or a secret store. Rotate anything that was ever committed.
- **`@Value` sprawl.** Dozens of `@Value("${...}")` strings are untyped, unvalidated and impossible to find. Group them into `@ConfigurationProperties`.
- **Typos fail silently.** A misspelled key is simply ignored. `@Validated` with `@NotNull` turns that into a startup failure, which is what you want.
- **Environment variable names.** Dots and dashes become underscores and letters go uppercase; list indexes become `_0_`.
- **Config that needs a restart.** Most beans read properties once. Changing a ConfigMap does not change a running pod unless something reloads it.

## Interview angle

> **What's the precedence of Spring Boot property sources?** Command line over environment variables over profile-specific files over `application.yml`, with external files beating packaged ones.
>
> **`@Value` or `@ConfigurationProperties`?** `@ConfigurationProperties` for anything grouped: typed, validated, relaxed binding, IDE metadata. `@Value` for an occasional one-off.
>
> **How do you handle secrets?** Environment variables or mounted secrets (Kubernetes, Vault), never the repository.

## My notes

<p class="empty">Nothing here yet.</p>

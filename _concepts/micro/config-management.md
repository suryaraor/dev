---
layout: concept
track: micro
n: 8
slug: config-management
title: "Configuration Across Many Services"
gist: "One build, many environments: configuration from the platform, secrets from a vault, feature flags for behaviour, and no config drift."
layers: [container, service]
permalink: /micro/config-management/
---

<div class="intro" markdown="1">

**New to this? Start here.**

With one application, configuration is a few YAML files. With thirty services in four environments, it's 120 combinations of URLs, timeouts, credentials and feature switches, and a typo in one of them can take down production. **Configuration management** is about keeping that sane.

The principles: build **one artifact** and configure it per environment from outside (the twelve-factor rule); keep configuration in **version control** and reviewed like code; put **secrets** in a vault, not in config repos; and use **feature flags** to change behaviour without redeploying. Spring Boot reads from all these sources with the same `@ConfigurationProperties` model.

**Words you'll meet below**

- **Twelve-factor config**: configuration in the environment, separate from code.
- **ConfigMap / Secret**: Kubernetes objects holding configuration and secrets.
- **Spring Cloud Config**: a server providing configuration from Git to Spring apps.
- **Config drift**: environments differing in unintended ways.
- **Feature flag**: a runtime switch for behaviour, per environment, user or percentage.
- **Dynamic refresh**: changing configuration without restarting.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** GitOps (Argo CD, Flux) made "configuration in Git, applied by automation" the standard on Kubernetes. Feature-flag services (LaunchDarkly, Unleash, OpenFeature as the standard API) decouple releases from deployments.

**In this track.** It extends Spring's [externalized configuration]({{ site.baseurl }}/boot/externalized-config/) and [profiles]({{ site.baseurl }}/boot/profiles/) to a fleet; secrets follow [secrets management]({{ site.baseurl }}/sec/secrets-management/); timeouts and limits configured here drive [resilience]({{ site.baseurl }}/micro/timeouts-retries/).

**Where it shows up.** Helm values and Kustomize overlays, `spring.config.import`, Spring Cloud Config servers, feature-flag dashboards, and incidents caused by a configuration change.

</details>

## The idea

- **Defaults in the app** (`application.yml`), **environment overrides** from the platform (env vars, mounted ConfigMaps), **secrets** from a vault.
- **Typed, validated properties** (`@ConfigurationProperties` with `@Validated`) so bad configuration fails at startup, not at 2 a.m.
- **Config changes are deployments**: reviewed, versioned, rolled out gradually, and revertible.
- **Avoid per-environment profiles in the artifact** for things the platform should provide (URLs, sizes); keep profiles for genuinely different behaviour.
- **Feature flags** for behaviour; remove them when the rollout is done.
- **Dynamic refresh** sparingly; restarts with rolling deploys are simpler and safer for most settings.

## In code

```java
@ConfigurationProperties("inventory")
@Validated
public record InventoryProperties(
        @NotNull URI baseUrl,
        @NotNull @DurationMin(millis = 50) Duration timeout,
        @Min(0) @Max(5) int retries) { }
```

```yaml
# Kubernetes ConfigMap mounted as a directory, read with configtree
apiVersion: v1
kind: ConfigMap
metadata: { name: orders-config }
data:
  inventory.base-url: http://inventory.shop.svc.cluster.local
  inventory.timeout: 800ms
  inventory.retries: "2"
---
# application.yml
spring:
  config:
    import: optional:configtree:/etc/config/
```

```java
// feature flag via OpenFeature
boolean newCheckout = features.getBooleanValue("new-checkout", false,
        new ImmutableContext(customerId, Map.of("country", new Value(country))));
```

## Pitfalls & production gotchas

- **Different artifacts per environment**, so what you tested isn't what you deploy.
- **Secrets in ConfigMaps or Git**.
- **Unvalidated configuration** failing at first use, in production.
- **Flag debt**: hundreds of old flags making code paths impossible to reason about.
- **Global config changes** applied to all services at once with no canary.

## Interview angle

> **How do you manage configuration for many services and environments?** One artifact, environment-specific config from the platform (versioned in Git), secrets from a vault, typed and validated properties, and changes rolled out like code.
>
> **What is the twelve-factor rule for configuration?** Keep config in the environment, separate from code, so one build runs everywhere.
>
> **Feature flags vs configuration?** Flags control behaviour at runtime, often per user or percentage, to decouple release from deployment; configuration describes the environment.

## My notes

<p class="empty">Nothing here yet.</p>

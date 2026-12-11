---
layout: concept
track: ops
n: 16
slug: feature-flags
title: "Feature Flags & Progressive Release"
gist: "Ship code dark, turn features on per user, percentage or tenant, and switch them off instantly without a deploy."
layers: [service, container]
permalink: /ops/feature-flags/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A **feature flag** is a runtime switch around a code path: `if (flags.isEnabled("new-checkout", user)) { ... }`. It separates **deploying** code from **releasing** a feature. You can merge unfinished work to main behind a flag, enable a feature for internal users first, roll it out to 5% of customers, and turn it off in seconds if it misbehaves, all without a deployment.

Flags are powerful and easy to abuse. Each one is a branch in your code and your tests; hundreds of stale flags turn a codebase into a maze. Good practice treats flags as temporary by default, with owners and expiry dates, and uses a proper flag service (OpenFeature with a provider like Unleash, flagd or a commercial service) rather than scattered properties.

**Words you'll meet below**

- **Release flag**: temporary, gates an in-progress or new feature.
- **Ops flag / kill switch**: turns off an expensive or risky path under load or incidents.
- **Experiment flag**: A/B testing variants with measurement.
- **Permission flag**: long-lived, enables features per plan or tenant.
- **Targeting**: rules deciding who sees a flag (user, tenant, percentage, region).
- **OpenFeature**: a CNCF standard API for feature flagging with pluggable providers.
- **Flag debt**: stale flags left in the code.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Flags enabled trunk-based development at companies like Flickr, Facebook and Google. Martin Fowler's article on feature toggles categorises them. OpenFeature standardises the SDK so you can switch providers.

**In this track.** Flags complement [deployment strategies]({{ site.baseurl }}/ops/deployment-strategies/) and [CI/CD]({{ site.baseurl }}/ops/ci-pipelines/); configuration-based switches overlap with [Kubernetes config]({{ site.baseurl }}/ops/k8s-config/) and [profiles]({{ site.baseurl }}/boot/profiles/). Testing both flag states belongs in the testing track.

**Where it shows up.** Gradual rollouts, beta programs, kill switches during incidents, A/B tests, per-tenant enterprise features, and cleanup tickets for old flags.

</details>

## The idea

- **Default off and safe**: if the flag service is unavailable, the code falls back to a safe default.
- **Evaluate in one place** per request (resolve flags at the edge of a use case), not scattered deep in code.
- **Consistent targeting**: hash user or tenant ids so the same user sees the same variant.
- **Owner and expiry** for each release flag; remove the flag and dead code after full rollout.
- **Test both paths** while the flag exists.
- **Audit changes**: who flipped what, when.
- **Kill switches** for expensive features you may need to disable under load.

## In code

```java
// OpenFeature API with any provider (flagd, Unleash, a vendor SDK)
@Configuration
class FlagsConfig {
    @Bean Client featureClient() {
        OpenFeatureAPI api = OpenFeatureAPI.getInstance();
        api.setProviderAndWait(new FlagdProvider());
        return api.getClient("orders");
    }
}

@Service
class CheckoutService {
    private final Client flags;
    CheckoutService(Client flags) { this.flags = flags; }

    public Receipt checkout(Customer c, Cart cart) {
        var ctx = new ImmutableContext(c.id(), Map.of("tenant", new Value(c.tenantId()), "country", new Value(c.country())));
        boolean newPricing = flags.getBooleanValue("new-pricing-engine", false, ctx);   // safe default: false
        return newPricing ? pricingV2.checkout(c, cart) : pricingV1.checkout(c, cart);
    }
}
```

```yaml
# flagd flag definition: 10% rollout plus all internal users
flags:
  new-pricing-engine:
    state: ENABLED
    defaultVariant: "off"
    variants: { "on": true, "off": false }
    targeting:
      if:
        - { ends_with: [{ var: email }, "@acme.com"] }
        - "on"
        - { fractional: [["on", 10], ["off", 90]] }
```

## Pitfalls & production gotchas

- **Flag debt**: hundreds of flags nobody dares to remove.
- **Unsafe defaults**, turning features on for everyone when the flag service fails.
- **Flags deep inside loops** evaluated thousands of times per request.
- **Only testing the "on" path**, so the fallback silently breaks.
- **Long-lived flags used as configuration**, without the governance configuration gets.

## Interview angle

> **What problems do feature flags solve?** Decoupling deploy from release, enabling gradual rollouts, quick rollbacks without deploys, testing in production with limited audiences, and trunk-based development.
>
> **What are the risks?** Code complexity, untested combinations, stale flags and unsafe defaults.
>
> **How do you keep flags under control?** Owners and expiry dates, removal after rollout, tests for both paths, and auditing flag changes.

## My notes

<p class="empty">Nothing here yet.</p>

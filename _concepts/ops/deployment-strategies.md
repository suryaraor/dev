---
layout: concept
track: ops
n: 14
slug: deployment-strategies
title: "Deployment Strategies: Rolling, Blue-Green & Canary"
gist: "Release new versions without downtime and limit the blast radius: replace gradually, switch environments, or expose a small share of traffic first."
layers: [container]
permalink: /ops/deployment-strategies/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Deploying a new version is the riskiest routine thing you do. Every strategy is a trade-off between speed, cost, and how many users a bad release can hurt before you notice.

A **rolling update** (Kubernetes' default) replaces pods a few at a time; cheap and simple, but old and new versions run side by side and rollback is another rollout. **Blue-green** runs the new version beside the old one and switches all traffic at once; instant rollback, double resources. **Canary** sends a small share of traffic (say 5%) to the new version, compares its metrics against the old, and increases gradually; the smallest blast radius, but it needs good metrics and traffic control. **Feature flags** decouple deploying code from releasing features.

**Words you'll meet below**

- **Rolling update**: gradual pod replacement.
- **Blue-green**: two full environments with a traffic switch.
- **Canary**: a small share of traffic to the new version, increased step by step.
- **Progressive delivery**: automated canaries with metric-based promotion or rollback (Argo Rollouts, Flagger).
- **Blast radius**: how many users a failure affects.
- **Rollback / roll forward**: return to the previous version / fix with a new release.
- **Shadow traffic**: copying real requests to the new version without returning its responses.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Blue-green and canary come from large web companies' practice of reducing release risk; progressive delivery tools automate them on Kubernetes and service meshes. The key enabler is backward compatibility: during any non-instant switch, two versions run together.

**In this track.** Strategies rely on [probes]({{ site.baseurl }}/ops/probes/), traffic control from [networking]({{ site.baseurl }}/ops/k8s-networking/) or a [service mesh]({{ site.baseurl }}/micro/service-mesh/), [GitOps]({{ site.baseurl }}/ops/gitops/) to apply changes, [feature flags]({{ site.baseurl }}/ops/feature-flags/) and [backward-compatible migrations]({{ site.baseurl }}/ops/zero-downtime-migrations/). Metrics for canary analysis follow [RED metrics]({{ site.baseurl }}/obs/metric-design/) and [SLOs]({{ site.baseurl }}/obs/slos/).

**Where it shows up.** Release processes, Argo Rollouts configs, incident reviews ("we rolled out to 100% at once"), and Friday deployment debates.

</details>

## The idea

| Strategy | Downtime | Extra cost | Rollback | Blast radius | Needs |
|---|---|---|---|---|---|
| Recreate | Yes | None | Redeploy | Everyone | Nothing |
| Rolling | No | Small surge | New rollout | Grows during rollout | Readiness probes, compatibility |
| Blue-green | No | Double for a while | Instant switch | Everyone after switch | Two environments, routing |
| Canary | No | Small | Fast (shift traffic back) | Small share first | Traffic splitting, good metrics |

Across all of them:

- **Two versions coexist** (except recreate): APIs, messages and database schemas must be compatible both ways.
- **Automate the decision** for canaries: error rate and latency compared with the stable version.
- **Separate deploy from release** with feature flags for risky features.
- **Practise rollback** so it's fast and boring.

## In code

```yaml
# Argo Rollouts canary with automated analysis
apiVersion: argoproj.io/v1alpha1
kind: Rollout
metadata: { name: orders }
spec:
  replicas: 6
  selector: { matchLabels: { app: orders } }
  template: { ... }                      # same pod template as a Deployment
  strategy:
    canary:
      canaryService: orders-canary
      stableService: orders-stable
      trafficRouting: { plugins: { argoproj-labs/gatewayAPI: { httpRoute: orders, namespace: shop } } }
      steps:
        - setWeight: 5
        - pause: { duration: 10m }
        - analysis: { templates: [{ templateName: error-rate }] }
        - setWeight: 25
        - pause: { duration: 10m }
        - setWeight: 50
        - pause: { duration: 10m }
```

```yaml
# AnalysisTemplate: fail if the canary's 5xx rate exceeds 1%
apiVersion: argoproj.io/v1alpha1
kind: AnalysisTemplate
metadata: { name: error-rate }
spec:
  metrics:
    - name: http-5xx-ratio
      interval: 1m
      failureLimit: 2
      successCondition: result[0] < 0.01
      provider:
        prometheus:
          address: http://prometheus.monitoring:9090
          query: |
            sum(rate(http_server_requests_seconds_count{app="orders",version="canary",status=~"5.."}[2m]))
            / sum(rate(http_server_requests_seconds_count{app="orders",version="canary"}[2m]))
```

## Pitfalls & production gotchas

- **Incompatible changes** (renamed column, removed field) breaking the old version mid-rollout.
- **Canaries without metrics**, which are just slow rollouts.
- **Too little canary traffic** to detect problems statistically.
- **Blue-green with a shared database** and a non-compatible migration, making the "instant rollback" impossible.
- **Sticky sessions or caches** mixing versions in unexpected ways.

## Interview angle

> **Compare rolling, blue-green and canary deployments.** Rolling replaces gradually with low cost; blue-green switches all traffic between two environments with instant rollback; canary exposes a small share first and promotes based on metrics.
>
> **What makes zero-downtime deployments hard?** Old and new versions run simultaneously, so APIs, messages and schemas must be compatible across both.
>
> **Deploy vs release?** Deploying puts code in production; releasing exposes the feature to users, which feature flags can control separately.

## My notes

<p class="empty">Nothing here yet.</p>

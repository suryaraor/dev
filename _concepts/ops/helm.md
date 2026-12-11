---
layout: concept
track: ops
n: 10
slug: helm
title: "Packaging with Helm & Kustomize"
gist: "Template or overlay Kubernetes manifests so one service definition serves several environments without copy-paste."
layers: [container]
permalink: /ops/helm/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A real service needs a Deployment, Service, ConfigMap, HPA, PDB, NetworkPolicy, route, and service account: a few hundred lines of YAML. Multiply by dev, staging and production with small differences (replicas, resources, hostnames), and copy-paste quickly drifts.

**Helm** packages manifests as a **chart**: templates plus a `values.yaml` of parameters, installed as versioned **releases** that can be upgraded and rolled back. **Kustomize** (built into `kubectl`) takes another approach: plain YAML bases plus **overlays** that patch them per environment, with no templating language. Many organisations combine them: a shared Helm chart for all Spring Boot services, with per-service values.

**Words you'll meet below**

- **Chart**: a Helm package of templates and default values.
- **Values**: parameters overriding defaults per environment.
- **Release**: an installed instance of a chart, with revision history.
- **Template functions**: Go templates with Sprig helpers in Helm.
- **Kustomize base / overlay**: shared manifests / per-environment patches.
- **OCI chart registry**: storing charts in container registries.
- **Library chart**: a shared chart other charts depend on.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Helm is the de facto package manager for Kubernetes software (databases, operators, monitoring stacks ship as charts). Kustomize suits teams who prefer plain YAML. Newer options (CUE, cdk8s, Timoni) generate manifests from real programming languages.

**In this track.** Helm packages what [Kubernetes basics]({{ site.baseurl }}/ops/kubernetes-basics/), [config]({{ site.baseurl }}/ops/k8s-config/), [probes]({{ site.baseurl }}/ops/probes/) and [autoscaling]({{ site.baseurl }}/ops/resources-autoscaling/) define, and is deployed by [GitOps]({{ site.baseurl }}/ops/gitops/) or [CI/CD]({{ site.baseurl }}/ops/ci-pipelines/).

**Where it shows up.** `charts/` folders, `values-prod.yaml`, platform teams' "golden path" charts, and `helm upgrade` in pipelines.

</details>

## The idea

- **A shared chart** for standard Spring Boot services keeps probes, security contexts and labels consistent; services supply values.
- **Values per environment** in separate files; keep the diff between environments small and visible.
- **Restart on config change** with a checksum annotation.
- **Lint and render in CI** (`helm lint`, `helm template` plus a schema validator like kubeconform).
- **Pin chart versions** and store charts in an OCI registry.
- **Don't over-template**: if every field is a value, the chart becomes harder to read than plain YAML.

## In code

{% raw %}
```yaml
# templates/deployment.yaml (excerpt)
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ include "svc.fullname" . }}
  labels: {{- include "svc.labels" . | nindent 4 }}
spec:
  replicas: {{ .Values.replicas }}
  template:
    metadata:
      annotations:
        checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}
    spec:
      containers:
        - name: app
          image: "{{ .Values.image.repository }}@{{ .Values.image.digest }}"
          resources: {{- toYaml .Values.resources | nindent 12 }}
```

```yaml
# values-prod.yaml
replicas: 3
image: { repository: ghcr.io/acme/orders, digest: "sha256:4c1e..." }
resources: { requests: { cpu: "1", memory: 1Gi }, limits: { memory: 1Gi } }
route: { host: shop.acme.com, pathPrefix: /api/orders }
```

```bash
helm lint charts/svc
helm template orders charts/svc -f values-prod.yaml | kubeconform -strict
helm upgrade --install orders charts/svc -n shop -f values-prod.yaml --atomic --timeout 5m
helm history orders -n shop && helm rollback orders 41 -n shop
```
{% endraw %}

## Pitfalls & production gotchas

- **Copy-pasted charts per service**, drifting apart.
- **Secrets in values files** committed to Git.
- **Unrendered review**: approving template changes without looking at the generated YAML.
- **`--atomic` missing**, leaving half-applied failed releases.
- **Over-templating** making simple changes risky.

## Interview angle

> **What problem does Helm solve?** Packaging Kubernetes manifests as parameterised, versioned charts, so one definition serves many environments and releases can be upgraded and rolled back.
>
> **Helm vs Kustomize?** Helm uses templates and values with release management; Kustomize patches plain YAML bases with overlays and has no templating.
>
> **How do you restart pods when a ConfigMap changes with Helm?** Add a checksum of the rendered ConfigMap as a pod template annotation, so a change alters the template and triggers a rollout.

## My notes

<p class="empty">Nothing here yet.</p>

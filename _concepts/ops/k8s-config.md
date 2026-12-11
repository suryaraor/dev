---
layout: concept
track: ops
n: 6
slug: k8s-config
title: "ConfigMaps, Secrets & Spring Configuration"
gist: "Inject configuration through environment variables or mounted files, keep secrets in a real secret store, and roll pods when config changes."
layers: [container]
permalink: /ops/k8s-config/
---

<div class="intro" markdown="1">

**New to this? Start here.**

The same image runs in dev, staging and production, so everything that differs (database URLs, feature flags, pool sizes, API keys) must come from outside the image. In Kubernetes, **ConfigMaps** hold non-sensitive configuration and **Secrets** hold credentials; both can be exposed to containers as environment variables or as mounted files.

Spring Boot fits neatly: environment variables map to properties through relaxed binding (`SPRING_DATASOURCE_URL`), and `spring.config.import=configtree:` reads mounted files as properties. The important caveat: Kubernetes Secrets are only base64-encoded by default. Real protection needs encryption at rest, tight RBAC, and usually an external secret manager synchronised into the cluster.

**Words you'll meet below**

- **ConfigMap**: key-value configuration data.
- **Secret**: sensitive data, base64-encoded, access-controlled.
- **Env var vs mounted file**: fixed at container start / updatable in place (with a delay).
- **Config tree**: Spring Boot reading a directory of files as properties.
- **External Secrets Operator / CSI driver**: syncing secrets from Vault, AWS or GCP secret managers.
- **Sealed Secrets / SOPS**: encrypting secrets so they can be stored in Git.
- **Rollout on change**: restarting pods when configuration changes.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The Twelve-Factor App's "store config in the environment" principle underlies this. Spring Cloud Kubernetes can also read ConfigMaps directly and refresh them, but many teams prefer the simpler env-and-files approach plus rolling restarts.

**In this track.** It extends [Kubernetes basics]({{ site.baseurl }}/ops/kubernetes-basics/), feeds [Helm values]({{ site.baseurl }}/ops/helm/) and [GitOps]({{ site.baseurl }}/ops/gitops/), and relates to [externalised configuration]({{ site.baseurl }}/boot/externalized-config/), [config management]({{ site.baseurl }}/micro/config-management/) and [secrets management]({{ site.baseurl }}/sec/secrets-management/).

**Where it shows up.** `configmap.yaml` and `values-prod.yaml`, missing-variable startup failures, credential rotation, and secrets accidentally committed to Git.

</details>

## The idea

- **Non-secret config** in ConfigMaps, as env vars for simple values or a mounted `application.yaml` for larger structures.
- **Secrets** from an external manager via External Secrets Operator or the Secrets Store CSI driver; mount as files rather than env vars where possible (env vars leak into crash dumps and child processes).
- **Encrypt Secrets at rest** in etcd and restrict RBAC.
- **Roll pods on change**: env vars only update on restart; Helm's checksum annotation or Reloader triggers rollouts.
- **Fail fast** on missing configuration (`@Validated` `@ConfigurationProperties`).
- **Never** commit plaintext secrets; if you must keep them in Git, encrypt with Sealed Secrets or SOPS.

## In code

```yaml
apiVersion: v1
kind: ConfigMap
metadata: { name: orders-config }
data:
  SPRING_PROFILES_ACTIVE: prod
  ORDERS_PAYMENT_TIMEOUT: 3s
---
apiVersion: external-secrets.io/v1
kind: ExternalSecret
metadata: { name: orders-db }
spec:
  secretStoreRef: { name: aws-secrets, kind: ClusterSecretStore }
  target: { name: orders-db }
  data:
    - secretKey: password
      remoteRef: { key: prod/orders/db, property: password }
---
# in the Deployment's pod template
containers:
  - name: orders
    envFrom: [{ configMapRef: { name: orders-config } }]
    env:
      - name: SPRING_CONFIG_IMPORT
        value: "optional:configtree:/run/secrets/"
    volumeMounts:
      - { name: db, mountPath: /run/secrets/spring/datasource, readOnly: true }
volumes:
  - name: db
    secret: { secretName: orders-db }      # file "password" becomes spring.datasource.password
```

## Pitfalls & production gotchas

- **Treating base64 as encryption**.
- **Secrets as env vars printed** by debug endpoints, logs or crash reports.
- **Config changed but pods not restarted**, so half the fleet runs old settings.
- **Huge ConfigMaps** replacing proper configuration design.
- **Different config per environment baked into images**.

## Interview angle

> **ConfigMap vs Secret?** ConfigMaps hold non-sensitive config; Secrets hold credentials with tighter access control, though they're only base64-encoded unless encryption at rest is enabled.
>
> **How does a Spring Boot app read Kubernetes config?** Environment variables via relaxed binding, or mounted files via `spring.config.import=configtree:`.
>
> **How do you manage production secrets in Kubernetes?** Keep them in an external secret manager, sync them with an operator or CSI driver, encrypt at rest, and restrict access with RBAC.

## My notes

<p class="empty">Nothing here yet.</p>

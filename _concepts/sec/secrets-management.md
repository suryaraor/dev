---
layout: concept
track: sec
n: 18
slug: secrets-management
title: "Secrets Management"
gist: "Keep passwords, keys and tokens out of code and images, inject them at runtime from a vault, and rotate them without redeploying."
layers: [container, service]
permalink: /sec/secrets-management/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Every service has **secrets**: database passwords, API keys for payment providers, OAuth client secrets, signing keys. Where they live matters. A secret in `application.yml` committed to Git is visible to everyone with repository access, forever (Git history doesn't forget), and to anyone who gets a copy of the repo or image.

Good secrets management keeps secrets **out of code and images**, delivers them to the application at **runtime** from a protected store (a cloud secrets manager, HashiCorp Vault, Kubernetes secrets with encryption), limits who and what can read each one, and makes **rotation** routine.

**Words you'll meet below**

- **Secret**: any credential whose disclosure grants access.
- **Secrets manager / vault**: a service storing secrets encrypted, with access control and audit logs.
- **Rotation**: replacing a secret periodically or after exposure.
- **Dynamic secrets**: short-lived credentials generated on demand (Vault database secrets).
- **Workload identity**: a cloud identity for a running service, so it needs no static keys.
- **Secret scanning**: tools that detect secrets in code and commits (gitleaks, GitHub secret scanning).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Leaked credentials are one of the most common breach causes; public GitHub repositories are scanned by attackers within minutes of a push. The industry direction is fewer static secrets altogether: workload identity (AWS IAM roles, GCP workload identity, Azure managed identity) and short-lived credentials.

**In this track.** Secrets configure [OAuth clients]({{ site.baseurl }}/sec/oauth2/), [JWT signing]({{ site.baseurl }}/sec/jwt/) and [TLS]({{ site.baseurl }}/sec/tls/). Leaks are part of [security misconfiguration]({{ site.baseurl }}/sec/owasp-top-10/). The Spring side is [externalized configuration]({{ site.baseurl }}/boot/externalized-config/).

**Where it shows up.** `${DB_PASSWORD}` placeholders, Kubernetes `Secret` objects, Spring Cloud Vault and AWS Secrets Manager integrations, CI variables, and incident response after a key ends up in a public repo.

</details>

## The idea

- **Never commit secrets**: use placeholders resolved from environment variables or mounted files; add pre-commit and CI secret scanning.
- **Local development:** a git-ignored `.env` or `application-local.yml`, or a local Vault.
- **Production:** a secrets manager, injected as files or env vars at deploy time, or read by the app via Spring Cloud integrations. Prefer files over env vars (env vars leak into crash dumps, `/actuator/env`, child processes).
- **Least privilege:** each service reads only its own secrets.
- **Rotate**: support two valid credentials at once during rotation (dual passwords or keys).
- **If a secret leaks**: revoke and rotate first, then clean history; assume it was used.

## In code

```yaml
spring:
  datasource:
    url: jdbc:postgresql://db:5432/shop
    username: shop_app
    password: ${DB_PASSWORD}                   # from the environment or a mounted secret
  config:
    import: optional:configtree:/run/secrets/   # each file in the directory becomes a property
```

```yaml
# Kubernetes: secret mounted as files, populated by External Secrets from the cloud secrets manager
apiVersion: external-secrets.io/v1
kind: ExternalSecret
metadata: { name: shop-db }
spec:
  secretStoreRef: { name: aws-secrets, kind: ClusterSecretStore }
  target: { name: shop-db }
  data:
    - secretKey: DB_PASSWORD
      remoteRef: { key: prod/shop/db, property: password }
```

```bash
# block secrets before they're committed
gitleaks git --staged --redact
```

## Pitfalls & production gotchas

- **Secrets in Git history** remain after you delete the file; rotate them.
- **Secrets baked into Docker images** are readable by anyone who can pull the image (`docker history`).
- **`/actuator/env` or `configprops` exposed** shows resolved values (Boot masks known keys, but not custom ones).
- **Logging configuration at startup**, including passwords.
- **Shared secrets across environments**: a staging leak becomes a production breach.

## Interview angle

> **Where should application secrets live?** In a secrets manager or vault, injected at runtime, never in code, config repos or images.
>
> **What do you do when a secret is committed to Git?** Revoke and rotate it immediately, then remove it from history, and check logs for misuse.
>
> **What is workload identity?** Giving a running service a cloud identity so it can access resources without static credentials.

## My notes

<p class="empty">Nothing here yet.</p>

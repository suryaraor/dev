---
layout: concept
track: ops
n: 18
slug: k8s-security
title: "Kubernetes Security Essentials"
gist: "Least-privilege RBAC and service accounts, pod security standards, network policies, workload identity instead of static keys, and admission policies."
layers: [container]
permalink: /ops/k8s-security/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A Kubernetes cluster is a powerful API: anyone who can create pods can, by default, run privileged containers, mount host paths, or read secrets in their namespace. Security is about shrinking what each identity, workload and network path can do.

The essentials: **RBAC** gives people and workloads only the permissions they need. **Pod Security Standards** stop containers running as root or privileged. **NetworkPolicies** restrict traffic. **Workload identity** lets pods use cloud services without static keys. **Admission policies** (Kyverno, OPA Gatekeeper, or built-in ValidatingAdmissionPolicy) enforce rules like "only signed images from our registry". Together they contain the damage of any single compromise.

**Words you'll meet below**

- **RBAC**: Role-Based Access Control (Roles, ClusterRoles and their bindings).
- **ServiceAccount**: the identity a pod uses to call the Kubernetes API.
- **Pod Security Standards**: privileged, baseline and restricted profiles, enforced per namespace.
- **Workload identity**: mapping a ServiceAccount to a cloud IAM role (IRSA, GKE Workload Identity, Azure Workload Identity).
- **Admission controller**: validates or mutates objects before they're stored.
- **Audit logs**: records of API requests.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Cluster compromises often start with an exposed dashboard, over-privileged service accounts, or leaked cloud keys. NSA/CISA hardening guidance and the CIS Kubernetes Benchmark summarise best practice; managed clusters handle much of the control plane security for you.

**In this track.** It completes [image security]({{ site.baseurl }}/ops/image-security/), uses [NetworkPolicies]({{ site.baseurl }}/ops/k8s-networking/), and protects [secrets]({{ site.baseurl }}/ops/k8s-config/). The application-level side is in the security track, for example [secrets management]({{ site.baseurl }}/sec/secrets-management/).

**Where it shows up.** Platform team policies, failing deployments due to admission rules, security audits and penetration tests, and cloud IAM reviews.

</details>

## The idea

- **Namespaces with `restricted` Pod Security** enforcement for application workloads.
- **One ServiceAccount per app**, with `automountServiceAccountToken: false` unless it calls the Kubernetes API.
- **Least-privilege RBAC** for humans (read-only by default in production, break-glass for writes) and for CI or GitOps agents.
- **Workload identity** for cloud access: no access keys in secrets.
- **Default-deny NetworkPolicies**.
- **Admission policies**: allowed registries, signed images, required resources and probes, no `latest` tags.
- **Audit logging** enabled and shipped.

## In code

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: shop
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/enforce-version: latest
---
apiVersion: v1
kind: ServiceAccount
metadata:
  name: orders
  namespace: shop
  annotations:
    eks.amazonaws.com/role-arn: arn:aws:iam::123456789012:role/orders-s3-read   # workload identity (EKS)
automountServiceAccountToken: false
---
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata: { name: require-signed-images }
spec:
  validationFailureAction: Enforce
  rules:
    - name: verify-signature
      match: { any: [{ resources: { kinds: [Pod] } }] }
      verifyImages:
        - imageReferences: ["ghcr.io/acme/*"]
          attestors:
            - entries:
                - keyless:
                    issuer: https://token.actions.githubusercontent.com
                    subject: "https://github.com/acme/*"
```

## Pitfalls & production gotchas

- **cluster-admin for CI pipelines** or for every developer.
- **Default ServiceAccount tokens** mounted in every pod.
- **Cloud keys in Kubernetes Secrets** instead of workload identity.
- **Privileged containers or hostPath mounts** "just for debugging".
- **Policies in audit mode forever**, never enforced.

## Interview angle

> **How do you limit what a pod can do in Kubernetes?** Restricted pod security (non-root, no privilege escalation, dropped capabilities), least-privilege ServiceAccounts, network policies and admission policies.
>
> **How should pods access cloud services?** With workload identity that maps the pod's ServiceAccount to a cloud IAM role, not static keys.
>
> **What is an admission controller?** A component that validates or mutates API requests before objects are stored, used to enforce policies.

## My notes

<p class="empty">Nothing here yet.</p>

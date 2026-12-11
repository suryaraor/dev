---
layout: concept
track: ops
n: 15
slug: gitops
title: "GitOps with Argo CD & Flux"
gist: "Git holds the desired state of every environment; an in-cluster agent continuously applies it, so deployments are commits and drift is corrected."
layers: [container]
permalink: /ops/gitops/
---

<div class="intro" markdown="1">

**New to this? Start here.**

In a push-based pipeline, CI runs `kubectl apply` or `helm upgrade` against the cluster. It works, but CI needs cluster credentials, nobody is quite sure what's deployed where, and manual changes drift silently.

**GitOps** flips it. A Git repository holds the desired state of each environment (manifests, Helm values, image digests). An agent inside the cluster (**Argo CD** or **Flux**) continuously compares the cluster with Git and **pulls** changes in. Deploying means merging a commit that bumps an image digest; rolling back means reverting it. The Git history is the audit log, and manual drift is detected and corrected.

**Words you'll meet below**

- **GitOps**: Git as the source of truth for declarative infrastructure, applied by agents.
- **Pull-based deployment**: the cluster fetches changes, rather than CI pushing them.
- **Sync / drift**: applying Git state / differences between Git and the cluster.
- **Argo CD Application**: a mapping from a Git path to a cluster namespace.
- **ApplicationSet**: generating many applications from templates (per environment or cluster).
- **Image updater**: tooling that commits new image versions automatically.
- **Environment repo**: the repository describing what runs where.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Weaveworks coined GitOps in 2017; Argo CD and Flux are CNCF graduated projects and the standard ways to run it. GitOps extends to infrastructure with tools like Crossplane, where cloud resources are also Kubernetes objects reconciled from Git.

**In this track.** GitOps applies [Helm charts]({{ site.baseurl }}/ops/helm/) and [Kubernetes config]({{ site.baseurl }}/ops/k8s-config/), is triggered by [CI pipelines]({{ site.baseurl }}/ops/ci-pipelines/), and drives [deployment strategies]({{ site.baseurl }}/ops/deployment-strategies/). Infrastructure itself is covered in [infrastructure as code]({{ site.baseurl }}/ops/infrastructure-as-code/).

**Where it shows up.** `gitops` or `deploy` repositories, Argo CD dashboards showing "Synced / OutOfSync", pull requests that promote releases, and audits asking who changed production.

</details>

## The idea

- **Separate config repo** (or folder) per environment set; application repos build images, the config repo declares what runs.
- **CI's last step** commits the new image digest to the environment repo (or an image updater does it).
- **Promotion by pull request** from staging to production values, with review.
- **Automated sync with self-heal** in non-production; consider manual sync or approvals for production.
- **Secrets** via External Secrets or encrypted (SOPS, Sealed Secrets), never plaintext in Git.
- **Rollback = `git revert`**.

## In code

```yaml
# Argo CD Application: production orders service
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata: { name: orders-prod, namespace: argocd }
spec:
  project: shop
  source:
    repoURL: https://github.com/acme/shop-deploy.git
    path: charts/svc
    targetRevision: main
    helm: { valueFiles: [../../envs/prod/orders.yaml] }
  destination: { server: https://kubernetes.default.svc, namespace: shop }
  syncPolicy:
    automated: { prune: true, selfHeal: true }
    syncOptions: [CreateNamespace=true]
```

```text
shop-deploy/
 ├── charts/svc/                 shared chart for Spring Boot services
 └── envs/
      ├── staging/orders.yaml    image digest sha256:4c1e..., replicas 2
      └── prod/orders.yaml       image digest sha256:91ab..., replicas 6
```

```bash
# promotion is a reviewed change
git checkout -b promote-orders-4c1e
yq -i '.image.digest = "sha256:4c1e..."' envs/prod/orders.yaml
git commit -am "orders: promote 3f9a2c1 to prod" && gh pr create --fill
```

## Pitfalls & production gotchas

- **Manual `kubectl` fixes** overwritten by self-heal (good) or causing confusion (if self-heal is off).
- **Secrets in plaintext** in the config repo.
- **Huge monolithic config repos** without ownership boundaries.
- **CI still pushing to the cluster** alongside GitOps, creating two sources of truth.
- **Pruning disabled**, leaving orphaned resources behind.

## Interview angle

> **What is GitOps?** Declaring environments in Git and letting an in-cluster agent continuously reconcile the cluster to match, so deployments are commits.
>
> **Push vs pull deployments?** Push: CI applies changes with cluster credentials. Pull: the cluster agent fetches from Git, so CI needs no cluster access and drift is corrected.
>
> **How do you roll back with GitOps?** Revert the commit that changed the desired state; the agent syncs the previous version.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: track
slug: ops
title: "Containers, Kubernetes & CI/CD"
permalink: /ops/
---

## Why this track

Writing the service is half the job; getting it into production safely, repeatedly and cheaply is the other half. Full stack developers increasingly own their Dockerfiles, Helm values, pipelines and rollouts, and the bugs here (OOMKilled JVMs, liveness probes restarting the fleet, migrations that break the old version mid-deploy) are some of the most expensive. This track goes from images and the JVM in containers, through Kubernetes objects and configuration, to pipelines, GitOps, release strategies and choosing the right platform.

### At a glance

| | |
|---|---|
| Stack | Docker and OCI images, Kubernetes, Helm, Argo CD, GitHub Actions, Terraform, Maven |
| Prerequisites | [Spring Boot](../boot/); the [JVM track](../jvm/) helps for memory sizing |
| The one-sentence summary | Build once, deploy the same image everywhere by digest, and make every change small, observable and reversible |

### Track map

**1 · Containers**: [Containers & images](containers-basics/) · [Building Spring Boot images](dockerfile-java/) · [The JVM in containers](jvm-in-containers/) · [Image security](image-security/)

**2 · Kubernetes**: [Core concepts](kubernetes-basics/) · [ConfigMaps & Secrets](k8s-config/) · [Probes & graceful shutdown](probes/) · [Resources & autoscaling](resources-autoscaling/) · [Networking & ingress](k8s-networking/) · [Security](k8s-security/)

**3 · Delivery**: [Maven & Gradle](build-tools/) · [CI/CD pipelines](ci-pipelines/) · [Versioning & releases](versioning-releases/) · [Helm & Kustomize](helm/) · [GitOps](gitops/)

**4 · Releasing safely**: [Deployment strategies](deployment-strategies/) · [Feature flags](feature-flags/) · [Zero-downtime migrations](zero-downtime-migrations/)

**5 · Platform**: [Infrastructure as code](infrastructure-as-code/) · [Kubernetes, PaaS or serverless](platform-choices/)

## My notes

<p class="empty">Nothing here yet.</p>

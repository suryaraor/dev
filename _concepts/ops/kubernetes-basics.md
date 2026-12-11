---
layout: concept
track: ops
n: 5
slug: kubernetes-basics
title: "Kubernetes Core Concepts"
gist: "Declare the desired state (deployments, services, config) and Kubernetes keeps reconciling reality towards it: scheduling, restarting and scaling containers."
layers: [container]
permalink: /ops/kubernetes-basics/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Running one container is easy. Running two hundred across twenty machines, restarting them when they crash, spreading them across zones, rolling out new versions without downtime and routing traffic only to healthy instances is not. **Kubernetes** does this.

You describe the **desired state** in YAML ("three replicas of this image, with these resources, exposed on this port") and submit it to the cluster's API. **Controllers** continuously compare desired and actual state and act to close the gap: start a pod here, replace a crashed one there. A **Pod** is one or more containers scheduled together; a **Deployment** manages replicated pods; a **Service** gives them a stable address. Almost everything else is built on these.

**Words you'll meet below**

- **Cluster / node**: the whole system / a machine running pods.
- **Pod**: the smallest deployable unit, one or more containers sharing network and volumes.
- **Deployment / ReplicaSet**: manages a set of identical pods and rolling updates.
- **Service**: a stable virtual IP and DNS name load-balancing to matching pods.
- **Labels / selectors**: key-value tags and queries connecting objects.
- **Namespace**: a logical partition of the cluster.
- **Control plane**: API server, scheduler, controllers and etcd, which run the cluster.
- **kubectl**: the command-line client.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Kubernetes came out of Google's internal Borg experience and was open-sourced in 2014; it's now the standard platform for running containers, offered by every cloud (EKS, GKE, AKS). Simpler alternatives (Cloud Run, ECS, App Service) suit teams that don't need its flexibility.

**In this track.** Next come [config and secrets]({{ site.baseurl }}/ops/k8s-config/), [probes]({{ site.baseurl }}/ops/probes/), [resources and autoscaling]({{ site.baseurl }}/ops/resources-autoscaling/), [ingress and networking]({{ site.baseurl }}/ops/k8s-networking/), [Helm]({{ site.baseurl }}/ops/helm/) and [GitOps]({{ site.baseurl }}/ops/gitops/). It's where [service discovery]({{ site.baseurl }}/micro/service-discovery/) and [config management]({{ site.baseurl }}/micro/config-management/) from the microservices track usually live.

**Where it shows up.** `deployment.yaml` files, `kubectl get pods`, CrashLoopBackOff investigations, and platform teams offering clusters to product teams.

</details>

## The idea

The objects a typical Spring Boot service needs:

- **Deployment**: image, replicas, resources, probes, env, rolling update strategy.
- **Service**: stable DNS name (`orders.shop.svc.cluster.local`) in front of the pods.
- **ConfigMap / Secret**: configuration and credentials.
- **Ingress or Gateway route**: external HTTP access.
- **HorizontalPodAutoscaler**: scaling by load.
- **PodDisruptionBudget**: keep enough replicas during node maintenance.

Core behaviours:

- **Reconciliation:** delete a pod and the ReplicaSet creates a new one.
- **Pods are cattle:** they get new IPs and names; never rely on a specific pod.
- **Rolling updates** replace pods gradually, gated by readiness.

## In code

```yaml
apiVersion: apps/v1
kind: Deployment
metadata: { name: orders, namespace: shop, labels: { app: orders } }
spec:
  replicas: 3
  selector: { matchLabels: { app: orders } }
  strategy: { rollingUpdate: { maxUnavailable: 0, maxSurge: 1 } }
  template:
    metadata: { labels: { app: orders } }
    spec:
      containers:
        - name: orders
          image: ghcr.io/acme/orders@sha256:4c1e...   # by digest
          ports: [{ containerPort: 8080 }]
          resources: { requests: { cpu: "1", memory: 1Gi }, limits: { memory: 1Gi } }
---
apiVersion: v1
kind: Service
metadata: { name: orders, namespace: shop }
spec:
  selector: { app: orders }
  ports: [{ port: 80, targetPort: 8080 }]
```

```bash
kubectl -n shop get deploy,pods,svc
kubectl -n shop describe pod orders-7c9d8-abcde      # events: scheduling, probe failures, OOMKilled
kubectl -n shop logs deploy/orders --since=10m
kubectl -n shop rollout status deploy/orders
kubectl -n shop rollout undo deploy/orders           # roll back
```

## Pitfalls & production gotchas

- **Single replica** for production services (no availability during restarts or node drains).
- **No resource requests**, so the scheduler packs pods badly and noisy neighbours hurt you.
- **Labels and selectors mismatched**, so the Service routes to nothing.
- **Manually `kubectl edit`ing production**, drifting from version-controlled manifests.
- **Treating pods as pets** (SSH-style debugging and fixes inside them).

## Interview angle

> **What's the difference between a Pod, a Deployment and a Service?** A Pod runs containers; a Deployment manages replicated pods and rollouts; a Service provides a stable address and load balancing to matching pods.
>
> **What does "declarative" mean in Kubernetes?** You describe the desired state and controllers continuously reconcile the actual state towards it.
>
> **What happens when a pod crashes?** The kubelet restarts the container; if the pod is lost, the ReplicaSet controller creates a replacement.

## My notes

<p class="empty">Nothing here yet.</p>

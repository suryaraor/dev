---
layout: concept
track: ops
n: 8
slug: resources-autoscaling
title: "Resources, Autoscaling & Disruption Budgets"
gist: "Requests drive scheduling, limits cap usage; HPA scales replicas on metrics, cluster autoscaling adds nodes, and PDBs keep enough pods during maintenance."
layers: [container]
permalink: /ops/resources-autoscaling/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Each pod declares **requests** (what it needs, used by the scheduler to place it) and **limits** (the maximum it may use). Get them wrong and you either waste money on idle reserved capacity or suffer OOMKills, throttling and noisy neighbours.

On top of that, Kubernetes can **scale** for you. The **HorizontalPodAutoscaler** (HPA) adds or removes replicas based on CPU, memory or custom metrics like requests per second or Kafka lag. The **cluster autoscaler** (or Karpenter) adds nodes when pods can't be scheduled. **PodDisruptionBudgets** make sure voluntary disruptions (node upgrades, scale-downs) never take too many replicas away at once.

**Words you'll meet below**

- **Requests / limits**: guaranteed share for scheduling / hard maximum.
- **QoS class**: Guaranteed, Burstable or BestEffort, based on requests and limits; affects eviction order.
- **HPA**: Horizontal Pod Autoscaler, scaling replica counts.
- **VPA**: Vertical Pod Autoscaler, recommending or setting requests.
- **KEDA**: event-driven autoscaling on external metrics (queue length, Kafka lag).
- **Cluster autoscaler / Karpenter**: adding and removing nodes.
- **PodDisruptionBudget (PDB)**: the minimum available pods during voluntary disruptions.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Autoscaling is one of the main promises of cloud-native platforms, but JVM services need care: slow startup, warm-up (JIT) and memory-heavy profiles make naive CPU-based scaling react late. FinOps practices focus heavily on right-sizing requests.

**In this track.** Uses [JVM memory and CPU sizing]({{ site.baseurl }}/ops/jvm-in-containers/), [probes]({{ site.baseurl }}/ops/probes/) so new replicas take traffic only when ready, and [Kubernetes basics]({{ site.baseurl }}/ops/kubernetes-basics/). Load tests from the testing track ([performance testing]({{ site.baseurl }}/test/performance-testing/)) validate scaling; Kafka consumer scaling relates to [consumer lag]({{ site.baseurl }}/kafka/consumer-lag/).

**Where it shows up.** Cloud bills, pods stuck Pending, latency during traffic spikes before scaling catches up, and blocked node upgrades.

</details>

## The idea

- **Set requests from measurements** (p95 usage plus headroom), not guesses; review with VPA recommendations.
- **Memory limit = request** for JVMs; CPU request without a hard limit is common to avoid throttling.
- **HPA on a metric that leads load**: CPU works for CPU-bound services; requests per second or queue lag often work better; set a sensible `minReplicas` (at least 2–3 for availability).
- **Scale-down slowly** (stabilisation window) to avoid flapping; scale up quickly.
- **Account for JVM warm-up**: new pods are slower for the first minutes; scale earlier rather than later.
- **PDB** with `minAvailable` or `maxUnavailable` for every production service with multiple replicas.
- **Spread replicas** across nodes and zones (topology spread constraints).

## In code

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata: { name: orders }
spec:
  scaleTargetRef: { apiVersion: apps/v1, kind: Deployment, name: orders }
  minReplicas: 3
  maxReplicas: 20
  metrics:
    - type: Resource
      resource: { name: cpu, target: { type: Utilization, averageUtilization: 60 } }
  behavior:
    scaleUp:   { stabilizationWindowSeconds: 0,   policies: [{ type: Percent, value: 100, periodSeconds: 60 }] }
    scaleDown: { stabilizationWindowSeconds: 300, policies: [{ type: Pods, value: 1, periodSeconds: 60 }] }
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata: { name: orders }
spec:
  maxUnavailable: 1
  selector: { matchLabels: { app: orders } }
---
# in the pod template: spread across zones
topologySpreadConstraints:
  - maxSkew: 1
    topologyKey: topology.kubernetes.io/zone
    whenUnsatisfiable: ScheduleAnyway
    labelSelector: { matchLabels: { app: orders } }
```

## Pitfalls & production gotchas

- **No requests** (BestEffort pods evicted first) or **huge requests** (wasted money).
- **CPU-utilisation HPA with a CPU limit** that throttles before utilisation looks high.
- **`minReplicas: 1`**, so a single pod failure means downtime.
- **PDB with `minAvailable` equal to replicas**, blocking all node drains forever.
- **Scaling Kafka consumers beyond the partition count** (extra pods sit idle).

## Interview angle

> **Requests vs limits?** Requests are what the scheduler reserves for a pod; limits are the maximum it may use (memory over limit is killed, CPU over limit is throttled).
>
> **How does the HPA decide to scale?** It compares observed metrics (CPU, memory or custom) to targets and adjusts replica counts within min and max, with stabilisation windows.
>
> **What is a PodDisruptionBudget for?** Limiting how many replicas voluntary disruptions like node drains can take down at once.

## My notes

<p class="empty">Nothing here yet.</p>

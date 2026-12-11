---
layout: concept
track: ops
n: 20
slug: platform-choices
title: "Where to Run It: Kubernetes, PaaS or Serverless"
gist: "Choose the simplest platform that meets your needs: managed containers or PaaS for most services, Kubernetes when you need its flexibility, functions for event-driven glue."
layers: [container]
permalink: /ops/platform-choices/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Kubernetes is powerful, but it's also a platform you must operate, secure, upgrade and understand. For many teams, especially small ones, a managed container service (Cloud Run, AWS App Runner or ECS Fargate, Azure Container Apps) or a PaaS gives the same deployability with far less work. **Serverless functions** (AWS Lambda, Azure Functions) suit event-driven glue code and spiky workloads, though cold starts and execution limits shape how you write Java for them.

The right question isn't "what's modern?" but "what's the simplest platform that meets our requirements for scale, control, cost and team skills?". Many organisations run a mix: Kubernetes for the core platform, managed containers for smaller apps, functions for integrations.

**Words you'll meet below**

- **PaaS**: platform as a service; you deploy code or containers, the platform runs them.
- **Managed containers / serverless containers**: run images without managing clusters or servers.
- **FaaS / serverless functions**: run code per event, scaling to zero.
- **Cold start**: delay when a new instance starts to handle a request.
- **Scale to zero**: no running instances (and cost) when idle.
- **Platform engineering**: an internal team providing paved paths over the underlying platform.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Heroku pioneered PaaS; Kubernetes became the "platform to build platforms"; serverless containers combine container portability with PaaS simplicity. For Java, startup-time work (CRaC, SnapStart, GraalVM native image, Leyden AOT cache) makes scale-to-zero platforms more practical.

**In this track.** This frames everything else: [Kubernetes basics]({{ site.baseurl }}/ops/kubernetes-basics/), [the JVM in containers]({{ site.baseurl }}/ops/jvm-in-containers/), [infrastructure as code]({{ site.baseurl }}/ops/infrastructure-as-code/) and [CI/CD]({{ site.baseurl }}/ops/ci-pipelines/). Startup options are covered in the JVM track under [startup]({{ site.baseurl }}/jvm/startup/).

**Where it shows up.** Architecture decisions for new products, cost reviews, "do we really need Kubernetes?" debates, and migrations between platforms.

</details>

## The idea

| Option | You manage | Good for | Watch out for |
|---|---|---|---|
| Kubernetes (managed control plane) | Workloads, add-ons, upgrades, policies | Many services, custom networking, platform teams | Operational complexity, skills |
| Serverless containers (Cloud Run, Container Apps, Fargate) | Images and config | Most stateless HTTP services, small teams | Limits on networking, long tasks, some features |
| PaaS (Heroku-style, Azure App Service) | Code or image and config | Simple apps, fast start | Less control, vendor specifics |
| Functions (Lambda, Azure Functions) | Handlers | Event glue, spiky low-volume jobs | Cold starts, execution time limits, local testing |

Choosing:

- **Start simple** unless you know you need Kubernetes' flexibility or already have a platform team.
- **Keep apps portable**: containers, twelve-factor config, standard observability; then moving is possible.
- **Mind JVM startup** on scale-to-zero platforms: keep minimum instances, or use CDS, CRaC or SnapStart, or native images.
- **Total cost** includes the people operating the platform, not just compute.

## In code

```bash
# deploy the same image to a serverless container platform (Google Cloud Run example)
gcloud run deploy orders \
  --image=ghcr.io/acme/orders@sha256:4c1e... \
  --region=us-central1 \
  --cpu=1 --memory=1Gi \
  --min-instances=1 --max-instances=20 \
  --set-env-vars=SPRING_PROFILES_ACTIVE=prod \
  --set-secrets=SPRING_DATASOURCE_PASSWORD=orders-db-password:latest
```

```java
// Spring Cloud Function: the same business function deployable to Lambda, Azure or plain HTTP
@Bean
public Function<OrderPlaced, InvoiceRequested> invoiceOnOrder(InvoiceService invoices) {
    return event -> invoices.request(event.orderId());
}
```

## Pitfalls & production gotchas

- **Kubernetes by default** for a team of three with two services.
- **Functions for long-running or chatty workloads**, hitting limits and costs.
- **Cold-start-heavy Java functions** without mitigation.
- **Deep coupling to one platform's proprietary features** without a reason.
- **Ignoring operational cost** in platform decisions.

## Interview angle

> **When would you not use Kubernetes?** When a managed container service or PaaS meets the requirements with less operational effort, typically for small teams or few services.
>
> **What are the trade-offs of serverless functions for Java?** Great for event-driven, spiky workloads and scale to zero; cold starts, execution limits and harder local testing are the costs.
>
> **How do you keep the option to change platforms?** Containerise, follow twelve-factor configuration, use standard observability, and avoid unnecessary proprietary dependencies.

## My notes

<p class="empty">Nothing here yet.</p>

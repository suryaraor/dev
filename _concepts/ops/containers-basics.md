---
layout: concept
track: ops
n: 1
slug: containers-basics
title: "Containers: Images, Layers & Runtimes"
gist: "A container is an isolated process started from an immutable, layered image; the same image runs on a laptop, in CI and in production."
layers: [container]
permalink: /ops/containers-basics/
---

<div class="intro" markdown="1">

**New to this? Start here.**

"It works on my machine" happens because machines differ: a different JDK, a missing font, another time zone, a library in a different version. **Containers** package your application with everything it needs (a minimal OS userland, the JRE, your jar, configuration defaults) into an **image**. Run the image anywhere with a container runtime and you get the same environment.

A container isn't a virtual machine. It's an ordinary Linux process isolated with kernel features: **namespaces** give it its own view of processes, network and filesystem; **cgroups** limit its CPU and memory. That makes containers start in milliseconds and pack densely onto servers. Images are built in **layers**, cached and shared, so rebuilding after a code change only touches the top layer.

**Words you'll meet below**

- **Image**: an immutable, layered filesystem plus metadata (entrypoint, env, ports).
- **Container**: a running (or stopped) instance of an image.
- **Layer**: one filesystem change in an image, cached and shared between images.
- **Registry**: a server storing images (Docker Hub, GHCR, ECR, Artifact Registry).
- **Tag / digest**: a mutable name like `1.4.2` / an immutable content hash like `sha256:...`.
- **Namespaces / cgroups**: Linux isolation / resource limits.
- **OCI**: the Open Container Initiative standards for images and runtimes.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Linux containers existed before Docker (LXC, cgroups since 2008), but Docker (2013) made images and registries easy and started the container era. The OCI standards mean images built with Docker, Buildpacks, Jib or Podman run on any compliant runtime (containerd, CRI-O), which is what Kubernetes uses.

**In this track.** [Dockerfiles for Spring Boot]({{ site.baseurl }}/ops/dockerfile-java/) and [the JVM in containers]({{ site.baseurl }}/ops/jvm-in-containers/) build on this; [Kubernetes]({{ site.baseurl }}/ops/kubernetes-basics/) runs containers at scale; [image security]({{ site.baseurl }}/ops/image-security/) keeps them safe. Tests use containers too, through [Testcontainers]({{ site.baseurl }}/test/testcontainers/).

**Where it shows up.** Every modern deployment pipeline, local development with Docker Compose, CI runners, and "which image is running in production?" questions.

</details>

## The idea

- **Immutable images**: build once, promote the same image (by digest) through environments; configure with environment variables and mounted files.
- **One process per container**, logging to stdout and stderr.
- **Layer order matters**: put rarely changing things (OS, JRE, dependencies) in lower layers, your code on top, so rebuilds are fast.
- **Small base images** reduce download time and attack surface (distroless, Alpine, or slim JRE images).
- **Tags are mutable**; deploy by digest or unique tags (git SHA), never `latest`.
- **Containers are disposable**: no state inside; data goes to volumes, databases or object storage.

## In code

```bash
docker build -t ghcr.io/acme/orders:3f9a2c1 .         # build and tag with the git SHA
docker run --rm -p 8080:8080 -e SPRING_PROFILES_ACTIVE=local \
  --memory=768m --cpus=1 ghcr.io/acme/orders:3f9a2c1  # with resource limits
docker image history ghcr.io/acme/orders:3f9a2c1      # see layers and their sizes
docker push ghcr.io/acme/orders:3f9a2c1
docker buildx imagetools inspect ghcr.io/acme/orders:3f9a2c1   # shows the immutable digest
```

```yaml
# compose.yaml for local development
services:
  orders:
    image: ghcr.io/acme/orders:3f9a2c1
    ports: ["8080:8080"]
    environment:
      SPRING_DATASOURCE_URL: jdbc:postgresql://db:5432/orders
    depends_on: [db]
  db:
    image: postgres:16.6-alpine
    environment: { POSTGRES_DB: orders, POSTGRES_PASSWORD: local-only }
```

## Pitfalls & production gotchas

- **`latest` in production**, so nobody knows what's running and rollbacks are guesswork.
- **Secrets baked into images** (they stay in layers even if deleted later).
- **Writing state to the container filesystem**, lost on restart.
- **Huge images** with build tools and full JDKs, slowing deploys and widening the attack surface.
- **Running as root** inside the container.

## Interview angle

> **Container vs virtual machine?** A container is an isolated process sharing the host kernel (namespaces, cgroups); a VM runs a full guest OS on virtualised hardware. Containers are lighter and faster to start.
>
> **What is an image layer and why does order matter?** Each instruction adds a cached layer; putting stable content first means code changes rebuild only the top layers.
>
> **Why deploy by digest rather than tag?** Tags can be moved to different images; a digest identifies exact content immutably.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: jvm
n: 18
slug: startup
title: "Startup Time: CDS, CRaC & Native Images"
gist: "Shave seconds off JVM startup by reusing class data, restoring checkpoints or compiling ahead of time, each with trade-offs."
layers: [container]
permalink: /jvm/startup/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A typical Spring Boot service takes 5 to 15 seconds to start. For a long-running server that hardly matters. For autoscaling, serverless functions, CLI tools and fast rolling deployments, it matters a lot, and slow startup also means slow warm-up before peak performance.

There are three main techniques. **Class Data Sharing** saves loaded class metadata to an archive so the next start reuses it (often 30 to 50% faster). **CRaC** takes a snapshot of a fully warmed-up JVM and restores it in milliseconds. **GraalVM native image** compiles the whole app ahead of time into a native executable that starts in tens of milliseconds, but gives up runtime JIT optimisation and dynamic features.

**Words you'll meet below**

- **CDS / AppCDS**: Class Data Sharing, an archive of preprocessed class metadata, including application classes.
- **AOT**: ahead-of-time compilation or processing, done at build time instead of runtime.
- **CRaC**: Coordinated Restore at Checkpoint, snapshotting and restoring a running JVM.
- **Native image**: a standalone executable produced by GraalVM from a closed-world analysis of the app.
- **Closed-world assumption**: everything reachable must be known at build time (no unexpected reflection or class loading).
- **Project Leyden**: OpenJDK's effort to standardise AOT caching and faster startup (AOT cache in Java 24+).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Startup time became important with containers and serverless, and competitors like Go start instantly. Java's answers range from cheap and safe (CDS) to transformative but constraining (native images). Frameworks like Quarkus and Micronaut were designed around build-time processing from the start; Spring added AOT in Boot 3.

**In this track.** Startup is dominated by [class loading]({{ site.baseurl }}/jvm/class-loading/) and initialisation, then by [JIT warm-up]({{ site.baseurl }}/jvm/jit/). Container CPU limits ([containers]({{ site.baseurl }}/jvm/containers/)) slow both. Native images rely on knowing all [reflection]({{ site.baseurl }}/java/annotations-reflection/) ahead of time.

**Where it shows up.** Kubernetes autoscaling and rolling updates, AWS Lambda (with SnapStart, which is CRaC-like), and Spring Boot's packaging options (see [packaging & startup]({{ site.baseurl }}/boot/packaging-startup/)).

</details>

## The idea

| Technique | Typical gain | Cost |
|---|---|---|
| Fewer beans, lazy init, no unused starters | 10 to 30% | Effort; lazy init delays errors |
| AppCDS (Spring Boot 3.3+ support) | 30 to 50% faster start | Archive per build; same JDK |
| Leyden AOT cache (Java 24+) | Better still: loaded and linked classes, profiles | Newer JDK |
| CRaC (supported JDK builds, Linux) | Start in tens of ms, already warm | Must close and reopen resources around checkpoint; secrets in snapshot |
| GraalVM native image | Start in tens of ms, low memory | Long builds, reflection config, lower peak throughput without PGO, harder debugging |

## In code

```bash
# AppCDS with Spring Boot 3.3+: a training run creates the archive
java -XX:ArchiveClassesAtExit=app.jsa -Dspring.context.exit=onRefresh -jar app.jar
java -XX:SharedArchiveFile=app.jsa -jar app.jar          # faster starts from now on

# GraalVM native image via Spring Boot
./mvnw -Pnative native:compile
./target/shop                                            # starts in well under a second

# measure what Spring itself spends time on
java -jar app.jar --spring.main.log-startup-info=true
curl localhost:8081/actuator/startup                     # with BufferingApplicationStartup configured
```

## Pitfalls & production gotchas

- **CDS archives tied to a JDK build.** A different JDK version silently ignores the archive; build it in the same image.
- **CRaC snapshots** capture memory, including secrets and open connections; resources must implement the CRaC lifecycle hooks.
- **Native image surprises.** Libraries using reflection, proxies or dynamic class loading need hints; test the native build in CI, not just the JVM build.
- **Optimising startup that doesn't matter.** A service that restarts weekly gains little; measure the actual impact on deployments and scaling.

## Interview angle

> **How can you speed up Java startup?** Trim beans and dependencies, use AppCDS or the AOT cache, consider CRaC, or build a native image.
>
> **Native image trade-offs?** Fast startup and low memory vs long builds, the closed-world reflection restrictions, and usually lower peak throughput.
>
> **What does CDS store?** Parsed and verified class metadata in a memory-mappable archive shared across JVM runs.

## My notes

<p class="empty">Nothing here yet.</p>

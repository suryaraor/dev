---
layout: concept
track: java
n: 1
slug: java-releases
title: "Java Releases, LTS & Upgrading"
gist: "A new Java every six months, a long-term-support release every two years, and a clear path from 8 to 17 to 21."
layers: [container]
permalink: /java/java-releases/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Java used to ship a big release every few years. Since Java 10 (2018) it ships a new version every **six months**, in March and September. Most of those are short-lived; every two years one is marked **LTS** (long-term support), and that's the one companies standardise on: 8, 11, 17, 21 and 25.

Knowing which version you're on tells you which language features you can use. A team still on Java 8 writes very different code from a team on Java 21, which has records, sealed types, pattern matching and virtual threads. This track assumes Java 21.

**Words you'll meet below**

- **LTS**: a long-term-support release that vendors patch for years.
- **JEP**: JDK Enhancement Proposal, the document that describes each new feature.
- **Preview feature**: a finished but not yet final feature, switched on with `--enable-preview`.
- **OpenJDK**: the open-source Java implementation; Temurin, Corretto, Zulu and Oracle JDK are builds of it.
- **Baseline**: the minimum Java version a framework requires (Spring Boot 3 needs Java 17).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** The six-month cadence turned Java from a slow-moving platform into one that ships steady, smaller improvements, much like browsers and Node.js. Features arrive as previews, get feedback, and become final a release or two later. Frameworks now move their baselines forward too: Spring Boot 3 and Jakarta EE 10 both require Java 17.

**In this track.** Every other page notes which version introduced its feature: [records]({{ site.baseurl }}/java/records/) (16), [sealed types]({{ site.baseurl }}/java/sealed-types/) (17), [pattern matching]({{ site.baseurl }}/java/pattern-matching/) and [sequenced collections]({{ site.baseurl }}/java/collections/) (21). [Modules]({{ site.baseurl }}/java/modules/) arrived in 9 and are the reason some 8-to-11 upgrades hurt.

**Where it shows up.** Upgrade projects, dependency compatibility, container base images, and interview questions like "what changed between Java 8 and 17?". The [Spring Boot]({{ site.baseurl }}/boot/auto-configuration/) version you run sets your minimum Java.

</details>

## The idea

The headline features by LTS:

- **Java 8 (2014):** lambdas, streams, `Optional`, `java.time`, default methods.
- **Java 11 (2018):** `var` (from 10), `HttpClient`, `String` helpers (`isBlank`, `strip`, `lines`), single-file `java Hello.java`. Java EE modules removed from the JDK.
- **Java 17 (2021):** records, sealed types, text blocks, switch expressions, `instanceof` patterns, helpful NullPointerException messages, strong encapsulation of JDK internals.
- **Java 21 (2023):** virtual threads, pattern matching for `switch`, record patterns, sequenced collections, generational ZGC.
- **Java 25 (2025):** the next LTS, with scoped values, flexible constructor bodies, compact source files and further startup and GC work.

## In code

Pin the version in the build so every machine and CI agree:

```xml
<properties>
  <java.version>21</java.version>       <!-- Spring Boot parent turns this into maven.compiler.release -->
</properties>
```

```kotlin
// build.gradle.kts
java { toolchain { languageVersion = JavaLanguageVersion.of(21) } }
```

Try a preview feature locally:

```bash
java --enable-preview --source 21 Main.java
```

## Pitfalls & production gotchas

- **Removed JDK modules.** JAXB, JAX-WS and `javax.annotation` left the JDK in 11; add them as dependencies when upgrading from 8.
- **`javax` to `jakarta`.** The Spring Boot 3 upgrade usually comes with the package rename; tools like OpenRewrite automate it.
- **Illegal reflective access.** Libraries poking into JDK internals fail on 17+ (`InaccessibleObjectException`). Upgrade the library first; `--add-opens` is a last resort.
- **Preview features in production.** They can change between releases; don't ship them.
- **Container images.** Make sure the runtime image matches the compile target; a class compiled for 21 fails on a 17 JRE with `UnsupportedClassVersionError`.

## Interview angle

> **What changed between Java 8 and 17?** `var`, records, sealed types, text blocks, switch expressions, pattern matching for `instanceof`, the module system, `HttpClient`, and strong encapsulation of internals.
>
> **What's special about Java 21?** Virtual threads, pattern matching for `switch` with record patterns, and sequenced collections.
>
> **How do you approach a Java version upgrade?** Upgrade build tools and libraries first, compile with the new JDK, fix removed APIs and reflective access, run the full test suite, then switch the runtime image.

## My notes

<p class="empty">Nothing here yet.</p>

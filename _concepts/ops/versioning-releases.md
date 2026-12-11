---
layout: concept
track: ops
n: 13
slug: versioning-releases
title: "Versioning, Tagging & Release Notes"
gist: "Give every build a traceable identity, version libraries semantically, and let services be identified by commit SHA and build metadata."
layers: [container]
permalink: /ops/versioning-releases/
---

<div class="intro" markdown="1">

**New to this? Start here.**

When something breaks in production, the first question is "what exactly is running?". If the answer is "`orders:latest`, built sometime last week", you're in trouble. Every artifact needs an identity that traces back to a commit, a build and its dependencies.

There are two different needs. **Libraries and APIs** consumed by others use **semantic versioning** (major.minor.patch), because consumers need to know what an upgrade will break. **Deployed services** need traceability more than semantics: tag images with the commit SHA (and optionally a date or build number), expose the version at runtime, and generate release notes from commit history.

**Words you'll meet below**

- **Semantic versioning (SemVer)**: MAJOR for breaking changes, MINOR for features, PATCH for fixes.
- **Calendar versioning**: versions by date (`2026.12.1`).
- **Git tag**: a named pointer to a commit.
- **Conventional Commits**: commit message format (`feat:`, `fix:`) enabling automated versions and changelogs.
- **Build info**: version, commit and time embedded in the artifact.
- **Release notes / changelog**: human-readable summary of changes.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** SemVer is the norm for libraries (Maven Central, npm). Continuous deployment shifted services towards commit-based identities. Tools like release-please and semantic-release automate versions and changelogs from Conventional Commits.

**In this track.** Versions are produced by [the build]({{ site.baseurl }}/ops/build-tools/) and [CI pipelines]({{ site.baseurl }}/ops/ci-pipelines/), used as image tags in [container basics]({{ site.baseurl }}/ops/containers-basics/), and shown by Actuator's info endpoint ([Actuator]({{ site.baseurl }}/boot/actuator/)). API compatibility is in [API evolution]({{ site.baseurl }}/api/api-evolution/).

**Where it shows up.** Image tags, `/actuator/info`, Git tags, release pages, incident timelines, and "which version introduced this bug?".

</details>

## The idea

- **Services:** image tag = full or short commit SHA; deploy by digest; expose git and build info at runtime.
- **Libraries and shared clients:** SemVer, with breaking changes only in major versions and a changelog.
- **Automate**: derive versions and changelogs from Conventional Commits or merged PR titles.
- **Release notes** for humans: what changed for users, migrations, known issues.
- **Tag releases in Git** for libraries and for services with formal releases.
- **Never reuse a version** for different content.

## In code

```xml
<!-- embed build and git info, exposed at /actuator/info -->
<plugin>
  <groupId>org.springframework.boot</groupId><artifactId>spring-boot-maven-plugin</artifactId>
  <executions><execution><goals><goal>build-info</goal></goals></execution></executions>
</plugin>
<plugin>
  <groupId>io.github.git-commit-id</groupId><artifactId>git-commit-id-maven-plugin</artifactId>
</plugin>
```

```properties
management.info.git.mode=simple
management.endpoints.web.exposure.include=health,info
```

```text
# Conventional Commits drive the next version
feat(orders): support partial cancellation        -> minor bump
fix(payments): retry on 503 from provider         -> patch bump
feat(api)!: remove deprecated /v1/orders endpoint  -> major bump (breaking)
```

```bash
curl -s https://shop.acme.com/actuator/info
# {"git":{"branch":"main","commit":{"id":"3f9a2c1","time":"2026-12-10T09:12:44Z"}},
#  "build":{"artifact":"orders","version":"1.42.0","time":"2026-12-10T09:15:02Z"}}
```

## Pitfalls & production gotchas

- **`latest` or reused tags**, making rollback and debugging guesswork.
- **SemVer violations** in shared libraries (breaking changes in a minor release).
- **Version only in the pom**, never visible at runtime.
- **Changelogs nobody writes**; automate the draft, edit for humans.

## Interview angle

> **Explain semantic versioning.** MAJOR.MINOR.PATCH: increment major for breaking changes, minor for backward-compatible features, patch for fixes.
>
> **How do you know which version runs in production?** Tag images by commit SHA, deploy by digest, and expose build and git info at runtime (for example via Actuator).
>
> **Do services need SemVer?** Less than libraries; traceability to a commit matters more, but their APIs still need compatibility rules.

## My notes

<p class="empty">Nothing here yet.</p>

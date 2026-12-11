---
layout: concept
track: ops
n: 11
slug: build-tools
title: "Maven & Gradle for Teams"
gist: "Reproducible builds with wrappers, managed dependency versions (BOMs), multi-module projects, and caching that keeps CI fast."
layers: [container]
permalink: /ops/build-tools/
---

<div class="intro" markdown="1">

**New to this? Start here.**

The build is the first step of every pipeline, and a flaky or slow build slows everything after it. A team-ready Java build is **reproducible** (the same commit builds the same artifact anywhere), uses **consistent dependency versions** across modules, and is **fast** thanks to caching and incremental work.

**Maven** and **Gradle** both get you there. The **wrapper** (`mvnw`, `gradlew`) pins the build tool version in the repo. **BOMs** (bills of materials, like Spring Boot's) align dependency versions. **Multi-module** builds split large codebases. Dependency locking or enforcer rules stop surprise upgrades, and build caches avoid repeating work.

**Words you'll meet below**

- **Wrapper**: a script that downloads and runs a pinned Maven or Gradle version.
- **BOM**: a POM listing managed dependency versions to import.
- **Transitive dependency**: a dependency of a dependency.
- **Dependency convergence**: one version per library across the build.
- **Multi-module build**: one repository, several modules built together.
- **Version catalog**: Gradle's central `libs.versions.toml` for versions.
- **Build cache**: reusing outputs of unchanged tasks or modules.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Maven (2004) brought convention over configuration and central repositories; Gradle (2012) added a programmable, incremental build with caching. Both are widely used with Spring Boot; the Spring Initializr offers both. Maven 4 brings a cleaner build/consumer POM split.

**In this track.** The build feeds [CI pipelines]({{ site.baseurl }}/ops/ci-pipelines/), produces what [images]({{ site.baseurl }}/ops/dockerfile-java/) package, and stamps [versions]({{ site.baseurl }}/ops/versioning-releases/). Dependency hygiene ties into [image security]({{ site.baseurl }}/ops/image-security/). Test execution in the build is covered in [tests in CI]({{ site.baseurl }}/test/tests-in-ci/).

**Where it shows up.** `pom.xml` and `build.gradle.kts`, "works locally, fails in CI" builds, dependency conflicts (`NoSuchMethodError` at runtime), and slow pipelines.

</details>

## The idea

- **Commit the wrapper**; CI and developers use `./mvnw` or `./gradlew`, never a globally installed version.
- **Import BOMs** (Spring Boot parent or `spring-boot-dependencies`, plus others like Testcontainers) and avoid hard-coding versions they manage.
- **Enforce convergence** (Maven Enforcer `dependencyConvergence`, Gradle's `failOnVersionConflict`) for libraries that matter.
- **Inspect the tree** (`dependency:tree`, `dependencies`) when conflicts appear.
- **Multi-module** for clear boundaries (api, domain, app), not for every package.
- **Cache** the local repository in CI; use Gradle's build cache or Maven's build cache extension for larger builds.
- **Reproducible artifacts**: fixed timestamps (`project.build.outputTimestamp`) so the same input produces identical jars.

## In code

```xml
<properties>
  <java.version>21</java.version>
  <project.build.outputTimestamp>2026-12-10T00:00:00Z</project.build.outputTimestamp>
</properties>
<dependencyManagement>
  <dependencies>
    <dependency>
      <groupId>org.testcontainers</groupId><artifactId>testcontainers-bom</artifactId>
      <version>1.21.3</version><type>pom</type><scope>import</scope>
    </dependency>
  </dependencies>
</dependencyManagement>
<build><plugins>
  <plugin>
    <artifactId>maven-enforcer-plugin</artifactId>
    <executions><execution><goals><goal>enforce</goal></goals>
      <configuration><rules>
        <requireMavenVersion><version>3.9</version></requireMavenVersion>
        <dependencyConvergence/>
        <banDuplicatePomDependencyVersions/>
      </rules></configuration></execution></executions>
  </plugin>
</plugins></build>
```

```bash
./mvnw -B -ntp verify                       # batch mode, no transfer progress noise in CI
./mvnw dependency:tree -Dincludes=com.fasterxml.jackson.core
./gradlew dependencies --configuration runtimeClasspath
./gradlew dependencyInsight --dependency jackson-databind
```

## Pitfalls & production gotchas

- **Different Maven or JDK versions** locally and in CI.
- **Overriding BOM-managed versions** casually, producing incompatible combinations.
- **`NoSuchMethodError` at runtime** from conflicting transitive versions.
- **SNAPSHOT dependencies** in release builds.
- **Giant single-module builds** where every change rebuilds everything.

## Interview angle

> **What is a BOM?** A POM of managed dependency versions you import, so related libraries use compatible versions without specifying each.
>
> **How do you debug a dependency conflict?** Inspect the dependency tree, find which paths bring which versions, then align them via dependency management or exclusions, and enforce convergence.
>
> **Why commit the Maven or Gradle wrapper?** It pins the build tool version so every developer and CI run builds the same way.

## My notes

<p class="empty">Nothing here yet.</p>

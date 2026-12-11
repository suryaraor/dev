---
layout: concept
track: test
n: 19
slug: tests-in-ci
title: "Running Tests in CI: Fast, Reliable Feedback"
gist: "Split fast and slow tests, run them in parallel, cache aggressively, report clearly, and keep the main branch always green."
layers: [container]
permalink: /test/tests-in-ci/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Tests only protect you if they run on every change and people act on the results. That means the CI pipeline must be **fast** (minutes, not an hour), **reliable** (no random reds), and **clear** (a failure points to the test and reason). A slow, flaky pipeline leads to batching changes, skipping tests and merging on red: the slow road back to manual QA.

Practical techniques: run fast unit tests first for quick feedback, integration tests in parallel, cache dependencies and Docker images, split large suites across machines, publish test reports, and treat a red main branch as an emergency.

**Words you'll meet below**

- **Surefire / Failsafe**: Maven plugins for unit tests (`test` phase) and integration tests (`verify` phase).
- **Test sharding**: splitting a suite across several CI machines.
- **Fail fast**: stopping early on the first failures to give quick feedback.
- **Test report**: JUnit XML results rendered by the CI system.
- **Quality gate**: a required check before merging.
- **Build cache**: reusing outputs (dependencies, compiled classes, images) between runs.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Continuous integration (merging small changes frequently with automated tests) is a core DevOps practice; DORA research links fast feedback and trunk-based development with better delivery performance. Build tools offer test acceleration (Gradle's build cache and test distribution, Develocity's predictive test selection).

**In this track.** Pipelines run the [test strategy]({{ site.baseurl }}/test/test-strategy/) layers, need Docker for [Testcontainers]({{ site.baseurl }}/test/testcontainers/), report [coverage]({{ site.baseurl }}/test/coverage-mutation/), and must eliminate [flaky tests]({{ site.baseurl }}/test/flaky-tests/). Deployment pipelines are covered in [CI/CD pipelines]({{ site.baseurl }}/ops/ci-pipelines/).

**Where it shows up.** GitHub Actions or GitLab CI files, pull request checks, build time dashboards, and "who broke main?" messages.

</details>

## The idea

- **Stages:** compile + unit tests (a few minutes) → integration and contract tests (in parallel) → packaging; slow suites (end-to-end, load) after merge or nightly.
- **Parallelism:** JUnit parallel execution for unit tests; Surefire/Failsafe forks; sharding across runners for big suites.
- **Caching:** Maven repository, Docker image layers, frontend `node_modules`.
- **Reports:** publish JUnit XML and coverage; annotate pull requests with failures.
- **Main stays green:** required checks before merge; revert quickly if broken.
- **Measure and budget** pipeline time; investigate when it grows.

## In code

```yaml
# .github/workflows/ci.yml
name: ci
on: [push, pull_request]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: { distribution: temurin, java-version: 21, cache: maven }
      - name: Unit tests (fast feedback)
        run: ./mvnw -B -ntp test
      - name: Integration tests (Testcontainers, Docker available on the runner)
        run: ./mvnw -B -ntp verify -DskipUnitTests=true
      - name: Publish test report
        if: always()
        uses: dorny/test-reporter@v1
        with: { name: JUnit, path: "**/target/*-reports/TEST-*.xml", reporter: java-junit }
```

```xml
<!-- run unit tests in parallel forks, integration tests via failsafe -->
<plugin>
  <artifactId>maven-surefire-plugin</artifactId>
  <configuration><forkCount>1C</forkCount><reuseForks>true</reuseForks><skipTests>${skipUnitTests}</skipTests></configuration>
</plugin>
```

## Pitfalls & production gotchas

- **Hour-long pipelines**, leading to batched changes and skipped tests.
- **Flaky tests with auto-retry**, hiding real failures.
- **Integration tests only in a nightly job**, so breakages are found a day late.
- **No reports**, so diagnosing failures means scrolling raw logs.
- **Merging on red** "because it's unrelated".

## Interview angle

> **How do you keep a CI pipeline fast?** Run fast tests first, parallelise and shard, cache dependencies and images, keep Spring contexts cached, and push slow suites later in the pipeline.
>
> **How do you separate unit and integration tests in Maven?** Surefire for unit tests (`*Test`) in the `test` phase, Failsafe for integration tests (`*IT`) in `verify`.
>
> **What do you do when main is red?** Treat it as top priority: revert or fix immediately, because everyone's feedback depends on it.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: ops
n: 12
slug: ci-pipelines
title: "CI/CD Pipelines"
gist: "Every commit is built, tested, scanned and packaged automatically; the same artifact is promoted through environments to production."
layers: [container]
permalink: /ops/ci-pipelines/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**Continuous integration** means everyone merges small changes to the main branch often, and every change is automatically built and tested. **Continuous delivery** extends it: every change that passes the pipeline is releasable, and deployment is a push-button (or automatic) step. **Continuous deployment** goes all the way: every passing change goes to production without human approval.

The pipeline is the factory: checkout, build, test, scan, build image, push, deploy to staging, verify, deploy to production. The core principles: **build once** and promote the same artifact, keep the pipeline **fast** and **reliable**, and make every step **automated and versioned**, so releasing becomes boring.

**Words you'll meet below**

- **CI / CD**: continuous integration / continuous delivery or deployment.
- **Pipeline / stage / job**: the workflow / a phase / a unit of work.
- **Artifact**: the build output (jar, image) promoted between stages.
- **Environment promotion**: moving the same artifact from staging to production.
- **Trunk-based development**: short-lived branches merged to main frequently.
- **Quality gate**: a check that must pass to continue.
- **DORA metrics**: deployment frequency, lead time, change failure rate, time to restore.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Continuous integration (from Extreme Programming) and *Continuous Delivery* (Humble and Farley, 2010) are foundations of DevOps. The DORA research (*Accelerate*) shows high performers deploy more often with fewer failures. GitHub Actions, GitLab CI, Jenkins and cloud-native tools like Tekton and Argo Workflows run most pipelines.

**In this track.** Pipelines run [builds]({{ site.baseurl }}/ops/build-tools/), produce [images]({{ site.baseurl }}/ops/dockerfile-java/) with [security scanning]({{ site.baseurl }}/ops/image-security/), stamp [versions]({{ site.baseurl }}/ops/versioning-releases/), and deploy via [GitOps]({{ site.baseurl }}/ops/gitops/) using [deployment strategies]({{ site.baseurl }}/ops/deployment-strategies/). Testing stages follow [tests in CI]({{ site.baseurl }}/test/tests-in-ci/).

**Where it shows up.** `.github/workflows/`, `.gitlab-ci.yml`, Jenkinsfiles, pull request checks, release dashboards, and "why did the deploy fail?" threads.

</details>

## The idea

- **Pull request pipeline**: build, unit and integration tests, static analysis, scan; must pass to merge.
- **Main pipeline**: same checks, then build and push an image tagged with the commit SHA, sign it, and deploy to staging.
- **Promotion** to production with the same image digest after automated checks (smoke tests, metrics) and optional approval.
- **Pipelines as code**, reviewed like application code; reusable workflow templates across services.
- **Secrets** via the CI platform's secret store or, better, OIDC federation to the cloud (no long-lived keys).
- **Fast feedback**: target under 10 minutes for the PR pipeline.
- **Database migrations** run as part of deployment, written to be backward compatible.

## In code

{% raw %}
```yaml
# .github/workflows/release.yml (sketch)
name: release
on: { push: { branches: [main] } }
permissions: { contents: read, packages: write, id-token: write }
jobs:
  build:
    runs-on: ubuntu-latest
    outputs: { digest: ${{ steps.push.outputs.digest }} }
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: { distribution: temurin, java-version: 21, cache: maven }
      - run: ./mvnw -B -ntp verify
      - id: push
        run: |
          ./mvnw -B -ntp spring-boot:build-image -Dspring-boot.build-image.imageName=ghcr.io/acme/orders:${{ github.sha }}
          docker push ghcr.io/acme/orders:${{ github.sha }}
          echo "digest=$(docker inspect --format='{{index .RepoDigests 0}}' ghcr.io/acme/orders:${{ github.sha }} | cut -d@ -f2)" >> "$GITHUB_OUTPUT"
  deploy-staging:
    needs: build
    environment: staging
    runs-on: ubuntu-latest
    steps:
      - run: ./deploy/bump-image.sh staging ${{ needs.build.outputs.digest }}   # commit to the GitOps repo
  deploy-prod:
    needs: [build, deploy-staging]
    environment: production          # protected: required reviewers, wait timer
    runs-on: ubuntu-latest
    steps:
      - run: ./deploy/bump-image.sh prod ${{ needs.build.outputs.digest }}
```
{% endraw %}

## Pitfalls & production gotchas

- **Rebuilding per environment**, so production runs something never tested.
- **Long-lived feature branches**, making integration painful and CI meaningless.
- **Manual steps** hidden in the release process.
- **Long-lived cloud credentials** stored as CI secrets.
- **Ignoring red pipelines** or skipping checks under pressure.

## Interview angle

> **Continuous delivery vs continuous deployment?** Delivery keeps every change releasable with a manual decision to deploy; deployment releases every passing change automatically.
>
> **Why build once and promote?** So the artifact tested in staging is exactly what runs in production; rebuilding can introduce differences.
>
> **What are the DORA metrics?** Deployment frequency, lead time for changes, change failure rate and time to restore service.

## My notes

<p class="empty">Nothing here yet.</p>

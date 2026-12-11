---
layout: concept
track: ops
n: 4
slug: image-security
title: "Container Image Security & Supply Chain"
gist: "Minimal base images, non-root users, vulnerability scanning, SBOMs and signed images, so you know what you run and that nobody tampered with it."
layers: [container]
permalink: /ops/image-security/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Every image carries hundreds of packages you didn't write: the OS libraries, the JRE, your Maven dependencies. Any of them can have known vulnerabilities, and attackers increasingly target the **supply chain** itself: poisoned dependencies, compromised build systems, tampered images in registries.

Defence works in layers. **Minimise** what's in the image (distroless or slim bases). **Run as non-root** with a read-only filesystem. **Scan** images and dependencies for known CVEs in CI and in the registry. Generate an **SBOM** (software bill of materials) so you can answer "are we affected?" in minutes when the next Log4Shell lands. **Sign** images and verify signatures at deploy time so only images your pipeline built can run.

**Words you'll meet below**

- **CVE**: a publicly catalogued vulnerability.
- **Image scanning**: matching packages in an image against vulnerability databases (Trivy, Grype).
- **SBOM**: a machine-readable list of all components (CycloneDX, SPDX).
- **Image signing**: cryptographically signing images (Sigstore cosign).
- **Provenance / SLSA**: verifiable records of how and where an artifact was built.
- **Admission control**: Kubernetes policies rejecting non-compliant images (Kyverno, Gatekeeper).
- **Distroless**: images without shell or package manager.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** SolarWinds (2020), Log4Shell (2021) and the xz backdoor (2024) pushed supply chain security to the top of the agenda. US federal requirements and the EU Cyber Resilience Act push vendors towards SBOMs and secure development practices. SLSA defines levels of build integrity.

**In this track.** It hardens [built images]({{ site.baseurl }}/ops/dockerfile-java/), runs in [CI pipelines]({{ site.baseurl }}/ops/ci-pipelines/), and complements [Kubernetes security]({{ site.baseurl }}/ops/k8s-security/). Dependency risks overlap with the security track: [OWASP Top 10]({{ site.baseurl }}/sec/owasp-top-10/) (vulnerable components) and [secrets management]({{ site.baseurl }}/sec/secrets-management/).

**Where it shows up.** CI failing on critical CVEs, security team reports, registry scanning dashboards, customer questionnaires asking for SBOMs, and emergency patching days.

</details>

## The idea

- **Minimal, maintained base images**, rebuilt regularly to pick up patches (scheduled rebuilds, Renovate or Dependabot for base image tags).
- **Scan in CI** and fail on fixable critical or high vulnerabilities; scan the registry continuously for new CVEs in old images.
- **Dependencies:** keep them current with automated update PRs; check Maven dependencies with OWASP Dependency-Check or the scanner's Java support.
- **SBOM per image** stored with the artifact.
- **Sign images in CI** (keyless cosign with the CI's identity) and **verify at admission**.
- **Runtime hardening:** non-root, read-only root filesystem, dropped Linux capabilities, no privilege escalation.
- **Triage, don't panic:** not every CVE is reachable; prioritise by severity, exploitability and exposure.

## In code

{% raw %}
```yaml
# GitHub Actions excerpt: scan, SBOM, sign
- name: Scan image
  uses: aquasecurity/trivy-action@0.28.0
  with:
    image-ref: ghcr.io/acme/orders:${{ github.sha }}
    severity: CRITICAL,HIGH
    ignore-unfixed: true
    exit-code: "1"
- name: SBOM
  run: syft ghcr.io/acme/orders:${{ github.sha }} -o cyclonedx-json > sbom.json
- name: Sign (keyless, OIDC identity of this workflow)
  run: cosign sign --yes ghcr.io/acme/orders@${{ steps.push.outputs.digest }}
```

```yaml
# Kubernetes pod security settings
securityContext:
  runAsNonRoot: true
  runAsUser: 10001
  readOnlyRootFilesystem: true
  allowPrivilegeEscalation: false
  capabilities: { drop: ["ALL"] }
  seccompProfile: { type: RuntimeDefault }
```
{% endraw %}

## Pitfalls & production gotchas

- **Scanning once at build time only**; new CVEs appear in old images daily.
- **Fail-on-everything policies** that teams learn to bypass.
- **Old base images** never rebuilt.
- **Writable root filesystems** letting attackers drop tools.
- **Pulling third-party images by mutable tag** from public registries in production.

## Interview angle

> **How do you secure container images?** Minimal maintained bases, non-root and read-only runtime, CI and registry scanning, SBOMs, and signed images verified at deploy time.
>
> **What is an SBOM for?** An inventory of components so you can quickly find which systems are affected by a newly disclosed vulnerability.
>
> **What is software supply chain security?** Protecting everything that goes into your artifacts (dependencies, build systems, registries) from tampering, with provenance and signatures to verify integrity.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: obs
n: 16
slug: incident-response
title: "Incident Response & Postmortems"
gist: "Clear roles, fast mitigation before root cause, calm communication, and blameless postmortems that produce real fixes."
layers: [container]
permalink: /obs/incident-response/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Incidents will happen. What distinguishes good teams is how they respond: someone takes charge, the team focuses on **mitigating** user impact first (roll back, fail over, disable a feature) rather than debugging in production, stakeholders get regular updates, and afterwards a **blameless postmortem** turns the pain into lasting improvements.

The skills are part technical (using observability to find the problem quickly, knowing the rollback lever) and part organisational (roles, communication, and a culture where people report mistakes openly because nobody is punished for them).

**Words you'll meet below**

- **Incident**: an unplanned event degrading service for users.
- **Severity**: a classification of impact (SEV1 to SEV4).
- **Incident commander**: coordinates the response, doesn't debug.
- **Mitigation**: reducing impact quickly (rollback, failover, feature off).
- **MTTD / MTTR**: mean time to detect / to restore.
- **Postmortem**: a written analysis of what happened and what to change.
- **Blameless**: focusing on systems and conditions, not individual fault.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Incident management practices borrow from emergency services (incident command system) and were shaped by Google SRE, Etsy's blameless postmortems and PagerDuty's response guides. DORA's "time to restore" metric measures this capability.

**In this track.** Incidents start from [alerts]({{ site.baseurl }}/obs/alerting/), are investigated with [dashboards]({{ site.baseurl }}/obs/dashboards/) and [correlated signals]({{ site.baseurl }}/obs/correlating-signals/), are judged against [SLOs]({{ site.baseurl }}/obs/slos/), and are often mitigated by [rollback or feature flags]({{ site.baseurl }}/ops/feature-flags/).

**Where it shows up.** Incident channels, status pages, postmortem documents and reviews, and action items in the backlog.

</details>

## The idea

During the incident:

1. **Declare** it early with a severity; open a channel; assign an incident commander.
2. **Assess impact** from SLO and RED dashboards: who's affected, how badly, since when.
3. **Mitigate first**: roll back the recent deploy, turn off the flag, scale up, fail over, shed load.
4. **Communicate** at a regular cadence (internal and status page).
5. **Find the cause** once users are safe; preserve evidence (logs, dumps, timelines).

After:

- **Blameless postmortem** within days: timeline, impact, contributing factors, what went well, what was lucky.
- **Action items** with owners and dates, prioritised; mostly systemic fixes (guardrails, alerts, tests), not "be more careful".
- **Share widely**; track recurring themes.

## In code

```text
Postmortem: Checkout errors, 2026-12-10 14:02 to 14:31 UTC (SEV2)
Impact     8% of checkout requests failed (about 4,100 orders); error budget consumed: 41%
Detection  Fast-burn alert at 14:06 (4 min after start)
Mitigation Rolled back orders 3f9a2c1 -> 91ab7e0 at 14:24; recovery complete 14:31
Cause      New pricing query used a non-indexed column; p99 rose to 9 s; Hikari pool exhausted; timeouts
Contributing
  - Load test data had 1% of production volume
  - Canary analysis only checked 5xx, not latency
What went well  Alert fired quickly; rollback runbook worked
Actions
  - Add latency to canary analysis (owner: platform, due 12-17)
  - Migration review checklist: index for new filters (owner: orders, due 12-14)
  - Production-sized dataset for performance tests (owner: qa, due 01-15)
```

## Pitfalls & production gotchas

- **Debugging root cause while users suffer**, when a rollback would restore service in minutes.
- **Everyone debugging, nobody coordinating** or communicating.
- **Blame**, so people hide mistakes and learning stops.
- **Action items that never get done**.
- **No postmortem for near-misses**, which are cheap lessons.

## Interview angle

> **What do you do first in an incident?** Assess impact and mitigate (rollback, disable, fail over) to restore service, then investigate root cause.
>
> **What is a blameless postmortem?** An analysis focusing on how the system and process allowed the failure, producing systemic improvements without blaming individuals.
>
> **What does an incident commander do?** Coordinates the response, assigns roles, makes decisions and manages communication, rather than debugging.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: obs
n: 14
slug: alerting
title: "Alerting That People Trust"
gist: "Page on symptoms users feel, using SLO burn rates; send everything else to tickets or dashboards, and make every alert actionable."
layers: [container]
permalink: /obs/alerting/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Bad alerting fails in two directions. Too many alerts ("CPU above 80%", "one pod restarted") and on-call engineers learn to ignore them, then miss the real one at 3 a.m. Too few, and customers report outages before you do.

Good alerting **pages only for symptoms that affect users now or soon**, preferably expressed as **SLO burn rates**: "at this rate we'll exhaust a month's error budget in two days". Causes (high CPU, a full disk next week, a pool near its limit) go to lower-urgency tickets or dashboards. Every page should be **actionable**, have a **runbook**, and be reviewed if it turned out to be noise.

**Words you'll meet below**

- **Symptom vs cause alert**: user-visible impact / a possible reason.
- **Page vs ticket**: wake someone now / handle during working hours.
- **Burn-rate alert**: fires when error budget consumption exceeds a multiple of normal.
- **Multi-window alert**: requires both a long and short window to exceed the threshold.
- **Alertmanager**: routes, groups, silences and deduplicates Prometheus alerts.
- **Runbook**: documented steps for responding to an alert.
- **Alert fatigue**: desensitisation from too many low-value alerts.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Google's SRE workbook recommends multi-window, multi-burn-rate alerts on SLOs. On-call tools (PagerDuty, Opsgenie, Grafana OnCall, incident.io) handle schedules and escalation.

**In this track.** Alerts are built on [SLOs]({{ site.baseurl }}/obs/slos/) and [Prometheus]({{ site.baseurl }}/obs/prometheus-grafana/) queries, link to [dashboards]({{ site.baseurl }}/obs/dashboards/) and runbooks, and start [incident response]({{ site.baseurl }}/obs/incident-response/).

**Where it shows up.** Alertmanager routes, on-call handbooks, weekly alert reviews, and burnout on teams with noisy pagers.

</details>

## The idea

- **Page on SLO burn**: fast burn (for example 14.4x over 1 hour and 5 minutes) pages; slow burn (for example 6x over 6 hours) also pages or creates a ticket; lower rates go to tickets.
- **Cause-based alerts as tickets**: disk filling in days, certificate expiring in two weeks, pool saturation trend.
- **Every alert has**: a clear title, impact, dashboard link, runbook link, and owner.
- **Group and deduplicate** (one alert for the service, not one per pod).
- **Review**: each page that wasn't actionable gets fixed or deleted.

## In code

```yaml
# PrometheusRule: multi-window fast-burn page for a 99.5% SLO (budget 0.5%)
groups:
  - name: orders-slo
    rules:
      - alert: CheckoutErrorBudgetFastBurn
        expr: |
          (
            orders:checkout_error_ratio:rate1h > (14.4 * 0.005)
            and
            orders:checkout_error_ratio:rate5m > (14.4 * 0.005)
          )
        labels: { severity: page, team: orders }
        annotations:
          summary: Checkout is burning its monthly error budget about 14x faster than allowed
          runbook_url: https://runbooks.acme.internal/orders/checkout-errors
          dashboard: https://grafana.acme.internal/d/orders-overview
```

```yaml
# Alertmanager: route pages to on-call, tickets to a channel
route:
  receiver: default
  group_by: [alertname, team]
  routes:
    - matchers: [severity="page"]
      receiver: oncall-pager
    - matchers: [severity="ticket"]
      receiver: team-channel
      group_interval: 1h
```

## Pitfalls & production gotchas

- **Paging on causes** (CPU, single pod restarts) that don't affect users.
- **Thresholds on short windows** firing on every blip.
- **Alerts without runbooks**, so on-call starts from zero.
- **Alerting on everything per instance**, producing storms.
- **Never deleting alerts** that turned out useless.

## Interview angle

> **What makes a good alert?** It reflects user impact, is urgent and actionable, and comes with context and a runbook.
>
> **What is a burn-rate alert?** An alert on how fast the error budget is being consumed, typically checked over two windows to be both fast and resistant to blips.
>
> **How do you reduce alert fatigue?** Page only on symptoms, route causes to tickets, group alerts, and review and prune non-actionable alerts regularly.

## My notes

<p class="empty">Nothing here yet.</p>

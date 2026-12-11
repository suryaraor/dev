---
layout: concept
track: obs
n: 13
slug: slos
title: "SLIs, SLOs & Error Budgets"
gist: "Define reliability from the user's point of view, set a target, and use the remaining error budget to balance shipping speed against stability."
layers: [client, controller, service]
permalink: /obs/slos/
---

<div class="intro" markdown="1">

**New to this? Start here.**

"The service should be up" isn't a goal you can measure or reason about. A **Service Level Indicator** (SLI) is a measurement of user experience, like "the share of checkout requests that succeed in under 1 second". A **Service Level Objective** (SLO) is a target for it over a window: "99.5% over 30 days".

The gap between 100% and the SLO is the **error budget**: 0.5% of requests in 30 days may fail or be slow. While budget remains, ship features; when it's burning fast, slow down and fix reliability. SLOs also make alerting saner: page when the budget is burning fast enough to matter, not whenever a CPU graph twitches.

**Words you'll meet below**

- **SLI**: a ratio of good events to valid events.
- **SLO**: a target for an SLI over a time window.
- **SLA**: a contractual promise with consequences, looser than the SLO.
- **Error budget**: the allowed amount of bad events (1 − SLO).
- **Burn rate**: how fast the budget is being consumed relative to plan.
- **Rolling vs calendar window**: last 30 days / this month.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** SLOs come from Google's SRE practice and books; tools like Sloth, Pyrra, OpenSLO and vendor features generate recording rules and alerts from SLO definitions. The hardest part is choosing SLIs that reflect what users actually experience.

**In this track.** SLIs come from [RED metrics]({{ site.baseurl }}/obs/metric-design/) in [Prometheus]({{ site.baseurl }}/obs/prometheus-grafana/); SLOs drive [alerting]({{ site.baseurl }}/obs/alerting/) and [dashboards]({{ site.baseurl }}/obs/dashboards/), and inform [incident response]({{ site.baseurl }}/obs/incident-response/) priorities. Release pace links to [deployment strategies]({{ site.baseurl }}/ops/deployment-strategies/).

**Where it shows up.** Reliability reviews, product planning trade-offs, on-call alert definitions, and customer contracts.

</details>

## The idea

- **Pick user journeys** (checkout, search, login) and an SLI for each: availability (non-5xx share) and latency (share under a threshold).
- **Measure where users feel it**: at the gateway or load balancer, or from real-user monitoring, not deep inside one service.
- **Realistic targets**: higher than today's typical performance would freeze development; 100% is never the target.
- **Error budget policy** agreed with product: what happens when it's exhausted (feature freeze, reliability work).
- **Review regularly**; adjust SLIs that don't reflect user pain.

## In code

{% raw %}
```yaml
# Sloth SLO spec -> generates Prometheus recording rules and burn-rate alerts
version: prometheus/v1
service: orders
slos:
  - name: checkout-availability
    objective: 99.5
    description: Checkout requests succeed
    sli:
      events:
        error_query: sum(rate(http_server_requests_seconds_count{application="orders",uri="/api/orders",method="POST",status=~"5.."}[{{.window}}]))
        total_query: sum(rate(http_server_requests_seconds_count{application="orders",uri="/api/orders",method="POST"}[{{.window}}]))
    alerting:
      name: CheckoutAvailability
      page_alert:   { labels: { severity: page } }
      ticket_alert: { labels: { severity: ticket } }
```
{% endraw %}

```text
Error budget for 99.5% over 30 days at 2 million checkouts:
  allowed bad requests = 0.005 x 2,000,000 = 10,000
  an outage failing 100% of 50 req/s for 10 minutes = 30,000 -> budget exhausted 3x over
```

## Pitfalls & production gotchas

- **SLIs on internal metrics** (CPU) that don't reflect users.
- **Too many SLOs**, so none get attention.
- **Targets nobody acts on**: no error budget policy.
- **SLO equal to the SLA**, leaving no margin before contractual penalties.
- **Ignoring latency**, counting slow-but-successful responses as good.

## Interview angle

> **SLI vs SLO vs SLA?** An SLI measures service quality; an SLO is the internal target for it; an SLA is a contractual commitment with penalties, usually looser.
>
> **What is an error budget?** The allowed unreliability (1 − SLO) over the window; it balances feature velocity against reliability work.
>
> **Why not target 100%?** It's unachievable, extremely costly, and blocks change; users can't tell the difference beyond a point.

## My notes

<p class="empty">Nothing here yet.</p>

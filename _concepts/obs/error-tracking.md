---
layout: concept
track: obs
n: 20
slug: error-tracking
title: "Error Tracking & Exception Analysis"
gist: "Group exceptions by fingerprint, see which are new, how often they occur, which release introduced them and which users they hit."
layers: [service, client]
permalink: /obs/error-tracking/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Logs contain every exception, but reading thousands of stack traces to work out which ones matter is hopeless. **Error tracking** tools (Sentry, Rollbar, vendor APM features, or saved log queries) group exceptions by **fingerprint** (type plus stack location), so 40,000 occurrences of the same `NullPointerException` become one issue with a count, a first-seen time, the release that introduced it, and sample requests.

That turns a wall of noise into a prioritised list: new errors after a deploy, errors affecting many users, regressions that were fixed and came back. Combined with traces, each issue links to the request that produced it.

**Words you'll meet below**

- **Fingerprint / grouping**: deciding which exception occurrences are the same issue.
- **Issue**: a group of occurrences tracked together.
- **Release tracking**: tying issues to the version that introduced them.
- **Regression**: a resolved issue occurring again.
- **Breadcrumbs**: the events leading up to an error.
- **Error rate vs error count**: occurrences relative to traffic / absolute.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Error trackers grew from frontend JavaScript error reporting into full-stack tools; APM vendors and OpenTelemetry-based backends now group exceptions from span events too. The principle is the same everywhere: aggregate, prioritise, assign.

**In this track.** Exceptions come from [structured logs]({{ site.baseurl }}/obs/structured-logging/) and span events in [distributed tracing]({{ site.baseurl }}/obs/distributed-tracing/); new issues after a deploy relate to [deployment strategies]({{ site.baseurl }}/ops/deployment-strategies/). Handling exceptions well in Spring is covered in [exception handling]({{ site.baseurl }}/boot/exception-handling/).

**Where it shows up.** Post-deploy checks, weekly "top errors" reviews, frontend crash reports, and issue trackers linked to error groups.

</details>

## The idea

- **Capture unhandled and important handled exceptions** with context (route, release, tenant), not secrets or full payloads.
- **Tag the release** so "new in this version" is visible.
- **Triage by impact**: users affected and frequency, not just counts.
- **Separate expected outcomes** (validation failures, declined payments) from errors; don't report them as exceptions.
- **Alert on new issues** in critical paths and on spikes, not on every occurrence.
- **Close the loop**: resolve issues with the fixing release, and watch for regressions.

## In code

```properties
# Sentry Spring Boot starter (one option among many)
sentry.dsn=${SENTRY_DSN}
sentry.release=orders@3f9a2c1
sentry.environment=prod
sentry.traces-sample-rate=0.0
sentry.send-default-pii=false
sentry.ignored-exceptions-for-type=com.acme.orders.PaymentDeclinedException,org.springframework.web.bind.MethodArgumentNotValidException
```

```text
# LogQL alternative: top exception types in the last hour, from ECS JSON logs
topk(10, sum by (error_type) (count_over_time({app="orders"} | json | log_level="ERROR" [1h])))
```

## Pitfalls & production gotchas

- **Reporting expected business failures** as errors, burying real bugs.
- **Personal data** captured in exception context.
- **Bad grouping** (messages with ids) splitting one issue into thousands.
- **Nobody owning triage**, so the list grows forever.

## Interview angle

> **What does an error tracker add over logs?** Grouping of identical exceptions, counts and trends, first-seen and release information, affected users, and triage workflow.
>
> **Should validation errors be reported as exceptions?** No; they're expected client outcomes and belong in metrics, not error tracking.
>
> **How do you spot errors introduced by a release?** Tag events with the release version and look at issues first seen in that release.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: api
n: 14
slug: long-running
title: "Long-Running Operations & 202 Accepted"
gist: "For work that takes longer than a request should, accept it, return a status resource, and let clients poll or be notified."
layers: [client, controller, service]
permalink: /api/long-running/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Some operations can't finish in a few hundred milliseconds: generating a large report, importing a 50,000-row file, provisioning an account in three external systems. Holding an HTTP request open for minutes is fragile: gateways time out at 30 or 60 seconds, mobile connections drop, retries start duplicate work.

The standard pattern is **asynchronous request-reply**: the server accepts the job, replies immediately with **`202 Accepted`** and the URL of an **operation resource**, and does the work in the background. The client checks that URL (polling) or receives a callback when it's done.

**Words you'll meet below**

- **`202 Accepted`**: the request was accepted for processing, which hasn't completed.
- **Operation / job resource**: a resource representing the background task and its status.
- **Polling**: the client periodically checking the operation's status.
- **`Retry-After`**: tells the client how long to wait before polling again.
- **Callback / webhook**: the server notifying the client when the job finishes.
- **Job queue**: where accepted work waits for workers.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** This is how cloud APIs handle slow operations: Azure's long-running operations, Google's `Operation` resources, AWS's job ids. Behind the API sits a queue and workers, the in-process [producer-consumer]({{ site.baseurl }}/conc/producer-consumer/) pattern or a message broker.

**In this track.** The job submission should accept an [idempotency key]({{ site.baseurl }}/api/idempotency/); completion can be pushed with [webhooks]({{ site.baseurl }}/api/webhooks/) or [server-sent events]({{ site.baseurl }}/api/realtime/); the status resource follows normal [status code]({{ site.baseurl }}/api/status-codes/) and [error]({{ site.baseurl }}/api/error-contracts/) conventions.

**Where it shows up.** Report and export endpoints, bulk imports, video or document processing, and anything that calls slow external systems. In Spring, the work runs on an executor, a [scheduled]({{ site.baseurl }}/boot/async-scheduling/) worker, or a message consumer.

</details>

## The idea

1. `POST /reports` → `202 Accepted`, `Location: /operations/op_123`, optionally `Retry-After: 5`.
2. `GET /operations/op_123` → `200` with `{"status": "RUNNING", "progress": 40}`.
3. When done: `{"status": "SUCCEEDED", "result": "/reports/r_77"}` (or `303 See Other` to the result), or `{"status": "FAILED", "error": {...problem details...}}`.
4. Optionally `DELETE /operations/op_123` to cancel.

Implementation notes:

- **Persist the job** (a table or a broker) before returning 202; an in-memory queue loses jobs on restart.
- Workers update status; make them idempotent so a retried job doesn't duplicate work.
- Expire old operation records.

## In code

```java
@PostMapping("/reports")
ResponseEntity<OperationView> requestReport(@RequestHeader("Idempotency-Key") String key,
                                            @Valid @RequestBody ReportRequest req) {
    Operation op = operations.submit(key, req);          // row in 'operation' table, status QUEUED
    return ResponseEntity.accepted()
            .location(URI.create("/api/operations/" + op.id()))
            .header(HttpHeaders.RETRY_AFTER, "5")
            .body(OperationView.from(op));
}

@GetMapping("/operations/{id}")
OperationView status(@PathVariable String id) { return OperationView.from(operations.get(id)); }

@Scheduled(fixedDelay = 2000)
void work() {
    operations.claimNext()                                // SELECT ... FOR UPDATE SKIP LOCKED
              .ifPresent(op -> {
                  try { operations.succeed(op, reports.generate(op.request())); }
                  catch (Exception e) { operations.fail(op, e); }
              });
}
```

## Pitfalls & production gotchas

- **Synchronous slow endpoints** that work in test and time out behind the production load balancer.
- **Jobs held only in memory** vanish on deploy.
- **Aggressive polling** from many clients; send `Retry-After` and consider push.
- **No ownership checks** on operation ids: anyone could read someone else's report status.
- **Workers on every pod** picking the same job; claim with `SKIP LOCKED` (see [pessimistic locking]({{ site.baseurl }}/jpa/pessimistic-locking/)) or a broker.

## Interview angle

> **How would you design an API for a five-minute report?** `202 Accepted` with an operation URL, background processing from a persistent queue, polling with `Retry-After` and optionally a webhook on completion.
>
> **Why not keep the HTTP request open?** Gateway and client timeouts, dropped connections, tied-up threads, and duplicate work on retry.
>
> **How do you make job submission safe to retry?** An idempotency key on the submit request.

## My notes

<p class="empty">Nothing here yet.</p>

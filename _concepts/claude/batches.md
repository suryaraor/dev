---
layout: concept
track: claude
n: 13
slug: batches
title: "Message Batches"
gist: "Send thousands of requests at once, get results within hours, pay half price: the right tool for anything nobody is waiting on."
layers: [service]
permalink: /claude/batches/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Plenty of LLM work has no user waiting: re-classifying a million tickets, summarising last night's logs, generating descriptions for a product catalogue, running an eval suite. The **Message Batches API** takes up to many thousands of requests in one submission, processes them asynchronously (usually well within a day), and charges **half** the normal price.

Each request in a batch is a normal Messages request with a `custom_id` you choose. You poll the batch until it ends, then stream the results and match them back to your records by ID.

**Words you'll meet below**

**Words you'll meet below**

- **Batch**: a submission of many independent Messages requests.
- **custom_id**: your key for matching each result to its input.
- **Processing status**: `in_progress` until the batch is `ended`.
- **Result types**: `succeeded`, `errored`, `canceled`, `expired`.
- **Asynchronous**: you do not hold a connection; you come back for results.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Running bulk jobs through the real-time API means fighting rate limits and paying full price. Batches turn the same work into a background job with a discount, which fits naturally next to Spring Batch or a scheduled task.

**In this track.** Batches are one of the levers in ({{ site.baseurl }}/agentic/agent-cost/); combining them with caching follows ({{ site.baseurl }}/claude/prompt-caching/). Running evals in bulk relates to ({{ site.baseurl }}/agentic/agent-evals/).

**Where it shows up.** Backfills, nightly enrichment, catalogue generation, document classification and offline evaluation.

</details>

## The idea

- **Use batches whenever latency does not matter**: half price and no rate-limit juggling.
- **Results arrive in any order**: always key by `custom_id`, never by position.
- **Handle each result type**: retry errored items, resubmit expired ones.
- **Make the job idempotent**: store the batch ID and results so a restart does not resubmit everything.
- **Cache shared prefixes** across batch items; caching discounts still apply.

## In code

```java
BatchCreateParams.Builder batch = BatchCreateParams.builder();
for (Ticket t : tickets) {
    batch.addRequest(BatchCreateParams.Request.builder()
        .customId("ticket-" + t.id())
        .params(BatchCreateParams.Request.Params.builder()
            .model("claude-haiku-5-5")
            .maxTokens(500L)
            .addUserMessage("Classify into BILLING, BUG, HOWTO or OTHER:\n" + t.body())
            .build())
        .build());
}
MessageBatch submitted = client.messages().batches().create(batch.build());
jobRepository.saveBatchId(submitted.id());          // survive restarts
// later, from a scheduled task: retrieve(id) until processing_status is ENDED, then read results by customId
```

## Pitfalls & production gotchas

- **Matching results by position** instead of `custom_id`.
- **Treating "ended" as "all succeeded"**; some items may have errored or expired.
- **Losing the batch ID** on restart and paying to run everything twice.
- **Using batches for interactive features** where users wait.
- **One giant batch with mixed models and prompts** that is hard to retry selectively.

## Interview angle

> **When would you use the Batches API?** For large volumes of independent requests where nobody is waiting, to get half the price and avoid rate limits.
>
> **How do you match batch results to inputs?** By the `custom_id` set on each request; results come back in any order.
>
> **What makes a batch job safe to restart?** Persisting the batch ID and processed results, and treating each item idempotently.

## My notes

<p class="empty">Nothing here yet.</p>

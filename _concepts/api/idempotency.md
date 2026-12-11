---
layout: concept
track: api
n: 9
slug: idempotency
title: "Idempotency Keys & Safe Retries"
gist: "Let clients retry POSTs safely by sending a unique key; the server stores the first result and replays it for duplicates."
layers: [client, controller, db]
permalink: /api/idempotency/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A mobile app sends "pay 50 dollars". The network drops before the response arrives. Did the payment happen? The app doesn't know. If it retries, the customer may be charged twice; if it doesn't, the order may never be paid.

**Idempotency keys** solve this. The client generates a unique key (a UUID) for each logical operation and sends it in a header. The server records the key with the result of the first request. A retry with the same key gets the stored result instead of running the operation again. Now `POST` can be retried as safely as `PUT`.

**Words you'll meet below**

- **Idempotency key**: a client-generated unique id for one logical operation, sent as `Idempotency-Key`.
- **Exactly-once effect**: the operation's effect happens once despite retries.
- **At-least-once delivery**: messages or requests may arrive more than once.
- **Deduplication store**: where the server records keys and results.
- **Request fingerprint**: a hash of the request body, to detect the same key reused with different data.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Networks guarantee at most "at least once", so every reliable system needs deduplication somewhere: Stripe popularised the `Idempotency-Key` header (now an IETF draft), message consumers dedupe by message id, and payment networks use reference numbers. "Exactly once" is always at-least-once delivery plus idempotent processing.

**In this track.** It extends [HTTP semantics]({{ site.baseurl }}/api/http-semantics/) to `POST`, makes [retries]({{ site.baseurl }}/api/status-codes/) safe, and is essential for [webhooks]({{ site.baseurl }}/api/webhooks/) (which you receive more than once) and [long-running operations]({{ site.baseurl }}/api/long-running/).

**Where it shows up.** Payments and order placement, retries in [HTTP clients]({{ site.baseurl }}/boot/http-clients/) and gateways, and duplicate records created by impatient users double-clicking a button.

</details>

## The idea

1. Client sends `Idempotency-Key: <uuid>` with the `POST`.
2. Server looks up the key (scoped to the caller):
   - **Not seen:** insert the key in "processing" state (a unique constraint makes this race-safe), run the operation, store the response, mark complete.
   - **Completed:** return the stored response (same status and body).
   - **Processing:** return `409 Conflict` (a concurrent duplicate is in flight).
   - **Same key, different body:** return `422` (key misuse).
3. Keys expire after a window (24 hours is common).

Store the key in the **same database transaction** as the business change, so a crash can't record one without the other.

## In code

```sql
create table idempotency_key (
  caller_id    text        not null,
  key          text        not null,
  fingerprint  text        not null,
  status       text        not null,          -- PROCESSING, COMPLETED
  response     jsonb,
  http_status  int,
  created_at   timestamptz not null default now(),
  primary key (caller_id, key)
);
```

```java
@Transactional
public StoredResponse handle(String caller, String key, String fingerprint, Supplier<StoredResponse> operation) {
    int inserted = jdbc.update("""
        insert into idempotency_key (caller_id, key, fingerprint, status)
        values (?, ?, ?, 'PROCESSING') on conflict do nothing""", caller, key, fingerprint);
    if (inserted == 0) {
        var existing = repo.find(caller, key);
        if (!existing.fingerprint().equals(fingerprint)) throw new KeyReusedException();      // 422
        if (existing.status() == PROCESSING) throw new DuplicateInFlightException();          // 409
        return existing.response();                                                           // replay
    }
    StoredResponse r = operation.get();        // business change, same transaction
    repo.complete(caller, key, r);
    return r;
}
```

## Pitfalls & production gotchas

- **Checking then inserting** without a unique constraint lets two concurrent duplicates both run.
- **Storing the key outside the transaction** can record success for an operation that rolled back.
- **Global keys** instead of per-caller scope let one client collide with another.
- **Caching error responses** for retryable failures (5xx) blocks legitimate retries; usually store only definitive outcomes.
- **Side effects outside the database** (calling a payment provider) need the provider's own idempotency key too, passed through.

## Interview angle

> **How do you make `POST /payments` safe to retry?** An idempotency key: store it with the result atomically with the payment, and replay the stored result for duplicates.
>
> **How do you handle two identical requests arriving at once?** A unique constraint on the key; the second sees "processing" and gets a 409 or waits.
>
> **Is exactly-once delivery possible?** Not over a network; you get at-least-once delivery plus idempotent handling, which gives an exactly-once effect.

## My notes

<p class="empty">Nothing here yet.</p>

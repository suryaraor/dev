---
layout: concept
track: api
n: 15
slug: webhooks
title: "Webhooks"
gist: "HTTP callbacks that push events to subscribers, made reliable with signatures, retries, idempotent handlers and replay."
layers: [client, controller, service]
permalink: /api/webhooks/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Instead of a partner polling your API every minute asking "anything new?", you can call *them* when something happens: "payment succeeded", "order shipped". A **webhook** is exactly that: an HTTP `POST` your system sends to a URL the subscriber registered, carrying an event.

Sending webhooks well is harder than it looks: the receiver may be down, slow, or receive the same event twice; someone could forge a call to their endpoint. Good webhook systems sign every request, retry with backoff, deliver at least once, and let receivers replay missed events.

**Words you'll meet below**

- **Webhook**: an HTTP callback delivering an event to a subscriber's URL.
- **Event type**: what happened, such as `order.shipped`.
- **Signature**: an HMAC of the payload with a shared secret, proving the sender and integrity.
- **At-least-once delivery**: events may arrive more than once; receivers must dedupe.
- **Retry with backoff**: re-sending failed deliveries at increasing intervals.
- **Dead-letter**: events that failed all retries, kept for inspection or replay.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Webhooks are the web's simplest event-driven integration, used by Stripe, GitHub, Shopify and Slack. The Standard Webhooks spec documents common conventions. Inside a company, the same events usually travel over a broker like Kafka; webhooks are for crossing organisational boundaries.

**In this track.** Webhooks are the push alternative to polling in [long-running operations]({{ site.baseurl }}/api/long-running/). Receivers need [idempotency]({{ site.baseurl }}/api/idempotency/) because delivery is at least once. Payloads follow [payload design]({{ site.baseurl }}/api/payload-design/) and evolve [compatibly]({{ site.baseurl }}/api/api-evolution/).

**Where it shows up.** Receiving payment and shipping events from providers, notifying partners, CI/CD integrations, and the transactional outbox that makes sending reliable (see [application events]({{ site.baseurl }}/boot/events/)).

</details>

## The idea

Sending:

- Record events in an **outbox table** in the same transaction as the change, then deliver asynchronously.
- **Sign** each request: `webhook-signature: v1,<base64 HMAC-SHA256 of id.timestamp.body>`, with a timestamp to stop replays.
- **Retry** on timeouts and non-2xx with exponential backoff over hours; then dead-letter and alert the subscriber.
- Keep payloads small and include an id, type, timestamp and either the data or a link to fetch it.

Receiving:

- **Verify the signature** and timestamp before anything else.
- **Respond 2xx fast**, then process asynchronously; slow responses cause retries.
- **Dedupe by event id**; events may arrive twice or out of order.
- Don't trust the payload blindly for critical state; fetch the current resource from the provider's API if needed.

## In code

```java
@PostMapping("/webhooks/payments")
ResponseEntity<Void> receive(@RequestHeader("webhook-id") String id,
                             @RequestHeader("webhook-timestamp") long ts,
                             @RequestHeader("webhook-signature") String sig,
                             @RequestBody String body) {
    if (Math.abs(Instant.now().getEpochSecond() - ts) > 300) return ResponseEntity.badRequest().build();
    String expected = "v1," + hmacSha256Base64(secret, id + "." + ts + "." + body);
    if (!MessageDigest.isEqual(expected.getBytes(UTF_8), sig.getBytes(UTF_8)))      // constant-time compare
        return ResponseEntity.status(HttpStatus.UNAUTHORIZED).build();
    if (inbox.alreadySeen(id)) return ResponseEntity.ok().build();                  // dedupe
    inbox.store(id, body);                                                          // process asynchronously
    return ResponseEntity.ok().build();
}
```

## Pitfalls & production gotchas

- **Unsigned webhooks** let anyone forge events to your endpoint.
- **Processing inline** and timing out, causing the sender to retry while you're still working.
- **Assuming order**: `order.shipped` can arrive before `order.paid`.
- **Sending from inside the business transaction**: a rollback after sending means you announced something that didn't happen; use an outbox.
- **SSRF on the sender side**: subscribers registering internal URLs (`http://169.254.169.254/`) to make your servers call internal services; validate and restrict destination addresses.

## Interview angle

> **How do you make webhook delivery reliable?** Outbox for capture, retries with exponential backoff, dead-lettering, at-least-once delivery, and a replay endpoint.
>
> **How does a receiver verify a webhook?** Check an HMAC signature of the payload (with a timestamp) using a shared secret, in constant time.
>
> **Why respond quickly and process later?** Senders treat slow responses as failures and retry, causing duplicates and load.

## My notes

<p class="empty">Nothing here yet.</p>

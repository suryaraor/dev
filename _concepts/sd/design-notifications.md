---
layout: concept
track: sd
n: 20
slug: design-notifications
title: "Worked Design: Notification Service"
gist: "One service for email, SMS, push and in-app messages: templates, user preferences, queues per channel, retries, rate limits and deduplication."
layers: [service, container]
permalink: /sd/design-notifications/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Every product eventually sends notifications: order confirmations, password resets, shipping updates, marketing campaigns, alerts. When each service sends its own emails directly, you get inconsistent templates, ignored unsubscribe preferences, duplicate messages, and no visibility when a provider fails.

A **notification service** centralises it. Other services publish events or requests ("order shipped for customer 42"); the notification service decides **whether** to notify (preferences, quiet hours, deduplication), **how** (channels), renders **templates**, sends through providers via per-channel **queues** with retries and rate limits, and records delivery status.

**Words you'll meet below**

- **Channel**: email, SMS, mobile push, in-app, webhook.
- **Provider**: the external service delivering a channel (SES, SendGrid, Twilio, APNs, FCM).
- **Preferences**: per-user opt-ins and opt-outs by category and channel.
- **Transactional vs marketing**: required account messages / promotional messages with consent rules.
- **Deduplication key**: prevents sending the same notification twice.
- **Delivery status**: sent, delivered, bounced, opened, failed.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Notification platforms exist as products (and as internal platforms at most large companies). Regulations (CAN-SPAM, GDPR, TCPA for SMS) and provider rules (bounce rates, sender reputation) shape the design as much as scale does.

**In this track.** It's built on [async queues]({{ site.baseurl }}/sd/async-queues/), with [idempotency]({{ site.baseurl }}/micro/idempotent-consumers/) and [webhooks]({{ site.baseurl }}/api/webhooks/) for provider callbacks; it serves [checkout]({{ site.baseurl }}/sd/design-checkout/) and [chat]({{ site.baseurl }}/sd/design-chat/). Secrets for providers follow [secrets management]({{ site.baseurl }}/sec/secrets-management/).

**Where it shows up.** Order and shipping emails, password resets, two-factor SMS codes, mobile push campaigns, and in-app notification centres.

</details>

## The idea

- **Input**: events (`OrderShipped`) or explicit requests with a type, recipient, data and a **dedup key**.
- **Decide**: look up preferences and consent; apply category rules (security messages always sent; marketing only with consent), quiet hours and frequency caps.
- **Render** templates per channel and locale, versioned.
- **Queue per channel** (and priority): password resets must not wait behind a million-recipient campaign.
- **Send** through providers with retries, backoff, provider failover, and rate limits per provider.
- **Track** delivery via provider webhooks; handle bounces and complaints (suppress addresses).
- **In-app notifications** stored in a table and pushed over WebSocket or fetched.

## In code

```java
@KafkaListener(topics = "orders.shipped", groupId = "notifications")
void onShipped(OrderShipped e) {
    notifications.request(NotificationRequest.builder()
        .type("order-shipped")
        .recipient(e.customerId())
        .dedupKey("order-shipped:" + e.orderId())              // same event twice -> one notification
        .data(Map.of("orderId", e.orderId(), "carrier", e.carrier(), "tracking", e.trackingUrl()))
        .priority(Priority.TRANSACTIONAL)
        .build());
}

@Service
class NotificationDispatcher {
    void dispatch(NotificationRequest r) {
        if (!dedup.firstTime(r.dedupKey(), Duration.ofDays(7))) return;
        Preferences p = preferences.of(r.recipient());
        for (Channel ch : rules.channelsFor(r.type(), p)) {           // e.g. EMAIL + PUSH, respecting opt-outs
            Rendered msg = templates.render(r.type(), ch, p.locale(), r.data());
            queues.enqueue(ch, r.priority(), OutboundMessage.of(r, ch, msg));   // per-channel, per-priority queues
        }
    }
}
```

## Pitfalls & production gotchas

- **Marketing blasts delaying password resets** in a shared queue.
- **Ignoring unsubscribes** or consent (legal and reputation risk).
- **Duplicate notifications** from retried events without deduplication.
- **No bounce handling**, damaging sender reputation until providers block you.
- **Secrets in messages** (one-time codes in logs).

## Interview angle

> **How do you avoid sending duplicate notifications?** A deduplication key per logical notification, checked before sending, with idempotent processing of events.
>
> **How do you prioritise notifications?** Separate queues or priorities per channel and category, so transactional messages never wait behind bulk campaigns.
>
> **What must a notification service respect besides delivery?** User preferences and consent, quiet hours and frequency caps, legal rules, and provider bounce and complaint feedback.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: sd
n: 16
slug: design-checkout
title: "Worked Design: E-Commerce Checkout"
gist: "Correctness first: idempotent order placement, inventory reservation without overselling, payment with a provider, and asynchronous fulfilment via events."
layers: [client, controller, service, repository, db]
permalink: /sd/design-checkout/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Checkout is where money and stock change hands, so correctness beats everything else: never charge twice, never sell stock you don't have, never lose an order. It also faces bursty load (sales, launches) and depends on external payment providers that can be slow or fail.

The design separates a small, strongly consistent core (create the order, reserve inventory, authorise payment) from asynchronous follow-up work (confirmation emails, fulfilment, analytics, search updates), connected by reliable events. Every step is **idempotent** so retries from clients, networks and message brokers are safe.

**Words you'll meet below**

- **Idempotency key**: a client-supplied key making repeated requests safe.
- **Inventory reservation**: holding stock for an order for a limited time.
- **Payment authorisation / capture**: reserving funds / taking them.
- **Saga**: a sequence of local transactions with compensations.
- **Outbox**: reliable event publishing with the database transaction.
- **Reconciliation**: periodically comparing records with the payment provider.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Large retailers learned these lessons through incidents: double charges, oversold launches. Payment providers (Stripe, Adyen) support idempotency keys and webhooks precisely for this.

**In this track.** It combines [consistency]({{ site.baseurl }}/sd/consistency-models/), [async queues]({{ site.baseurl }}/sd/async-queues/), and [ticket booking]({{ site.baseurl }}/sd/design-ticket-booking/)-style reservations. Building blocks: [idempotency]({{ site.baseurl }}/api/idempotency/), [sagas]({{ site.baseurl }}/micro/sagas/), [outbox]({{ site.baseurl }}/micro/outbox/), [webhooks]({{ site.baseurl }}/api/webhooks/) and [database locking]({{ site.baseurl }}/db/db-locking/).

**Where it shows up.** Every online shop, subscription sign-ups, booking platforms, and post-mortems about Black Friday.

</details>

## The idea

**Requirements**: place orders from carts; no overselling; payments charged exactly once; confirmation in under 2 s at p95; peak 500 orders/s during sales; emails and fulfilment can follow asynchronously.

**Flow**:

1. Client sends `POST /checkout` with an **Idempotency-Key**.
2. Service checks the key (return the stored result if seen).
3. **Transaction**: create order (PENDING_PAYMENT), **reserve inventory** with conditional updates (`available >= qty`), write outbox event; commit.
4. **Authorise payment** with the provider (idempotency key = order id); timeouts lead to "pending" state, resolved by webhook or reconciliation.
5. On success: order PAID, reservation converted to allocation, `OrderPaid` event → email, fulfilment, analytics.
6. On failure: release reservation (compensation), order PAYMENT_FAILED.
7. **Expired reservations** (abandoned payments) released by a scheduled job.

**Scale**: hot SKUs during sales are the main contention point; options include per-SKU queues, splitting stock into buckets, or a dedicated inventory service with in-memory reservation and durable log.

## In code

```java
@Service
class CheckoutService {
    @Transactional
    public Order place(String idempotencyKey, CheckoutRequest req, String customerId) {
        Optional<Order> existing = orders.findByIdempotencyKey(customerId, idempotencyKey);
        if (existing.isPresent()) return existing.get();                       // safe retry

        Order order = orders.save(Order.pending(customerId, idempotencyKey, req.lines()));
        for (Line l : req.lines()) {
            int updated = jdbc.update("""
                UPDATE inventory SET available = available - ?, reserved = reserved + ?
                WHERE sku = ? AND available >= ?""", l.qty(), l.qty(), l.sku(), l.qty());
            if (updated == 0) throw new OutOfStockException(l.sku());           // rolls back everything
        }
        outbox.add("OrderPlaced", order.id(), OrderPlaced.of(order));
        return order;
    }
}
// payment authorisation happens after commit, with provider idempotency key = order id;
// a webhook handler and a reconciliation job settle "unknown" outcomes.
```

## Pitfalls & production gotchas

- **Charging inside the database transaction**, holding locks during slow network calls, or charging and then failing to record it.
- **No idempotency**, so double-clicks and retries create double orders.
- **Check-then-act stock checks** (`SELECT` then `UPDATE`) allowing oversell.
- **Treating payment timeouts as failures** (the charge may have succeeded).
- **Synchronous emails and fulfilment calls** in the checkout path.

## Interview angle

> **How do you prevent double charges?** Idempotency keys on the checkout request and on the payment provider call, plus webhook handling and reconciliation for unknown outcomes.
>
> **How do you prevent overselling?** Atomic conditional updates or reservations on inventory within the order transaction, with expiry for abandoned reservations.
>
> **What runs synchronously and what asynchronously?** Order creation, reservation and payment authorisation synchronously; emails, fulfilment, analytics and indexing asynchronously via events.

## My notes

<p class="empty">Nothing here yet.</p>

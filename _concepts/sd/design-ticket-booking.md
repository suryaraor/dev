---
layout: concept
track: sd
n: 19
slug: design-ticket-booking
title: "Worked Design: Ticket & Seat Booking"
gist: "Temporary holds with expiry, conditional updates so a seat is sold once, and a waiting room to survive on-sale spikes."
layers: [client, service, db]
permalink: /sd/design-ticket-booking/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Booking seats for a concert, flight or cinema is a contention problem: many people want the same few seats at the same moment, and each seat must be sold **exactly once**. Users need time to pay, so seats are **held** temporarily, and abandoned holds must be released automatically.

On-sale moments create extreme spikes: a million people arriving at 10:00 for 50,000 seats. Letting everyone hit the booking database at once guarantees failure. A **virtual waiting room** admits users at a controlled rate, turning a spike into a steady queue.

**Words you'll meet below**

- **Hold**: a temporary reservation of a seat for one user, with an expiry.
- **Conditional update**: an update that only succeeds if the current state matches.
- **Optimistic locking**: version checks to detect concurrent changes.
- **Waiting room**: a queue admitting users at a controlled rate.
- **Hold expiry**: releasing seats whose holds weren't paid in time.
- **General admission vs assigned seating**: counts / specific seats.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Ticket on-sales for popular events are among the most extreme traffic spikes on the web, and their failures make the news. The same patterns apply to limited product drops, appointment booking and hotel inventory.

**In this track.** It applies [consistency]({{ site.baseurl }}/sd/consistency-models/), [checkout]({{ site.baseurl }}/sd/design-checkout/) reservation logic, [queues and backpressure]({{ site.baseurl }}/sd/async-queues/) and [caching]({{ site.baseurl }}/sd/caching-strategies/). Building blocks: [database locking]({{ site.baseurl }}/db/db-locking/), [rate limiting]({{ site.baseurl }}/api/rate-limiting/) and [idempotency]({{ site.baseurl }}/api/idempotency/).

**Where it shows up.** Event ticketing, airline seat selection, restaurant and appointment booking, and limited-edition product launches.

</details>

## The idea

**Requirements**: show seat maps with availability; hold seats for 10 minutes during payment; never double-sell; handle 1M users arriving at on-sale time for 50,000 seats.

**Design**:

- **Seat state** per event: AVAILABLE → HELD(user, expiresAt) → SOLD. Stored in the database (source of truth), partitioned by event.
- **Hold**: a single conditional update for the chosen seats; succeed only if all are available (or held but expired).
- **Payment** within the hold window; on success, mark SOLD (conditional on the hold still belonging to the user).
- **Expiry**: a scheduled sweep releases expired holds (conditions also treat expired holds as available).
- **Seat map reads**: served from a cache updated on changes, refreshed often; the hold step is the authoritative check.
- **Waiting room** in front of the on-sale: users get a queue position; tokens admit a fixed number per minute to the booking flow.

## In code

```sql
-- hold up to 4 seats atomically for one user; succeeds only if every seat is free (or its hold expired)
WITH wanted AS (SELECT unnest($2::text[]) AS seat_id)
UPDATE seat s
SET status = 'HELD', held_by = $3, hold_expires_at = now() + interval '10 minutes'
FROM wanted w
WHERE s.event_id = $1 AND s.seat_id = w.seat_id
  AND (s.status = 'AVAILABLE' OR (s.status = 'HELD' AND s.hold_expires_at < now()))
RETURNING s.seat_id;
-- the application checks that the number of returned rows equals the number requested,
-- otherwise it rolls back the transaction and tells the user which seats were taken
```

```java
@Transactional
public Booking confirm(String eventId, List<String> seats, String userId, PaymentResult payment) {
    int sold = jdbc.update("""
        UPDATE seat SET status = 'SOLD'
        WHERE event_id = ? AND seat_id = ANY(?) AND status = 'HELD' AND held_by = ? AND hold_expires_at > now()""",
        eventId, seats.toArray(String[]::new), userId);
    if (sold != seats.size()) { refunds.refund(payment); throw new HoldExpiredException(); }
    return bookings.save(Booking.of(eventId, seats, userId, payment));
}
```

## Pitfalls & production gotchas

- **Check-then-update** races selling a seat twice.
- **Holding database locks** for the whole payment window.
- **Trusting cached seat maps** as availability truth.
- **No waiting room**, so the spike takes everything down for everyone.
- **Bots** buying inventory; add rate limits, verification and purchase limits.

## Interview angle

> **How do you ensure a seat is sold only once?** Conditional updates (or optimistic locking) on the seat's state, so only one transaction can move it from available to held, and from held to sold.
>
> **How do you handle users who abandon payment?** Holds have expiry times; expired holds are treated as available and swept periodically.
>
> **How do you survive an on-sale spike?** A virtual waiting room admitting users at a controlled rate, caching for read-heavy pages, and keeping the booking path small and efficient.

## My notes

<p class="empty">Nothing here yet.</p>

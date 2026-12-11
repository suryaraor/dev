---
layout: concept
track: java
n: 17
slug: date-time
title: "Dates & Times with java.time"
gist: "Instant for machine time, LocalDate for calendar dates, ZonedDateTime for wall-clock time in a place, and never java.util.Date."
layers: [service, repository]
permalink: /java/date-time/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Dates and times are surprisingly hard: time zones, daylight saving changes, leap years, months of different lengths. The old `java.util.Date` and `Calendar` classes made it worse: mutable, confusingly named and easy to misuse.

The **`java.time`** API (Java 8) fixes this with clear, immutable types. Use **`Instant`** for a moment on the timeline (when an order was placed), **`LocalDate`** for a calendar date with no time (a birthday), and **`ZonedDateTime`** when you need a time in a specific place (a meeting at 9:00 in Chicago). Store in UTC, convert to local time only for display.

**Words you'll meet below**

- **`Instant`**: a point on the UTC timeline, with nanosecond precision.
- **`LocalDate` / `LocalTime` / `LocalDateTime`**: date, time, or both, with no time zone.
- **`ZonedDateTime` / `OffsetDateTime`**: date-time with a zone (`America/Chicago`) or a fixed offset (`-06:00`).
- **`Duration` / `Period`**: an amount of time in seconds and nanos / in years, months and days.
- **`Clock`**: an injectable source of "now", which makes time testable.
- **ISO-8601**: the standard text format, such as `2026-12-10T15:30:00Z`.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** `java.time` was designed by the author of Joda-Time and is widely considered one of the best date-time APIs in any language. The underlying rules come from the IANA time zone database, which changes several times a year as governments change their clocks. Every distributed system needs a consistent answer to "what time is it, and where?".

**In this track.** All `java.time` types are [immutable]({{ site.baseurl }}/java/immutability/) and work naturally in [records]({{ site.baseurl }}/java/records/). A `Clock` passed in through [dependency injection]({{ site.baseurl }}/boot/ioc-di/) makes time-based logic easy to unit test.

**Where it shows up.** Timestamps on entities (map `Instant` to `timestamptz` in PostgreSQL), API payloads in ISO-8601, scheduled jobs with a zone (see [`@Scheduled`]({{ site.baseurl }}/boot/async-scheduling/)), billing periods and SLA calculations.

</details>

## The idea

- **Store and transmit `Instant`** (or `OffsetDateTime` in UTC). Convert to `ZonedDateTime` with the user's zone only at the edges.
- **`LocalDate`** for dates that aren't moments: birthdays, due dates, business days.
- **`LocalDateTime` is not a moment**: "2026-03-08T02:30" doesn't exist in Chicago (clocks jump forward). Avoid it for timestamps.
- `Duration` for machine time spans, `Period` for calendar spans ("one month" isn't a fixed number of seconds).
- **Inject a `Clock`** and call `Instant.now(clock)` so tests can fix the time.
- Format with `DateTimeFormatter`, which is immutable and thread-safe (unlike `SimpleDateFormat`).

## In code

```java
@Service
class InvoiceService {
    private final Clock clock;                                     // Clock.systemUTC() bean in production
    InvoiceService(Clock clock) { this.clock = clock; }

    Invoice issue(Order o) {
        Instant now = Instant.now(clock);
        LocalDate due = LocalDate.now(clock).plusDays(30);
        return new Invoice(o.id(), now, due);
    }
}

ZonedDateTime meeting = ZonedDateTime.of(LocalDate.of(2026, 3, 9), LocalTime.of(9, 0), ZoneId.of("America/Chicago"));
Instant sameMoment = meeting.toInstant();                          // store this
ZonedDateTime inIndia = meeting.withZoneSameInstant(ZoneId.of("Asia/Kolkata"));

long days = ChronoUnit.DAYS.between(LocalDate.of(2026, 1, 1), LocalDate.of(2026, 12, 31));
Period age = Period.between(birthDate, LocalDate.now(clock));
String label = DateTimeFormatter.ofPattern("MMM d, yyyy").format(due);

// test
var fixed = Clock.fixed(Instant.parse("2026-12-10T12:00:00Z"), ZoneOffset.UTC);
var service = new InvoiceService(fixed);
```

## Pitfalls & production gotchas

- **Server default time zone.** `LocalDate.now()` without a clock or zone uses the JVM's default, which differs between laptops and containers. Run servers in UTC and pass zones explicitly.
- **`LocalDateTime` for timestamps** loses the zone, so DST changes create duplicates and gaps.
- **Database columns.** Use `timestamptz` (PostgreSQL) for instants; set `hibernate.jdbc.time_zone=UTC`.
- **Jackson** needs the `jackson-datatype-jsr310` module (Spring Boot includes it) and `WRITE_DATES_AS_TIMESTAMPS=false` for ISO strings (Boot's default).
- **Adding months**: Jan 31 plus one month is Feb 28 (or 29). Be explicit about business rules.

## Interview angle

> **`Instant` vs `LocalDateTime` vs `ZonedDateTime`?** A moment in UTC; a date-time with no zone (not a moment); a moment expressed in a specific zone.
>
> **How do you make time-dependent code testable?** Inject a `Clock` and use `now(clock)`.
>
> **Why was `java.util.Date` replaced?** Mutable, not thread-safe (with `SimpleDateFormat`), confusing (0-based months, years since 1900), and no clear separation of dates, times and zones.

## My notes

<p class="empty">Nothing here yet.</p>

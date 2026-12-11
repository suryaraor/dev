---
layout: concept
track: jvm
n: 15
slug: jfr
title: "Java Flight Recorder & Mission Control"
gist: "A built-in, low-overhead recorder of JVM and application events, safe to leave on in production."
layers: [container]
permalink: /jvm/jfr/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Many performance problems are intermittent: a latency spike at 2 a.m., a GC storm once a day. By the time you attach a tool, it's over. **Java Flight Recorder** (JFR) is built into the JVM and records what's happening (allocations, GC, locks, I/O, method samples, exceptions) with overhead typically around 1%, so you can leave it running.

When something goes wrong, you dump the recording and open it in **JDK Mission Control** (JMC) to see what the JVM was doing at that exact time. You can also add your own events, so business operations appear on the same timeline.

**Words you'll meet below**

- **JFR**: Java Flight Recorder, the JVM's event recording framework.
- **Recording**: a set of events captured to a `.jfr` file.
- **Continuous recording**: an always-on recording kept in a rolling buffer.
- **JMC**: JDK Mission Control, the desktop tool for analysing recordings.
- **Custom event**: an application-defined event class extending `jdk.jfr.Event`.
- **JFR streaming**: consuming events live from inside the JVM (Java 14+).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** JFR began as a commercial feature of JRockit and Oracle JDK and was open-sourced in Java 11. It's the JVM's equivalent of an aircraft's black box. Observability platforms (Datadog, Grafana Pyroscope, Elastic) can ingest JFR data for continuous profiling across a fleet.

**In this track.** JFR combines what [GC logs]({{ site.baseurl }}/jvm/gc-tuning/), [thread dumps]({{ site.baseurl }}/jvm/thread-dumps/) and a sampling [profiler]({{ site.baseurl }}/jvm/profiling/) each show, on one timeline. It records [JIT]({{ site.baseurl }}/jvm/jit/) and [class loading]({{ site.baseurl }}/jvm/class-loading/) events too.

**Where it shows up.** Post-incident analysis, latency investigations, allocation hot spots, lock contention, and continuous profiling in production alongside [Actuator metrics]({{ site.baseurl }}/boot/actuator/).

</details>

## The idea

- Start at launch: `-XX:StartFlightRecording` with `settings=default` (low overhead) or `profile` (more detail, a bit more cost).
- Keep a **rolling recording** (`maxage`, `maxsize`) and dump on demand with `jcmd <pid> JFR.dump`.
- In JMC, start with the **Automated Analysis** page, then look at Method Profiling (hot methods), Memory (allocation by class and stack), Lock Instances, Socket and File I/O, Exceptions, and GC pauses.
- **Custom events** put business context (order id, endpoint) on the same timeline as GC and locks.
- `jfr print --events jdk.GarbageCollection rec.jfr` gives quick command-line summaries.

## In code

```bash
java -XX:StartFlightRecording=settings=default,maxage=6h,maxsize=500m,disk=true,dumponexit=true,filename=/recordings/ \
     -jar app.jar

jcmd <pid> JFR.dump name=1 filename=/recordings/incident.jfr     # snapshot the last 6 hours
jfr summary incident.jfr
jfr print --events jdk.ExecutionSample incident.jfr | head
```

```java
@Name("com.acme.Checkout")
@Label("Checkout")
class CheckoutEvent extends Event {
    @Label("Order id") long orderId;
    @Label("Lines") int lines;
}

CheckoutEvent e = new CheckoutEvent();
e.begin();
try { checkout(order); }
finally { e.orderId = order.id(); e.lines = order.lines().size(); e.commit(); }   // ~free when JFR is off
```

## Pitfalls & production gotchas

- **The `profile` settings** add more overhead (allocation and lock thresholds); use `default` for always-on.
- **Recordings on ephemeral disks** vanish with the pod; write to a volume or stream them out.
- **Safepoint bias** affects some older profilers, but JFR's execution samples aren't safepoint-biased, which makes them trustworthy.
- **Sensitive data**: recordings can include strings from events and system properties; treat them carefully.

## Interview angle

> **What is JFR and why is it useful in production?** A built-in, low-overhead event recorder; you can keep it always on and dump the recent history after an incident.
>
> **What can you find with JFR?** Hot methods, allocation hot spots, GC pauses, lock contention, I/O waits and exceptions.
>
> **How do you add application data to JFR?** Extend `jdk.jfr.Event`, set fields, and `commit()`; it costs almost nothing when not recording.

## My notes

<p class="empty">Nothing here yet.</p>

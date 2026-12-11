---
layout: concept
track: jvm
n: 12
slug: heap-dumps
title: "Heap Dumps & Memory Analysis"
gist: "Snapshot every object on the heap and find what retains the most memory, with Eclipse MAT or similar tools."
layers: [container]
permalink: /jvm/heap-dumps/
---

<div class="intro" markdown="1">

**New to this? Start here.**

When memory runs out, you need to see what's actually in it. A **heap dump** is a file containing every object on the heap at one moment, with its fields and references. Opened in an analyser like **Eclipse MAT**, it answers the key questions: which objects take the most memory, and what is keeping them alive?

Taking a dump pauses the application and produces a file about the size of the used heap, so it's a diagnostic tool, not something to run casually. The single most useful setting is to have the JVM dump automatically when it hits `OutOfMemoryError`.

**Words you'll meet below**

- **Heap dump**: an `.hprof` snapshot of all objects on the heap.
- **Dominator tree**: objects ordered by how much memory would be freed if they were collected.
- **Retained size**: memory kept alive only by an object (itself plus everything it dominates).
- **Path to GC roots**: the reference chain from a root to an object, which explains why it's alive.
- **Leak suspects report**: MAT's automatic report of likely leaks.
- **Histogram**: object counts and sizes per class.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Every managed runtime has heap snapshots: Chrome DevTools for JavaScript, dotMemory for .NET. Reading them is a skill: you follow ownership chains, the same way you'd walk a [graph](https://suryarao.in/msds/ds/graphs/) backwards from a node to its roots.

**In this track.** Dumps are the primary tool for [memory leaks]({{ site.baseurl }}/jvm/memory-leaks/) and [OutOfMemoryErrors]({{ site.baseurl }}/jvm/oom-errors/). They show the [object layout]({{ site.baseurl }}/jvm/object-layout/) costs in practice and the [reference types]({{ site.baseurl }}/jvm/reference-types/) holding things.

**Where it shows up.** Post-mortems after OOM crashes, soak-test investigations, and checking how much an in-memory cache really costs.

</details>

## The idea

- **Automatic on OOM:** `-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/dumps/` (a persistent volume in Kubernetes).
- **On demand:** `jcmd <pid> GC.heap_dump /dumps/app.hprof` (live objects only by default, which triggers a full GC first).
- **Analyse:** Eclipse MAT (Leak Suspects, Dominator Tree, Path to GC Roots excluding weak references), IntelliJ's profiler, VisualVM.
- **Compare two dumps** taken hours apart to see what grows.
- **Security:** a heap dump contains everything in memory, including passwords, tokens and personal data. Handle it like production data.

## In code

```bash
java -XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/dumps -XX:+ExitOnOutOfMemoryError -jar app.jar

kubectl exec shop-7d9f -- jcmd 1 GC.heap_dump /dumps/shop.hprof
kubectl cp shop-7d9f:/dumps/shop.hprof ./shop.hprof

# quick histogram without a full dump
kubectl exec shop-7d9f -- jcmd 1 GC.class_histogram | head -15
```

```text
Dominator tree (MAT)                               Retained heap
java.util.concurrent.ConcurrentHashMap @ 0x7f...     1,412 MB  (68%)
  <- static QUOTES in com.acme.pricing.QuoteService
```

That one line, a static field holding 68% of the heap, is a typical leak finding.

## Pitfalls & production gotchas

- **Disk space.** A 4 GB heap gives a 4 GB file; an ephemeral container filesystem may be too small or vanish on restart. Write to a volume.
- **Pause.** Dumping a large heap can freeze the app for seconds; take the pod out of rotation first.
- **Analysing on a laptop.** MAT needs memory comparable to the dump; increase its `-Xmx` or analyse on a bigger machine with MAT's headless mode.
- **Sensitive data.** Don't upload dumps to public analysis services.
- **Restarting with `ExitOnOutOfMemoryError`** is good (a clean restart beats a zombie JVM), but only if the dump was written first.

## Interview angle

> **How do you investigate an `OutOfMemoryError`?** Get a heap dump (ideally automatic on OOM), open the dominator tree, find the largest retained objects and follow their path to GC roots.
>
> **What is retained size?** The memory that would be freed if that object were collected.
>
> **What risks come with heap dumps?** Pauses, large files, and sensitive data inside them.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: jvm
n: 3
slug: memory-areas
title: "Memory Areas: Heap, Stacks & Metaspace"
gist: "Objects live on the shared heap, each thread has its own stack, class metadata sits in metaspace, and the JVM uses more native memory than -Xmx."
layers: [container]
permalink: /jvm/memory-areas/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A running JVM divides memory into areas with different jobs. The **heap** holds every object you create with `new`, shared by all threads and cleaned by the garbage collector. Each **thread stack** holds that thread's method calls and local variables. **Metaspace** holds class definitions.

When a container gets OOM-killed even though "the heap is only 2 GB", it's usually because these other areas (stacks, metaspace, code cache, direct buffers) need memory too. Knowing what lives where tells you which setting to change and which error to expect.

**Words you'll meet below**

- **Heap**: memory for objects and arrays, sized by `-Xms` and `-Xmx`.
- **Stack**: per-thread memory for method frames (local variables, operands), sized by `-Xss`.
- **Stack frame**: one method call's slot on the stack.
- **Metaspace**: native memory for class metadata (replaced PermGen in Java 8).
- **Code cache**: memory for JIT-compiled native code.
- **Direct memory**: off-heap buffers used by NIO, Netty and some drivers.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Every managed runtime splits memory similarly: a garbage-collected heap plus per-thread [stacks](https://suryarao.in/msds/ds/stacks/). C and C++ give you the same stack and heap without a collector. Containers made the "total process memory" view essential, because the kernel kills a process that exceeds its limit with no Java-level error at all.

**In this track.** The heap is what the [garbage collector]({{ site.baseurl }}/jvm/gc-basics/) manages; [object layout]({{ site.baseurl }}/jvm/object-layout/) determines how much each object costs. Running out of any area gives a specific [OutOfMemoryError]({{ site.baseurl }}/jvm/oom-errors/). [Container sizing]({{ site.baseurl }}/jvm/containers/) must budget for all of them.

**Where it shows up.** Pod memory limits, `StackOverflowError` from deep recursion, `OutOfMemoryError: Metaspace` in apps that generate classes, and virtual threads, whose stacks live on the heap.

</details>

## The idea

- **Heap:** young generation (new objects) and old generation (survivors), managed by the GC. Sized with `-Xmx` or, in containers, `-XX:MaxRAMPercentage`.
- **Stacks:** one per platform thread, default 1 MB (`-Xss`). 500 threads can reserve 500 MB of address space (committed lazily, but still real). Virtual threads store their stacks as heap objects that grow and shrink.
- **Metaspace:** unbounded by default; cap with `-XX:MaxMetaspaceSize` so leaks fail loudly.
- **Code cache:** `-XX:ReservedCodeCacheSize` (240 MB default with tiered compilation).
- **Direct buffers:** `-XX:MaxDirectMemorySize` (defaults to the max heap size).
- **Other native:** GC data structures, thread metadata, the JVM itself, and native libraries.

Rule of thumb: total process memory ≈ heap + 200 to 500 MB for a typical Spring Boot service.

## In code

```bash
# see where native memory goes (small overhead; enable at startup)
java -XX:NativeMemoryTracking=summary -jar app.jar
jcmd <pid> VM.native_memory summary

jcmd <pid> GC.heap_info                 # heap regions and usage
jstat -gcutil <pid> 1s                  # generation occupancy, every second
```

```text
Native Memory Tracking:
Total: reserved=3.1GB, committed=1.2GB
-                 Java Heap (reserved=2.0GB, committed=768MB)
-                     Class (reserved=1.0GB, committed=82MB)
-                    Thread (reserved=210MB, committed=210MB)
-                      Code (reserved=244MB, committed=48MB)
-                        GC (reserved=110MB, committed=70MB)
```

## Pitfalls & production gotchas

- **`-Xmx` equal to the container limit** guarantees an OOM kill once native memory grows; leave headroom (heap about 70 to 75% of the limit).
- **Thousands of platform threads** eat memory in stacks; use pools or virtual threads.
- **Unbounded metaspace** hides class-loader leaks until the node runs out of memory.
- **Direct buffer leaks** (Netty, NIO) don't show in heap dumps; watch `BufferPool` metrics.
- **Reading RSS as heap.** The OS-reported memory includes everything above; compare with NMT before tuning the heap.

## Interview angle

> **What's stored on the stack vs the heap?** Stack: method frames with primitives and references. Heap: all objects and arrays, shared across threads.
>
> **What replaced PermGen and why?** Metaspace (Java 8), in native memory, growing dynamically, which removed most "PermGen space" errors.
>
> **Why can a Java container be OOM-killed with heap to spare?** Non-heap memory (stacks, metaspace, code cache, direct buffers, GC structures) pushes total usage past the limit.

## My notes

<p class="empty">Nothing here yet.</p>

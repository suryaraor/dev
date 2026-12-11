---
layout: concept
track: jvm
n: 9
slug: jit
title: "The JIT Compiler & Warm-Up"
gist: "HotSpot interprets first, then compiles hot code in tiers with optimisations based on what it observed, and can undo them when assumptions break."
layers: [container]
permalink: /jvm/jit/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Java starts slow and gets fast. When your service starts, bytecode is **interpreted**. As methods get called thousands of times, the **just-in-time compiler** turns them into native machine code, first quickly with few optimisations (C1), then thoroughly with aggressive ones (C2).

The trick is that the JIT optimises for what it has actually *seen*: if a call site always receives an `ArrayList`, it can inline `ArrayList.get` directly. If a `LinkedList` shows up later, it **deoptimises** and recompiles. That's why warm Java can beat statically compiled code, and why the first minutes after a deploy are slower.

**Words you'll meet below**

- **Tiered compilation**: interpreter, then C1 (fast compile), then C2 (optimised compile).
- **Hot method**: a method called often enough to be compiled.
- **Inlining**: copying a called method's body into the caller, removing call overhead and enabling further optimisations.
- **Escape analysis**: proving an object doesn't leave a method, so it can be eliminated or kept in registers.
- **Deoptimisation**: discarding compiled code whose assumptions became invalid.
- **Warm-up**: the period after startup before hot code is fully compiled.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Profile-guided JIT compilation is shared by the JVM, .NET and JavaScript engines like V8. The alternative is ahead-of-time compilation (C, Go, Rust, GraalVM native image): instant peak speed at startup but no runtime profiling. Java's current work (Project Leyden, CRaC) tries to get both.

**In this track.** The JIT works on bytecode loaded by [class loading]({{ site.baseurl }}/jvm/class-loading/) and stores code in the code cache ([memory areas]({{ site.baseurl }}/jvm/memory-areas/)). Warm-up is the other half of [startup]({{ site.baseurl }}/jvm/startup/) cost, and it's why [benchmarks]({{ site.baseurl }}/jvm/benchmarking/) need JMH.

**Where it shows up.** Slow first requests after a deploy, autoscaling where new pods are slower than old ones, misleading microbenchmarks, and CPU spikes right after startup while compilers run.

</details>

## The idea

- **Tiers:** 0 interpreter, 1 to 3 C1 with varying profiling, 4 C2. Thresholds of roughly 2,000 invocations for C1 and 15,000 for C2 (loops are counted too).
- **Key optimisations:** inlining (the gateway to everything else), escape analysis and scalar replacement, loop unrolling, null-check and bounds-check elimination, intrinsics (hand-tuned code for `System.arraycopy`, `String` operations, crypto), and speculative devirtualisation of interface calls.
- **Megamorphic call sites** (many implementations seen) can't be inlined; small, monomorphic hot paths get the best code.
- **Warm-up strategies:** send synthetic traffic before marking ready, keep minimum replicas warm, or reduce startup work (CDS, CRaC).

## In code

```bash
java -XX:+UnlockDiagnosticVMOptions -XX:+PrintCompilation -jar app.jar | head
jcmd <pid> Compiler.codecache            # code cache usage
jcmd <pid> Compiler.queue                # what's waiting to be compiled
```

```text
   1052  412       3       com.acme.PriceService::price (48 bytes)
   1210  455       4       com.acme.PriceService::price (48 bytes)
   1211  412       3       com.acme.PriceService::price (48 bytes)   made not entrant
```

Timestamp, compile id, tier: the method was compiled by C1 (tier 3), then C2 (tier 4), and the C1 version retired.

A warm-up hook before readiness:

```java
@EventListener(ApplicationReadyEvent.class)
void warmUp() {
    for (int i = 0; i < 5_000; i++) pricing.price(SAMPLE_SKU);   // exercise hot paths before traffic
}
```

## Pitfalls & production gotchas

- **Full code cache** stops compilation ("CodeCache is full. Compiler has been disabled") and performance collapses; raise `ReservedCodeCacheSize` if you see it.
- **Huge methods** (over 8,000 bytes of bytecode) aren't compiled by default; split them.
- **Exceptions in hot loops** are expensive; the JIT can omit stack traces (`OmitStackTraceInFastThrow`), which makes logs confusing ("NullPointerException" with no trace).
- **CPU-limited containers** give the JIT few threads, stretching warm-up; give pods more CPU during startup if possible.
- **Microbenchmarks with loops in `main`** measure the interpreter and dead-code elimination, not your code.

## Interview angle

> **What is tiered compilation?** Interpreting, then compiling with C1 for fast startup, then recompiling hot code with C2 for peak performance.
>
> **What is deoptimisation?** Throwing away compiled code when a speculative assumption (like a single receiver type) becomes false, and returning to the interpreter.
>
> **Why is inlining so important?** It removes call overhead and lets the compiler optimise across method boundaries: escape analysis, constant folding and more.

## My notes

<p class="empty">Nothing here yet.</p>

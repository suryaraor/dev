---
layout: concept
track: jvm
n: 19
slug: benchmarking
title: "Microbenchmarking with JMH"
gist: "Measuring small pieces of Java code correctly requires a harness that handles warm-up, dead-code elimination and statistics."
layers: [service]
permalink: /jvm/benchmarking/
---

<div class="intro" markdown="1">

**New to this? Start here.**

"Which is faster, a stream or a loop?" The tempting way to find out is to time a loop in `main` with `System.nanoTime()`. On the JVM that almost always gives the wrong answer: the code may still be interpreted, the JIT may notice the result is unused and delete the work entirely, or a GC may land in the middle.

**JMH** (Java Microbenchmark Harness), written by the JVM engineers, handles all of this: warm-up iterations, separate forks, preventing dead-code elimination, and statistical results with error bars. For anything smaller than a whole request, it's the right tool.

**Words you'll meet below**

- **Microbenchmark**: measuring a small unit of code in isolation.
- **Warm-up iteration**: a run discarded so the JIT can compile the code.
- **Fork**: running the benchmark in a fresh JVM to avoid interference.
- **Dead-code elimination**: the JIT removing computation whose result is never used.
- **`Blackhole`**: JMH's way of consuming results so they can't be eliminated.
- **Throughput vs average time**: operations per second vs time per operation.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Benchmarking is experimental science: control the variables, repeat, report uncertainty. Every ecosystem has a harness (Google Benchmark for C++, BenchmarkDotNet, Criterion for Rust). For whole systems, load-testing tools like Gatling, k6 and JMeter play the same role at the request level.

**In this track.** JMH exists because of the [JIT]({{ site.baseurl }}/jvm/jit/): warm-up, inlining and escape analysis all change results. Use [profilers]({{ site.baseurl }}/jvm/profiling/) to find what to benchmark, and JMH's GC profiler to check allocation, which drives [GC]({{ site.baseurl }}/jvm/gc-tuning/) cost.

**Where it shows up.** Choosing between implementations in hot code (JSON libraries, parsing, collections), checking that an optimisation is real, and catching performance regressions in libraries.

</details>

## The idea

- One `@Benchmark` method per variant; return the result or pass it to a `Blackhole`.
- Put inputs in `@State` objects, set up in `@Setup`, so constant folding can't precompute the answer.
- Defaults (5 warm-up, 5 measured iterations, 5 forks) are reasonable; report the error, not just the mean.
- `-prof gc` shows allocation per operation; `-prof async` attaches async-profiler.
- Benchmark what matters: a 2x win on code that takes 0.1% of request time is invisible.

## In code

```java
@State(Scope.Benchmark)
@BenchmarkMode(Mode.AverageTime)
@OutputTimeUnit(TimeUnit.MICROSECONDS)
@Warmup(iterations = 5) @Measurement(iterations = 5) @Fork(2)
public class SumBench {
    @Param({"1000", "100000"}) int size;
    List<Integer> boxed;
    int[] primitive;

    @Setup public void setup() {
        boxed = IntStream.range(0, size).boxed().toList();
        primitive = IntStream.range(0, size).toArray();
    }

    @Benchmark public long streamBoxed() { return boxed.stream().mapToLong(Integer::longValue).sum(); }
    @Benchmark public long loopPrimitive() { long s = 0; for (int v : primitive) s += v; return s; }
}
```

```text
Benchmark                 (size)  Mode  Cnt    Score    Error  Units
SumBench.loopPrimitive    100000  avgt   10   21.304 ±  0.412  us/op
SumBench.streamBoxed      100000  avgt   10  118.877 ±  4.103  us/op
```

## Pitfalls & production gotchas

- **Hand-rolled timing loops** measure the interpreter, OSR compilation or nothing at all.
- **Unused results** get eliminated; return them or use `Blackhole.consume`.
- **Constant inputs** get folded; keep inputs in state fields.
- **Benchmarking on a laptop on battery** with other apps running adds noise; use a quiet machine.
- **Generalising microbenchmarks** to production: real code has different data, caches and contention. Confirm with load tests.

## Interview angle

> **Why can't you benchmark Java with `System.nanoTime` in a loop?** JIT warm-up, dead-code elimination, constant folding, GC and OSR distort the results.
>
> **What does JMH do for you?** Warm-up, forking, preventing dead code and constant folding, and statistical reporting.
>
> **Microbenchmark or load test?** Microbenchmarks for comparing small implementations; load tests for system behaviour and capacity.

## My notes

<p class="empty">Nothing here yet.</p>

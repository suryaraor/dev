---
layout: concept
track: conc
n: 11
slug: fork-join
title: "Fork/Join & Parallel Streams"
gist: "Split CPU-heavy work into subtasks, run them on all cores with work stealing, and join the results."
layers: [service]
permalink: /conc/fork-join/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Some problems are big but easy to split: sum a billion numbers, process every pixel of an image, sort a huge array. **Fork/Join** splits a task in half, then in half again, until pieces are small enough to do directly, runs the pieces on all CPU cores, and combines the answers.

The **ForkJoinPool** that runs this uses **work stealing**: idle threads take tasks from busy threads' queues, so all cores stay busy. Parallel streams and some `CompletableFuture` defaults use the shared **common pool**, which is why misusing it in a web server causes trouble.

**Words you'll meet below**

- **Divide and conquer**: split a problem, solve the parts, combine the results.
- **`ForkJoinPool`**: an executor designed for many small, splittable tasks.
- **`RecursiveTask` / `RecursiveAction`**: a fork/join task with / without a result.
- **Work stealing**: idle workers take queued tasks from other workers.
- **Common pool**: the JVM-wide shared `ForkJoinPool`, sized to cores minus one.
- **Threshold**: the size below which a task is computed directly.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Fork/join is [divide-and-conquer recursion](https://suryarao.in/msds/ds/recursion/) made parallel, the same structure as merge sort in [sorting](https://suryarao.in/msds/ds/sorting/). Similar runtimes exist elsewhere (Intel TBB, .NET's TPL, Rayon in Rust). It is also the engine under Java's virtual-thread scheduler.

**In this track.** It's a special-purpose [executor]({{ site.baseurl }}/conc/executors/) for CPU-bound work, the opposite of I/O-bound pools in [pool sizing]({{ site.baseurl }}/conc/pool-sizing/). It schedules [virtual threads]({{ site.baseurl }}/conc/virtual-threads/) internally. Parallel streams come from the [streams]({{ site.baseurl }}/java/streams/) API.

**Where it shows up.** Parallel streams in batch jobs and reports, image and data processing, and the "parallel stream made our API slower" incident.

</details>

## The idea

- Parallelism pays off only when there's **enough work** per element (or enough elements), the work is **CPU-bound**, the source **splits well** (arrays and `ArrayList` yes, `LinkedList` and I/O streams no), and there's **no shared mutable state**.
- The common pool is shared by every parallel stream and default-async `CompletableFuture` in the JVM; blocking in it starves everyone.
- To run a parallel stream in a dedicated pool, submit it from inside a custom `ForkJoinPool` (a known, slightly hacky pattern).
- Ordering constraints (`forEachOrdered`, `findFirst`, `limit` on ordered streams) reduce the speed-up.

## In code

```java
class SumTask extends RecursiveTask<Long> {
    private static final int THRESHOLD = 10_000;
    private final long[] data; private final int from, to;
    SumTask(long[] data, int from, int to) { this.data = data; this.from = from; this.to = to; }

    @Override protected Long compute() {
        if (to - from <= THRESHOLD) {
            long s = 0; for (int i = from; i < to; i++) s += data[i]; return s;
        }
        int mid = (from + to) >>> 1;
        SumTask left = new SumTask(data, from, mid);
        left.fork();                                        // run asynchronously
        long right = new SumTask(data, mid, to).compute();  // do the other half here
        return right + left.join();
    }
}
long total = ForkJoinPool.commonPool().invoke(new SumTask(values, 0, values.length));

// parallel stream in a dedicated pool, away from the common pool
ForkJoinPool reportPool = new ForkJoinPool(4);
Map<String, Long> counts = reportPool.submit(() ->
        rows.parallelStream().collect(Collectors.groupingByConcurrent(Row::region, Collectors.counting()))).get();
```

## Pitfalls & production gotchas

- **Parallel streams in request handlers** compete with every other request for the same few common-pool threads.
- **Blocking I/O in fork/join tasks** idles cores; fork/join is for computation.
- **Shared mutable accumulators** (adding to an `ArrayList` from `forEach`) cause races; use collectors.
- **Small inputs** run slower in parallel because of splitting and coordination overhead. Measure with [JMH]({{ site.baseurl }}/jvm/benchmarking/).
- **Containers with one CPU** give the common pool one thread (or zero parallelism), so "parallel" changes nothing.

## Interview angle

> **What is work stealing?** Each worker has a deque of tasks; idle workers steal from the other end of busy workers' deques, keeping cores busy with little contention.
>
> **When should you use a parallel stream?** Large, splittable, CPU-bound, stateless workloads, measured to be faster, and not on a shared request-serving path.
>
> **Why is blocking in the common pool a problem?** It's shared and small (cores minus one), so blocked threads starve all other parallel work in the JVM.

## My notes

<p class="empty">Nothing here yet.</p>

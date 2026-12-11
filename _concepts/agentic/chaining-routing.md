---
layout: concept
track: agentic
n: 6
slug: chaining-routing
title: "Chaining, Routing & Parallelization"
gist: "Three workflow patterns that solve most problems: break a task into steps, send each input to the right handler, and run independent calls at once."
layers: [service]
permalink: /agentic/chaining-routing/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Most useful LLM features are workflows built from three simple patterns. **Prompt chaining** splits a task into steps, each a focused call whose output feeds the next: outline, then draft, then translate. **Routing** classifies the input first and sends it to a specialised prompt, model or handler: billing questions one way, bug reports another. **Parallelization** runs independent calls at the same time, either splitting work into parts (**sectioning**) or asking the same question several times and combining the answers (**voting**).

Each step is small enough to test and tune on its own, and plain Java code holds them together, with checks between steps.

**Words you'll meet below**

**Words you'll meet below**

- **Prompt chaining**: a fixed sequence of calls, each using the previous output.
- **Gate**: a programmatic check between steps that can stop the chain.
- **Routing**: classifying input and dispatching it to a specialised path.
- **Sectioning**: splitting a task into independent parts run in parallel.
- **Voting**: running the same task several times and aggregating the results.
- **Fan-out / fan-in**: starting parallel work and joining the results.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** These patterns predate LLMs: pipelines, dispatchers and scatter-gather are classic integration patterns. LLMs simply became a new kind of step inside them, which is why Java developers find them familiar.

**In this track.** When to prefer workflows is ({{ site.baseurl }}/agentic/workflows-vs-agents/); dynamic splitting by a model is ({{ site.baseurl }}/agentic/orchestrator-workers/); checking outputs is ({{ site.baseurl }}/agentic/evaluator-optimizer/). Concurrency tools for fan-out are in ({{ site.baseurl }}/conc/structured-concurrency/).

**Where it shows up.** Support triage, document processing, content generation, guardrail checks run alongside the main answer, and code review split by concern.

</details>

## The idea

- **Chain when steps are known and each is easier alone**; add gates that check the intermediate result.
- **Route when inputs differ in kind**; a cheap fast model often does the classification.
- **Parallelize independent work** to cut latency, and run guardrail checks next to the main call rather than after it.
- **Vote when one answer is not reliable enough**: several reviews of the same code, majority or any-flag aggregation.
- **Keep the glue in code**: retries, validation and branching are ordinary Java.

## In code

```java
// routing with a small model, then parallel sectioning with virtual threads
Category c = router.classify(ticket);                       // claude-haiku-5-5, structured output
Handler h = switch (c) {
    case BILLING -> billingHandler;
    case BUG -> bugHandler;
    default -> generalHandler;
};

try (var scope = new StructuredTaskScope.ShutdownOnFailure()) {   // Java 21 preview API
    var answer    = scope.fork(() -> h.answer(ticket));
    var safety    = scope.fork(() -> guard.check(ticket));   // guardrail runs alongside
    var sentiment = scope.fork(() -> mood.score(ticket));
    scope.join().throwIfFailed();
    if (safety.get().blocked()) return Reply.escalate(safety.get().reason());
    return Reply.of(answer.get(), sentiment.get());
}
```

## Pitfalls & production gotchas

- **Long chains without gates**, so an early mistake flows silently to the end.
- **Routing everything to the most expensive path** "to be safe".
- **Parallel calls that are not independent**, producing inconsistent pieces.
- **Voting without a clear aggregation rule.**
- **Rate limits** hit by unbounded fan-out; use a bounded executor or semaphore.

## Interview angle

> **What is prompt chaining and when is it useful?** A fixed sequence of focused calls, each using the previous output; useful when a task splits cleanly into easier steps.
>
> **How does routing save money?** A cheap classifier sends simple inputs to cheap paths and only hard ones to expensive models or prompts.
>
> **Sectioning versus voting?** Sectioning splits different parts of a task across parallel calls; voting runs the same task several times and combines the answers.

## My notes

<p class="empty">Nothing here yet.</p>

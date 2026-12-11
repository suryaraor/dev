---
layout: concept
track: agentic
n: 8
slug: evaluator-optimizer
title: "Evaluator–Optimizer & Self-Checking"
gist: "One call produces, another judges against clear criteria, and the loop repeats until the work passes or a limit is reached."
layers: [service]
permalink: /agentic/evaluator-optimizer/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Writers revise and engineers review. The **evaluator–optimizer** pattern gives LLM features the same habit. A **generator** produces a draft. An **evaluator** checks it against explicit criteria and returns specific feedback. The generator revises using the feedback, and the loop repeats until the evaluator passes it or an iteration limit is reached.

It works when two things are true: there are clear criteria for "good", and feedback actually improves the result. The strongest evaluators are not models at all: a compiler, a test suite, a schema validator, a policy rule. A model evaluator, often with a rubric, covers what code cannot check, such as tone, completeness or faithfulness to a source.

**Words you'll meet below**

**Words you'll meet below**

- **Generator**: the call that produces or revises the output.
- **Evaluator**: a check, by code or by a model, that passes or fails it with feedback.
- **Rubric**: explicit, independently checkable criteria for a pass.
- **LLM as judge**: a model scoring another model's output.
- **Iteration limit**: the maximum number of revise-and-check rounds.
- **Ground truth check**: a deterministic test such as compiling, running tests or validating a schema.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** A single pass is a first draft. Systems that check and revise catch errors that a single call cannot see in itself, which is why coding agents run tests and why managed agent platforms add graders with rubrics.

**In this track.** Tests as the agent's evaluator are ({{ site.baseurl }}/agentic/tests-as-feedback/); measuring a system offline is ({{ site.baseurl }}/agentic/agent-evals/); rubric-graded outcomes on Claude are part of ({{ site.baseurl }}/claude/managed-agents/).

**Where it shows up.** Code generation with tests, translation, policy-compliant replies, report writing and data extraction with validation.

</details>

## The idea

- **Prefer deterministic evaluators**: compile, test, validate, look up. Use a model judge for what code cannot check.
- **Write the rubric down**: five to ten concrete criteria, each checkable on its own.
- **Feedback must be specific**: which criterion failed and why, not just a score.
- **Cap the iterations**, and return the best attempt with its remaining issues when the cap is hit.
- **Use a separate context for the judge**, so it does not grade its own reasoning.
- **Check that the loop helps**: if revisions do not raise the eval score, remove the loop.

## In code

```java
record Verdict(boolean pass, List<String> failedCriteria, String feedback) {}

Draft produce(Request req) {
    Draft draft = generator.draft(req);
    for (int round = 1; round <= 3; round++) {
        List<String> hard = validator.check(draft);            // deterministic rules first
        Verdict v = hard.isEmpty() ? judge.grade(req, draft, RUBRIC)
                                   : new Verdict(false, hard, String.join("; ", hard));
        if (v.pass()) return draft;
        draft = generator.revise(req, draft, v.feedback());
    }
    return draft.withWarning("did not pass all checks after 3 rounds");
}
```

## Pitfalls & production gotchas

- **Vague criteria** ("is it good?") that produce random verdicts.
- **A judge that shares the generator's context** and rubber-stamps its own work.
- **Unbounded revision loops**, or loops that oscillate between two drafts.
- **Model judges where a test would do.**
- **Never validating the judge** against human labels.

## Interview angle

> **When does the evaluator–optimizer pattern help?** When there are clear criteria and feedback measurably improves the output.
>
> **Why prefer deterministic evaluators?** Tests, compilers and validators are reliable and cheap; model judges are for qualities code cannot check.
>
> **How do you keep a revise loop safe?** An iteration cap, specific feedback and returning the best attempt with its known issues.

## My notes

<p class="empty">Nothing here yet.</p>

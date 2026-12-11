---
layout: concept
track: ai
n: 17
slug: evals
title: "Evaluating LLM Features"
gist: "Build a test set of real cases, score outputs automatically (exact checks, rubric-based LLM judges, retrieval metrics), and run it on every prompt or model change."
layers: [service]
permalink: /ai/evals/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Traditional tests assert exact outputs. LLM outputs vary, and "good" is often a judgement: is this summary accurate, is this answer grounded, is the tone right? That doesn't mean you can't test; it means you test differently. An **evaluation** ("eval") runs your feature over a **dataset** of representative inputs and **scores** the outputs, giving a number you can track across prompt changes, model upgrades and retrieval tweaks.

Scoring uses several methods: **deterministic checks** where possible (valid JSON, correct category, contains a citation), **reference comparison** against expected answers, **LLM-as-judge** with a clear rubric for subjective qualities, and **retrieval metrics** for RAG. Human review calibrates the automated scores.

**Words you'll meet below**

- **Eval dataset**: inputs with expected outputs or criteria.
- **Deterministic check**: a programmatic pass/fail test on output.
- **LLM-as-judge**: a model grading outputs against a rubric.
- **Faithfulness / groundedness**: answer supported by provided context.
- **Answer relevance**: answer addresses the question.
- **Regression eval**: comparing a change against the baseline.
- **Online evaluation**: scoring samples of production traffic, plus user feedback.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Evaluation is now considered the core discipline of LLM engineering. Tools range from frameworks (Spring AI evaluators, LangChain4j, promptfoo, Ragas, DeepEval) to platforms with dataset management and dashboards. The data science ideas behind it (held-out sets, metrics, [cross-validation](https://suryarao.in/msds/ml/cross-validation/)) carry over directly.

**In this track.** Evals gate changes to [prompts]({{ site.baseurl }}/ai/prompt-engineering/), [structured output]({{ site.baseurl }}/ai/structured-output/), [RAG]({{ site.baseurl }}/ai/rag/) and [agents]({{ site.baseurl }}/ai/agents/); production signals come from [LLM observability]({{ site.baseurl }}/ai/llm-observability/). Running them in CI follows the testing track ([tests in CI]({{ site.baseurl }}/test/tests-in-ci/)).

**Where it shows up.** Prompt pull requests with eval score diffs, model upgrade decisions, weekly quality reports, and "it got worse after the update" investigations.

</details>

## The idea

- **Start with 30–100 real cases** (from logs, support tickets, domain experts), including hard and adversarial ones; grow it with every production failure.
- **Deterministic checks first**: schema valid, category correct, required fields present, no forbidden content.
- **LLM-as-judge for qualities**: a specific rubric, a capable judge model, and spot-checks by humans to verify the judge agrees.
- **RAG**: score retrieval (was the right chunk retrieved?) separately from generation (was the answer faithful?).
- **Run on every change** to prompts, models, chunking or tools; compare with the baseline.
- **Online**: thumbs up/down, escalations to humans, sampled judge scoring of real traffic.

## In code

```java
@SpringBootTest
class RefundDecisionEvalIT {
    @Autowired RefundService refunds;
    @Autowired ChatClient.Builder judgeBuilder;

    record Case(String request, Decision expected) {}

    @Test
    void decisionsMatchPolicyOnEvalSet() throws IOException {
        List<Case> cases = EvalData.load("evals/refund-decisions.jsonl", Case.class);   // 80 labelled cases
        long correct = cases.stream().filter(c -> refunds.decide(c.request()).decision() == c.expected()).count();
        double accuracy = (double) correct / cases.size();
        assertThat(accuracy).as("refund decision accuracy").isGreaterThanOrEqualTo(0.92);   // baseline 0.94
    }

    @Test
    void policyAnswersAreGrounded() {
        var evaluator = new FactCheckingEvaluator(judgeBuilder);          // LLM-as-judge for faithfulness
        for (var c : EvalData.load("evals/policy-questions.jsonl", PolicyCase.class)) {
            var response = assistant.answerWithContext(c.question());
            var result = evaluator.evaluate(new EvaluationRequest(c.question(), response.context(), response.answer()));
            assertThat(result.isPass()).as(c.question()).isTrue();
        }
    }
}
```

## Pitfalls & production gotchas

- **"Vibe checks"** on three examples instead of a dataset.
- **Datasets that don't reflect real traffic** (too easy, no edge cases).
- **Trusting an LLM judge** without checking it against human labels.
- **Only measuring the final answer** in RAG, hiding retrieval failures.
- **Evals too slow or costly** to run, so nobody runs them; keep a fast core set.

## Interview angle

> **How do you test an LLM feature?** With an evaluation set of realistic cases, scored by deterministic checks, reference comparisons and rubric-based LLM judges, run on every change.
>
> **What is LLM-as-judge?** Using a model with a clear rubric to grade outputs for qualities like accuracy or groundedness, calibrated against human review.
>
> **How do you evaluate RAG?** Separately: retrieval (were relevant chunks found?) and generation (is the answer faithful to them and relevant to the question?).

## My notes

<p class="empty">Nothing here yet.</p>

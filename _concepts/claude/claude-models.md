---
layout: concept
track: claude
n: 1
slug: claude-models
title: "The Claude Model Family & Choosing a Model"
gist: "Opus, Sonnet and Haiku trade capability for speed and price; pick per route, measure, and expect the lineup to change every few months."
layers: [service]
permalink: /claude/claude-models/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Claude is not one model but a family. **Opus** is the capable default for hard reasoning, coding and agent work. **Sonnet** is fast and strong for everyday coding, chat and enterprise tasks. **Haiku** is the small, cheap, fast one for classification, extraction and high-volume sub-tasks. Above them sits **Fable**, Anthropic's most capable widely released model, priced for the hardest long-horizon work.

Each model is addressed by an exact ID such as `claude-opus-5-5`. New versions arrive every few months, older ones are retired on a published schedule, and each release can change pricing, defaults and even which request fields are accepted. So "which model?" is not a one-time decision: it is a setting you revisit, backed by an eval that tells you whether the switch helped.

**Words you'll meet below**

**Words you'll meet below**

- **Model ID**: the exact string you send, e.g. `claude-opus-5-5`; never invent date suffixes.
- **Tier**: Haiku (small), Sonnet (balanced), Opus (capable), Fable (most capable).
- **Context window**: how many tokens a request can hold; 1M on current models.
- **Input / output price**: dollars per million tokens read and written; output costs about five times input.
- **Effort**: a per-request dial for how hard the model works (`low` to `max`).
- **Deprecation**: the published date after which a model ID stops working.
- **Models API**: `GET /v1/models`, which reports context size and capabilities live.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** For years the practical question was "which provider?". With Claude, the question became "which tier, at what effort, for which route?". A support chatbot, a nightly batch summariser and a coding agent in the same company should usually run on different settings.

**In this track.** Effort and thinking are in ({{ site.baseurl }}/claude/thinking-effort/); the cost side is ({{ site.baseurl }}/agentic/agent-cost/); keeping up with releases is ({{ site.baseurl }}/claude/keeping-up/). The general model-choice trade-offs (hosted vs local) are in ({{ site.baseurl }}/ai/local-models/).

**Where it shows up.** Every Spring service that calls Claude has a `model` property somewhere. Teams that hard-code it in twenty places pay for it at every release.

</details>

## The idea

- **Default to the most capable model that meets your latency and cost budget**, then step down only where an eval shows quality holds.
- **Opus for agents and hard reasoning; Sonnet for everyday coding and high-traffic chat; Haiku for classification, routing, extraction and sub-agents that read a lot.**
- **Before swapping models, try lower effort on the same model.** On current models, lower effort often matches an older model at high effort, and keeps one prompt cache.
- **Use exact IDs from the docs.** Model strings are complete as published; appending a date you remember from an older model gives a 404.
- **Put the model in configuration, per route**, so a release means a config change plus an eval run, not a code hunt.
- **Read the migration notes on every upgrade.** New models have changed defaults (thinking on, effort levels) and removed fields (sampling parameters, prefill, budget tokens).
- **Ask the Models API** for live context size and capabilities instead of hard-coding a table.

## In code

```yaml
# application.yml: one model setting per route, not one global constant
ai:
  routes:
    support-chat:   { model: claude-sonnet-5-5, effort: low }
    ticket-triage:  { model: claude-haiku-5-5,  effort: low }
    code-review:    { model: claude-opus-5-5,   effort: high }
```

```java
@ConfigurationProperties("ai")
record AiRoutes(Map<String, Route> routes) {
    record Route(String model, String effort) {}
}

@Service
class ClaudeGateway {
    private final AnthropicClient client = AnthropicOkHttpClient.fromEnv();
    private final AiRoutes routes;

    ClaudeGateway(AiRoutes routes) { this.routes = routes; }

    String ask(String route, String prompt) {
        var r = routes.routes().get(route);
        var params = MessageCreateParams.builder()
            .model(r.model())                       // the String overload works for every model ID
            .maxTokens(16000L)
            .outputConfig(OutputConfig.builder()
                .effort(switch (r.effort()) {
                    case "low" -> OutputConfig.Effort.LOW;
                    case "medium" -> OutputConfig.Effort.MEDIUM;
                    default -> OutputConfig.Effort.HIGH;
                }).build())
            .addUserMessage(prompt)
            .build();
        return client.messages().create(params).content().stream()
            .flatMap(b -> b.text().stream()).map(TextBlock::text)
            .collect(Collectors.joining());
    }
}
```

## Pitfalls & production gotchas

- **Downgrading for cost without measuring** and quietly losing quality on the hard 10% of requests.
- **Hard-coded model IDs** scattered across services, so a retirement date becomes an outage.
- **Carrying old request fields forward**: `temperature`, assistant prefill or a thinking budget that newer models reject with a 400.
- **Comparing models on a handful of hand-picked prompts** instead of an eval set drawn from real traffic.
- **Mixing models inside one conversation**, which throws away the prompt cache each time.

## Interview angle

> **How do you choose a Claude model for a feature?** Start with the capable default, define an eval from real requests, then try lower effort and smaller tiers per route, keeping the cheapest setting that holds quality at an acceptable latency.
>
> **Why put the model ID in configuration?** Models are released and retired every few months; per-route configuration makes upgrades a config change plus an eval run.
>
> **What usually breaks when you upgrade a model?** Request fields the new model rejects, changed defaults such as effort or thinking, and prompts tuned to the old model's habits.

## My notes

<p class="empty">Nothing here yet.</p>

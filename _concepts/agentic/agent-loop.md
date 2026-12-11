---
layout: concept
track: agentic
n: 2
slug: agent-loop
title: "The Agent Loop"
gist: "Call the model with tools; if it asks for tools, run them and send back the results; repeat until it stops. Everything else is detail."
layers: [service]
permalink: /agentic/agent-loop/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Under every agent framework sits the same loop. Send the model the conversation and a list of tools. If the response's stop reason is **tool use**, run each requested tool, append the results to the conversation, and call the model again. If the stop reason is **end turn**, you are done. The model decides which tools to call and when to stop; your code decides which tools exist, executes them, and enforces limits.

Writing this loop yourself once is the best way to understand agents. In production you can keep your own loop (for custom approvals and logging) or use a helper such as the Java SDK's tool runner, which runs the loop for annotated tool classes.

**Words you'll meet below**

**Words you'll meet below**

- **tool_use block**: the model's request to call a tool, with an ID and JSON input.
- **tool_result block**: your answer, sent back with the same ID.
- **Parallel tool calls**: several tool_use blocks in one response, to run together.
- **Stop reason**: `tool_use` to continue, `end_turn` to finish, `max_tokens` or `refusal` to handle.
- **Tool runner**: an SDK helper that runs the loop for you.
- **is_error**: a flag on a tool result that tells the model the tool failed.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** "Agent" sounds complex, but the mechanism is a while loop. The real difficulty lies in the tools, the context and the limits around it, which is what the rest of this track covers.

**In this track.** What tools to offer is ({{ site.baseurl }}/agentic/tool-design/); keeping the loop's context healthy is ({{ site.baseurl }}/agentic/context-engineering/); limits and long runs are ({{ site.baseurl }}/agentic/long-running-agents/). The Claude-specific API details are in ({{ site.baseurl }}/claude/messages-api/).

**Where it shows up.** Every agent: coding tools, support bots with actions, research assistants, operations helpers.

</details>

## The idea

- **Loop while the stop reason is tool use**; handle `max_tokens`, `refusal` and `pause_turn` explicitly.
- **Run parallel tool calls together** and return all results in one user message.
- **Return errors as tool results** with `is_error`, so the model can adapt, rather than throwing out of the loop.
- **Append the full assistant content** each turn, including thinking blocks, unchanged.
- **Enforce limits in code**: maximum turns, wall-clock time, token or dollar budget.
- **Log every tool call and result**: this trace is how you debug agents.

## In code

```java
List<MessageParam> history = new ArrayList<>(List.of(MessageParam.ofUserOfContentBlockParams(
    List.of(ContentBlockParam.ofText(TextBlockParam.builder().text(task).build())))));

for (int turn = 0; turn < MAX_TURNS; turn++) {
    Message r = client.messages().create(MessageCreateParams.builder()
        .model("claude-opus-5-5").maxTokens(16000L)
        .tools(toolDefinitions).messages(history).build());
    history.add(r.toParam());                                   // keep every block

    if (!r.stopReason().map(s -> s.equals(StopReason.TOOL_USE)).orElse(false)) {
        return finalText(r);                                    // end_turn (check refusal and max_tokens too)
    }
    List<ContentBlockParam> results = r.content().stream()
        .flatMap(b -> b.toolUse().stream())
        .parallel()
        .map(call -> {
            try {
                String out = tools.execute(call.name(), call._input().convert(Map.class));
                return ContentBlockParam.ofToolResult(ToolResultBlockParam.builder()
                    .toolUseId(call.id()).content(out).build());
            } catch (Exception e) {
                return ContentBlockParam.ofToolResult(ToolResultBlockParam.builder()
                    .toolUseId(call.id()).content("Error: " + e.getMessage()).isError(true).build());
            }
        }).toList();
    history.add(MessageParam.ofUserOfContentBlockParams(results));   // all results, one message
}
throw new AgentLimitExceeded("no answer after " + MAX_TURNS + " turns");
```

## Pitfalls & production gotchas

- **Unbounded loops**: no turn, time or cost limit.
- **Splitting parallel results across several messages**, which teaches the model to stop calling tools in parallel.
- **Throwing on tool errors** instead of returning them to the model.
- **Dropping thinking or tool blocks** from the history between turns.
- **No trace of the calls**, so a bad outcome cannot be explained.

## Interview angle

> **Describe the agent loop.** Call the model with tools; while it stops for tool use, execute the calls and send back their results; stop when it ends its turn or a limit is reached.
>
> **How should a failing tool be reported?** As a tool result marked as an error, with a useful message, so the model can try another approach.
>
> **What limits does every agent loop need?** Maximum turns, wall-clock time and a cost or token budget, enforced in code.

## My notes

<p class="empty">Nothing here yet.</p>

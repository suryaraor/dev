---
layout: concept
track: claude
n: 9
slug: compaction
title: "Context Editing & Compaction"
gist: "Keep long agent runs inside the window: clear stale tool results as you go, and summarise old history when the window fills."
layers: [service]
permalink: /claude/compaction/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A coding or research agent can run for hours. Each tool result (a file, a search page, a test log) stays in the conversation, and eventually the context window fills. Even before that, stale results distract the model and cost money on every turn.

Claude offers two server-side remedies. **Context editing** clears old tool results or thinking blocks once the conversation passes a threshold, leaving a placeholder. **Compaction** summarises the earlier conversation into a compaction block when the window approaches a limit, so the run continues from a summary rather than failing.

**Words you'll meet below**

**Words you'll meet below**

- **Context editing**: automatically clearing old tool results or thinking from the history.
- **Compaction**: server-side summarising of earlier turns into a compaction block.
- **Compaction block**: a content block that stands in for the summarised history; you must send it back.
- **Trigger threshold**: the token count at which clearing or compaction starts.
- **Context rot**: quality dropping as the window fills with irrelevant material.
- **Append-only history**: a harness that never edits earlier turns, which newer models expect.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Hand-written "summarise the conversation when it gets long" code was common and fragile. Moving it into the API made it consistent, and made long-running agents practical.

**In this track.** Why and what to keep in context is ({{ site.baseurl }}/agentic/context-engineering/); state that must survive across sessions is ({{ site.baseurl }}/claude/memory-tool/); long runs in general are ({{ site.baseurl }}/agentic/long-running-agents/).

**Where it shows up.** Coding agents, research agents, support chats that last all day, and any loop with large tool results.

</details>

## The idea

- **Clear first, summarise later**: dropping stale tool results is lossless for most tasks; summarising loses detail.
- **Append the whole response content**, not just its text, to your history; the compaction block must travel with the conversation.
- **Never edit earlier turns yourself** on newer models; keep the harness append-only and let the API manage context.
- **Persist what must survive** (decisions, file lists, open questions) in memory or files, not only in context.
- **Measure quality on long runs**: compaction that drops a crucial constraint shows up as late mistakes.

## In code

```json
{
  "model": "claude-opus-5-5",
  "max_tokens": 16000,
  "context_management": {
    "edits": [ { "type": "clear_tool_uses_20250919" } ]
  },
  "tools": [ "..." ],
  "messages": [ "..." ]
}
```

```java
// the critical rule for compaction in your loop: keep every block, not just the text
Message r = client.messages().create(params);
history.add(r.toParam());          // keeps tool_use, thinking and compaction blocks intact
// wrong: history.add(MessageParam.ofAssistant(textOnly(r)));
```

## Pitfalls & production gotchas

- **Appending only the text** of each response, silently losing compaction state and thinking.
- **Hand-trimming old messages** in a way that breaks tool_use and tool_result pairing.
- **Relying on compaction for facts that must never be lost**; write them to memory or a file.
- **Thresholds set so low** that useful recent results get cleared.
- **No eval on long runs**, so degradation after compaction goes unnoticed.

## Interview angle

> **Context editing versus compaction?** Editing clears stale tool results or thinking; compaction summarises earlier history into a block when the window nears its limit.
>
> **What breaks if you append only the response text?** The compaction block and other non-text blocks are lost, so the API cannot reconstruct the compacted history.
>
> **Where should critical facts live in a long agent run?** In durable memory or files, not only in the context that may be summarised.

## My notes

<p class="empty">Nothing here yet.</p>

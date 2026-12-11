---
layout: concept
track: claude
n: 6
slug: structured-outputs
title: "Structured Outputs & Strict Tools"
gist: "Constrain Claude's answer to your JSON schema, or its tool arguments to the tool's schema, so parsing never fails."
layers: [service]
permalink: /claude/structured-outputs/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Asking a model to "reply in JSON" works most of the time, and most of the time is not good enough for a backend. **Structured outputs** make the response follow a JSON schema you supply: the API constrains generation so the result always parses and always has the required fields. In Java the SDK can derive that schema from a record and hand you back a typed object.

The same idea applies to tools. Marking a tool **strict** guarantees that the arguments Claude sends match the tool's input schema exactly, with no missing required fields and no invented properties.

**Words you'll meet below**

**Words you'll meet below**

- **Structured outputs**: `output_config.format` with a JSON schema the response must follow.
- **Strict tool**: `strict: true` on a tool definition, guaranteeing schema-valid arguments.
- **additionalProperties: false**: the schema rule that forbids unexpected fields; required for strict mode.
- **Typed response**: the SDK parsing the JSON straight into your record class.
- **Prefill**: the old trick of starting the assistant's reply with `{`; removed on current models.
- **Semantic validation**: checking that valid JSON also makes sense (dates in range, IDs exist).

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Early LLM integrations were full of regexes and retry loops around broken JSON. Constrained decoding moved format correctness into the API, leaving your code to check meaning rather than syntax.

**In this track.** Strict tools are part of every tool loop in ({{ site.baseurl }}/agentic/agent-loop/) and good tool design ({{ site.baseurl }}/agentic/tool-design/). Framework-level output mapping is covered in ({{ site.baseurl }}/ai/structured-output/).

**Where it shows up.** Extraction from emails and documents, classification, form filling, routing decisions, and any tool call that changes data.

</details>

## The idea

- **Use structured outputs whenever code consumes the answer**; free text is for humans.
- **Derive the schema from a Java record** so the contract lives in one place and is type-checked.
- **Mark tools strict** when they change state; a guaranteed argument shape removes a whole class of bugs.
- **Schema-valid is not correct**: still validate business rules (amount positive, customer exists, enum allowed for this user).
- **Keep schemas small and flat**; deeply nested optional structures are harder for the model and for you.
- **Do not combine with citations**: the API rejects structured output together with citations.

## In code

```java
record Ticket(String category, String priority, String summary, List<String> affectedServices) {}

StructuredMessageCreateParams<Ticket> params = MessageCreateParams.builder()
    .model("claude-haiku-5-5")
    .maxTokens(2000L)
    .outputConfig(Ticket.class)                 // schema derived from the record
    .addUserMessage("Classify this support email:\n\n" + emailBody)
    .build();

Ticket t = client.messages().create(params).content().stream()
    .flatMap(b -> b.text().stream())
    .map(typed -> typed.text())                 // already a Ticket, not a String
    .findFirst().orElseThrow();

if (!Set.of("P1", "P2", "P3").contains(t.priority())) throw new IllegalStateException("bad priority");
```

```json
{
  "name": "refund_order",
  "description": "Refund an order the current user owns. Use only after confirming the order ID with the user.",
  "strict": true,
  "input_schema": {
    "type": "object",
    "properties": { "orderId": { "type": "string" }, "reason": { "type": "string" } },
    "required": ["orderId", "reason"],
    "additionalProperties": false
  }
}
```

## Pitfalls & production gotchas

- **Parsing free text with regexes** when the API can guarantee the shape.
- **Trusting schema-valid output as true**; the model can still pick the wrong category.
- **Strict schemas without `additionalProperties: false`**, which strict mode requires.
- **Old prefill tricks** carried into code for models that reject assistant prefill.
- **Forced tool choice to get JSON**; on newer models use structured outputs instead.

## Interview angle

> **How do you get reliable JSON from Claude?** Structured outputs with a schema, ideally derived from a typed class, plus business validation of the parsed result.
>
> **What does `strict: true` on a tool guarantee?** That the tool arguments validate exactly against its input schema.
>
> **Why still validate after structured output?** The format is guaranteed, the meaning is not.

## My notes

<p class="empty">Nothing here yet.</p>

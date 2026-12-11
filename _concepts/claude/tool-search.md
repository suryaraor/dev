---
layout: concept
track: claude
n: 8
slug: tool-search
title: "Tool Search & Programmatic Tool Calling"
gist: "Hundreds of tools without hundreds of schemas in context, and many tool calls composed in code instead of round trips."
layers: [service, container]
permalink: /claude/tool-search/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Two problems appear as agents grow. First, **too many tools**: an enterprise agent can have hundreds, and loading every schema into every request wastes tokens and confuses the model. Second, **too many round trips**: fetching a customer, then each of their orders, then stock for each item means dozens of calls, each passing big results through the model's context.

**Tool search** solves the first: you mark most tools as deferred, and Claude searches the catalogue and loads only the few it needs. **Programmatic tool calling** solves the second: Claude writes a short script in the code-execution sandbox that calls your tools as functions, loops and filters there, and returns only the final result to the conversation.

**Words you'll meet below**

**Words you'll meet below**

- **Deferred loading**: `defer_loading: true`, so a tool's schema is not sent up front.
- **Tool search tool**: a server tool (regex or BM25) that finds deferred tools by name and description.
- **Programmatic tool calling**: tools called from code running in the sandbox, not from the conversation.
- **allowed_callers**: the tool field that lets code execution call your tool.
- **Round trip**: one model turn spent on one tool call and its result.
- **Context pollution**: large intermediate results filling the window with data never used again.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** "Give the agent every API we have" failed in practice: models pick worse tools from huge menus and spend context on schemas. Loading tools on demand and composing calls in code mirror how a developer works: search the docs, then write a script.

**In this track.** Tool descriptions that search can find are part of ({{ site.baseurl }}/agentic/tool-design/); keeping context lean is ({{ site.baseurl }}/agentic/context-engineering/); the cache-friendly design is explained in ({{ site.baseurl }}/claude/prompt-caching/).

**Where it shows up.** Internal platform agents with many APIs, MCP setups with several servers, and data-heavy tasks such as reconciliation and reporting.

</details>

## The idea

- **Keep a few core tools always loaded; defer the long tail.** Never defer everything, including the search tool itself.
- **Write descriptions for search**: name the business objects and verbs a user would mention.
- **Tool search appends schemas rather than swapping them**, so the cached prefix survives.
- **Use programmatic calling for loops and filters** over many records; only the summary enters the context.
- **Return compact, typed results** from tools that code will call; the script, not the model, reads them.
- **Not every tool should be callable from code**: keep approval-gated actions as normal tool calls.

## In code

```json
{
  "tools": [
    { "type": "tool_search_tool_bm25_20251119", "name": "tool_search_tool_bm25" },
    { "name": "get_customer", "description": "Look up a customer by ID or email", "input_schema": { "type": "object", "properties": { "query": { "type": "string" } }, "required": ["query"] } },
    { "name": "list_invoices", "description": "List invoices for a customer and month", "defer_loading": true, "input_schema": { "type": "object", "properties": { "customerId": { "type": "string" }, "month": { "type": "string" } }, "required": ["customerId", "month"] } },
    { "type": "code_execution_20260120", "name": "code_execution" },
    { "name": "get_order", "description": "Fetch one order with its lines", "allowed_callers": ["code_execution_20260120"], "input_schema": { "type": "object", "properties": { "orderId": { "type": "string" } }, "required": ["orderId"] } }
  ]
}
```

```python
# what Claude might write inside the sandbox: 200 calls, one small result
late = []
for oid in order_ids:
    o = await get_order(orderId=oid)
    if o["status"] == "SHIPPED" and o["deliveredDays"] > 7:
        late.append(oid)
print(len(late), late[:10])
```

## Pitfalls & production gotchas

- **Deferring every tool**, which the API rejects, or deferring the ones used on every request.
- **Vague names like `process` or `handle`** that search can never match.
- **Letting code call destructive tools** that should require a person's approval.
- **Tools that return megabytes**; even in code, keep results focused.
- **Swapping the tool list mid-session** instead of using search, which invalidates the cache.

## Interview angle

> **How do you give an agent hundreds of tools?** Defer most of them and let a tool search tool load the relevant few on demand.
>
> **What does programmatic tool calling save?** Round trips and context: intermediate results stay in the sandbox and only the final output returns to the model.
>
> **Why does tool search preserve the prompt cache?** It appends newly loaded schemas instead of changing the tool list at the front of the prompt.

## My notes

<p class="empty">Nothing here yet.</p>

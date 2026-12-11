---
layout: concept
track: ai
n: 9
slug: tool-calling
title: "Tool Calling (Function Calling)"
gist: "Let the model request calls to your Java methods with structured arguments; your code executes them with real permissions and returns results."
layers: [service]
permalink: /ai/tool-calling/
---

<div class="intro" markdown="1">

**New to this? Start here.**

An LLM alone can't check an order's status, look up today's stock, or book a delivery slot. **Tool calling** lets it ask your application to do so. You describe available tools (name, description, parameter schema); the model, when it decides a tool is needed, replies with a **tool call** (`getOrderStatus(orderId="981")`) instead of text; your code executes the method and sends the result back; the model continues with real data.

Spring AI and LangChain4j turn annotated Java methods into tools and run this loop for you. The critical design point: the model only *requests* actions. Your code decides whether to execute them, with the **user's permissions**, validation and limits. A tool is an API exposed to a very persuadable caller.

**Words you'll meet below**

- **Tool / function**: a described operation the model may request.
- **Tool call**: the model's structured request with arguments.
- **Tool result**: your method's output returned to the model.
- **Tool loop**: repeated call-execute-respond cycles until a final answer.
- **Parallel tool calls**: several tool calls in one model turn.
- **Read vs write tools**: queries / actions with side effects.
- **Human-in-the-loop confirmation**: requiring user approval before risky actions.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Function calling arrived in major APIs in 2023 and is the basis for agents and the Model Context Protocol. Models are trained to choose tools and fill arguments well, but they can still pick the wrong tool or be manipulated by injected text.

**In this track.** Tools are built with [Spring AI]({{ site.baseurl }}/ai/spring-ai/) `@Tool` or [LangChain4j]({{ site.baseurl }}/ai/langchain4j/); shared across apps via [MCP]({{ site.baseurl }}/ai/mcp/); combined into [agents]({{ site.baseurl }}/ai/agents/); secured against [prompt injection]({{ site.baseurl }}/ai/llm-security/). Authorization rules come from the security track ([authorization]({{ site.baseurl }}/sec/authorization/)).

**Where it shows up.** Order-status assistants, internal ops bots, natural-language interfaces to APIs, and booking or support flows.

</details>

## The idea

- **Small, well-described tools** with clear names and parameter descriptions; the description is how the model chooses.
- **Execute with the end user's identity and permissions**, never a superuser account.
- **Validate arguments** like any API input; the model can produce anything.
- **Read tools freely; write tools carefully**: confirmations for irreversible or costly actions, idempotency keys, limits.
- **Return concise, structured results**, not huge payloads.
- **Cap the loop** (maximum tool calls per request) and time out.
- **Log tool calls** for audit.

## In code

```java
@Component
class OrderTools {
    private final OrderService orders;
    private final CurrentUser currentUser;

    @Tool(description = "Get the status and expected delivery date of one of the current customer's orders")
    OrderStatusView getOrderStatus(@ToolParam(description = "Order number, e.g. 981") String orderId) {
        return orders.statusFor(currentUser.id(), orderId)            // scoped to the signed-in customer
            .orElseThrow(() -> new IllegalArgumentException("No such order for this customer"));
    }

    @Tool(description = "List the current customer's 5 most recent orders")
    List<OrderSummary> recentOrders() {
        return orders.recentFor(currentUser.id(), 5);
    }

    @Tool(description = "Request cancellation of an order that has not shipped. Requires the customer to have confirmed.")
    CancellationResult requestCancellation(String orderId, @ToolParam(description = "true only if the customer explicitly confirmed") boolean customerConfirmed) {
        if (!customerConfirmed) return CancellationResult.needsConfirmation(orderId);
        return orders.cancel(currentUser.id(), orderId, IdempotencyKey.forConversation());
    }
}

String reply = assistant.prompt()
    .user("Where is my last order, and can you cancel it if it hasn't shipped?")
    .tools(orderTools)
    .call()
    .content();
```

## Pitfalls & production gotchas

- **Tools running with service-level privileges**, letting a manipulated model access other customers' data.
- **Write tools without confirmation**, executing actions the user didn't intend.
- **Vague descriptions**, so the model picks the wrong tool or invents arguments.
- **Giant tool results** blowing the context budget.
- **Unbounded tool loops** burning tokens.

## Interview angle

> **How does tool calling work?** The model receives tool schemas, responds with a structured tool call, the application executes it and returns the result, and the model continues.
>
> **Who executes the tool?** Your application, never the model; that's where permissions, validation and limits are enforced.
>
> **How do you make write actions safe?** Run them with the user's permissions, validate arguments, require explicit confirmation for risky actions, use idempotency keys, and audit.

## My notes

<p class="empty">Nothing here yet.</p>

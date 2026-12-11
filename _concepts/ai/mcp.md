---
layout: concept
track: ai
n: 10
slug: mcp
title: "Model Context Protocol (MCP)"
gist: "An open protocol for exposing tools, resources and prompts to AI applications, so one integration works across many assistants and agents."
layers: [service]
permalink: /ai/mcp/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Every AI application that wants to talk to GitHub, a database, or your internal order system used to need its own custom integration. The **Model Context Protocol** (MCP) standardises it: an **MCP server** exposes **tools** (actions), **resources** (readable data) and **prompts** (templates); an **MCP client** inside an AI application (an IDE assistant, a desktop chat app, your own Spring AI service) discovers and uses them.

For Java developers, MCP cuts both ways. You can **consume** existing MCP servers from a Spring AI app, or **publish** your own services' capabilities as an MCP server so assistants across the company can use them. The same security questions as tool calling apply, multiplied by the number of clients.

**Words you'll meet below**

- **MCP server**: exposes tools, resources and prompts.
- **MCP client / host**: the AI application connecting to servers.
- **Transport**: stdio for local processes, Streamable HTTP for remote servers.
- **Tool / resource / prompt**: action / data / template primitives.
- **Capability negotiation**: client and server agreeing on supported features.
- **Authorization**: OAuth-based auth for remote MCP servers.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Anthropic introduced MCP in late 2024; it has since been adopted by many AI tools and model providers and is governed as an open project. Spring AI provides MCP client and server starters, building on the official Java SDK.

**In this track.** MCP standardises [tool calling]({{ site.baseurl }}/ai/tool-calling/) for [agents]({{ site.baseurl }}/ai/agents/); its security concerns are in [LLM security]({{ site.baseurl }}/ai/llm-security/). Remote MCP auth uses [OAuth 2]({{ site.baseurl }}/sec/oauth2/).

**Where it shows up.** Developer tools connecting to internal systems, company-wide assistants, and platform teams publishing "AI-ready" internal APIs.

</details>

## The idea

- **Consume**: configure MCP client connections; tools appear to your `ChatClient` like local tools.
- **Publish**: annotate service methods as tools and run the MCP server starter; choose Streamable HTTP for remote use.
- **Expose narrow capabilities**, not a generic "run SQL" tool.
- **Authenticate and authorise** each call as the end user (OAuth for remote servers), and audit.
- **Treat third-party MCP servers as untrusted code and data**: review, pin versions, restrict their permissions; tool descriptions and results can contain injected instructions.

## In code

```properties
# MCP server: expose this Spring Boot app's tools over Streamable HTTP
spring.ai.mcp.server.name=orders-mcp
spring.ai.mcp.server.version=1.0.0
spring.ai.mcp.server.protocol=STREAMABLE
```

```java
@Configuration
class McpServerConfig {
    @Bean
    ToolCallbackProvider orderToolsProvider(OrderTools orderTools) {
        return MethodToolCallbackProvider.builder().toolObjects(orderTools).build();   // @Tool methods become MCP tools
    }
}
```

```yaml
# MCP client in another Spring AI app: connect to the orders server
spring:
  ai:
    mcp:
      client:
        streamable-http:
          connections:
            orders:
              url: https://orders-mcp.internal.acme.com
```

```java
// tools discovered from MCP servers are offered to the model like local tools
ChatClient ops = builder.defaultToolCallbacks(mcpToolCallbacks).build();
```

## Pitfalls & production gotchas

- **Over-powerful tools** ("execute any SQL") exposed to every assistant.
- **Shared service credentials** instead of per-user authorization.
- **Installing community MCP servers** without review, giving them access to secrets and files.
- **Tool poisoning**: malicious descriptions or results instructing the model.
- **Too many tools** offered at once, confusing the model and wasting tokens.

## Interview angle

> **What is MCP?** An open protocol for AI applications to discover and use tools, resources and prompts from servers, standardising integrations.
>
> **How does MCP relate to tool calling?** MCP standardises how tools are described and invoked across applications; the model still uses tool calling under the hood.
>
> **What are MCP's security risks?** Over-privileged tools, weak authorization, untrusted servers, and injected instructions in tool descriptions or results.

## My notes

<p class="empty">Nothing here yet.</p>

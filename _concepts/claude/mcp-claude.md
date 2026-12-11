---
layout: concept
track: claude
n: 12
slug: mcp-claude
title: "MCP with Claude & Building MCP Servers in Java"
gist: "Expose your systems once as an MCP server, and every MCP client (Claude Code, the Claude apps, the API connector) can use them."
layers: [service, controller]
permalink: /claude/mcp-claude/
---

<div class="intro" markdown="1">

**New to this? Start here.**

The **Model Context Protocol (MCP)** is an open standard for connecting AI applications to tools and data. You write an **MCP server** that exposes tools (actions), resources (readable data) and prompts; any **MCP client** can discover and call them. Claude Code, the Claude desktop and web apps, and the Messages API's MCP connector are all clients.

For a Java team this is the practical integration point: wrap your order service, your feature-flag API or your on-call runbooks as an MCP server with Spring AI, and they become usable from Claude Code in the terminal and from agents built on the API, without writing a separate integration for each.

**Words you'll meet below**

**Words you'll meet below**

- **MCP server**: exposes tools, resources and prompts over the protocol.
- **MCP client**: discovers and calls them (Claude Code, the Claude apps, the API connector).
- **Transport**: stdio for local processes, streamable HTTP for remote servers.
- **MCP connector**: the Messages API feature that calls a remote MCP server for you.
- **OAuth for MCP**: how remote servers authenticate the user behind the client.
- **Tool annotations**: hints such as read-only or destructive on a tool.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Before MCP, every AI product had its own plugin format. MCP played the role that LSP played for editors: build the integration once, use it everywhere.

**In this track.** The protocol basics are in ({{ site.baseurl }}/ai/mcp/); designing the tools you expose is ({{ site.baseurl }}/agentic/tool-design/); credentials are ({{ site.baseurl }}/agentic/agent-identity/).

**Where it shows up.** Internal developer platforms, support tooling, database and observability access for coding agents, and company knowledge bases.

</details>

## The idea

- **Expose capabilities, not endpoints**: `find_customer_orders` beats a thin wrapper over twelve REST calls.
- **Remote servers over HTTP with OAuth** for shared, multi-user use; stdio for local developer tools.
- **Authorise per user, not per server**: the tool must act with the caller's permissions.
- **Mark read-only and destructive tools** and require approval for the latter in clients.
- **Return concise, structured results** and helpful error messages the model can act on.
- **Version and test the server** like any API; clients cache tool lists.

## In code

```java
// Spring AI MCP server: annotated methods become MCP tools
@Service
class OrderTools {
    private final OrderService orders;
    OrderTools(OrderService orders) { this.orders = orders; }

    @Tool(description = "Find a customer's recent orders by customer email. Read-only.")
    List<OrderSummary> findOrders(@ToolParam(description = "customer email") String email,
                                  @ToolParam(description = "max results, 1-20") int limit) {
        return orders.recentFor(email, Math.min(limit, 20));
    }
}

@Bean
ToolCallbackProvider orderToolProvider(OrderTools tools) {
    return MethodToolCallbackProvider.builder().toolObjects(tools).build();
}
// with spring-ai-starter-mcp-server-webmvc on the classpath, this is served over streamable HTTP
```

```bash
# use it from Claude Code
claude mcp add --transport http orders https://orders-mcp.internal.example.com/mcp
```

## Pitfalls & production gotchas

- **One service account behind the server**, so every user can see every customer's data.
- **Hundreds of tiny tools** mirroring REST endpoints, which models use poorly.
- **Destructive tools without annotations or approval** in the client.
- **Trusting tool results from third-party servers**; they can carry prompt injection.
- **Huge responses** (whole tables) that flood the client's context.

## Interview angle

> **Why build an MCP server instead of a custom integration?** One server works with every MCP client: Claude Code, the Claude apps and agents built on the API.
>
> **What is the most important security property of a remote MCP server?** It acts with the calling user's authorisation, typically via OAuth, not with one all-powerful account.
>
> **stdio versus HTTP transport?** stdio for local single-user processes; streamable HTTP for shared remote servers.

## My notes

<p class="empty">Nothing here yet.</p>

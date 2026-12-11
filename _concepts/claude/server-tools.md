---
layout: concept
track: claude
n: 7
slug: server-tools
title: "Server Tools: Web Search, Web Fetch & Code Execution"
gist: "Tools Anthropic runs for you: declare them in the request and Claude searches the web, reads pages and runs code in a sandbox, with no loop on your side."
layers: [service, container]
permalink: /claude/server-tools/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Most tools are **client tools**: Claude asks, your code runs the function and sends back the result. **Server tools** run on Anthropic's side. You declare them in the request, and Claude can search the web, fetch a URL or run Python and shell commands in a sandboxed container, all inside one API call. The results come back as content blocks alongside the answer.

This is the quickest way to give an assistant fresh information (news, current docs, today's prices) or real computation (parse a CSV, plot a chart, check arithmetic) without hosting anything yourself.

**Words you'll meet below**

**Words you'll meet below**

- **Server tool**: executed by Anthropic; you only declare it.
- **Client tool**: executed by your code in your loop.
- **Web search**: queries the web and returns results with citations.
- **Web fetch**: reads the content of a URL already present in the conversation.
- **Code execution**: a sandboxed container where Claude runs code and creates files.
- **pause_turn**: a stop reason meaning a long server-side turn paused; send the response back to continue.
- **allowed_domains**: a list that limits where search and fetch may go.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Hosting a safe sandbox and a search integration is real work. Server tools turn both into a line of configuration, at the price of less control over exactly what runs.

**In this track.** Client tools and the loop are in ({{ site.baseurl }}/agentic/agent-loop/); calling many tools from code is ({{ site.baseurl }}/claude/tool-search/). Security around fetched content is in ({{ site.baseurl }}/agentic/agent-security/).

**Where it shows up.** Research assistants, "what changed in version X" questions, data analysis on uploaded files, and report generation.

</details>

## The idea

- **Declare, do not implement**: server tools need no handler code, only a tool entry.
- **Restrict domains** for search and fetch when the feature is about known sources (your docs, a vendor's site).
- **Handle `pause_turn`**: send the assistant content back unchanged to let a long server turn continue.
- **Treat fetched pages as untrusted data**; a web page can contain instructions aimed at the model.
- **Code execution is for computation and files**, not for reaching your internal systems.
- **Server tool errors come back as result blocks**, not exceptions; check them.

## In code

```java
MessageCreateParams params = MessageCreateParams.builder()
    .model("claude-opus-5-5")
    .maxTokens(16000L)
    .addTool(WebSearchTool20260318.builder()
        .maxUses(5L)
        .allowedDomains(List.of("docs.spring.io", "openjdk.org"))
        .build())
    .addTool(CodeExecutionTool20260120.builder().build())
    .addUserMessage("What changed in virtual-thread pinning between JDK 21 and JDK 24? "
        + "Then estimate, with code, how many carrier threads a 16-core box uses by default.")
    .build();

Message r = client.messages().create(params);
// r.content() mixes server_tool_use, web_search_tool_result, code execution results and text with citations
r.content().forEach(b -> b.text().ifPresent(t -> System.out.println(t.text())));
```

## Pitfalls & production gotchas

- **Unrestricted web access** for a feature that only needs your own documentation.
- **Ignoring `pause_turn`** and showing a half-finished answer.
- **Feeding fetched text into tools that act** (send email, update records) without a human check.
- **Assuming fetch can visit any URL**; it only fetches URLs already in the conversation.
- **Forgetting cost**: each search and each container session is billed on top of tokens.

## Interview angle

> **What is the difference between a server tool and a client tool?** A server tool runs on Anthropic's infrastructure inside the API call; a client tool is executed by your code in your loop.
>
> **How do you keep web search safe and relevant?** Limit domains, cap uses, cite sources and treat fetched content as untrusted.
>
> **What does `pause_turn` mean?** A long server-side turn paused; you resend the conversation with that response to let it continue.

## My notes

<p class="empty">Nothing here yet.</p>

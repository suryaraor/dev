---
layout: concept
track: ai
n: 4
slug: langchain4j
title: "LangChain4j"
gist: "A Java LLM library built around declarative AI Services: annotate an interface, and LangChain4j implements it with prompts, memory, tools and retrieval."
layers: [service]
permalink: /ai/langchain4j/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**LangChain4j** is the other major Java library for LLM applications, framework-agnostic but with Spring Boot and Quarkus integrations. Its signature feature is **AI Services**: you declare a Java interface with annotated methods, and LangChain4j generates an implementation that builds the prompt, calls the model, manages chat memory, invokes tools, retrieves context and maps the answer back to your return type.

It supports many model providers, embedding stores and document loaders, plus building blocks for RAG pipelines, agents and guardrails. Choosing between it and Spring AI is mostly about style and ecosystem: both are capable.

**Words you'll meet below**

- **AI Service**: an interface implemented by LangChain4j at runtime.
- **`@SystemMessage` / `@UserMessage`**: prompt annotations on AI Service methods.
- **`@V`**: binds a method parameter to a template variable.
- **`ChatModel` / `StreamingChatModel`**: model abstractions.
- **`ChatMemory`**: conversation memory implementations (message window, token window).
- **`EmbeddingStore` / `ContentRetriever`**: vector storage / retrieval for RAG.
- **`@Tool`**: methods exposed to the model.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** LangChain4j started in 2023 as a Java take on LangChain and reached 1.0 in 2025. Quarkus builds its LLM extension on it; Spring Boot starters exist too. Many concepts map one-to-one with Spring AI.

**In this track.** It's the alternative to [Spring AI]({{ site.baseurl }}/ai/spring-ai/) for [structured output]({{ site.baseurl }}/ai/structured-output/), [tool calling]({{ site.baseurl }}/ai/tool-calling/), [chat memory]({{ site.baseurl }}/ai/chat-memory/) and [RAG]({{ site.baseurl }}/ai/rag/); [agents]({{ site.baseurl }}/ai/agents/) build on AI Services with tools.

**Where it shows up.** Quarkus and plain Java services, Spring services that prefer the declarative style, and teams sharing code across frameworks.

</details>

## The idea

- **Define the interface first** around your use case; let return types (records, enums, lists) drive structured output.
- **Configure models with builders** or via the framework integration.
- **Memory per user or conversation** through `@MemoryId` and a `ChatMemoryProvider`.
- **Tools as plain Java methods** with `@Tool` descriptions.
- **RAG via a `ContentRetriever`** wired into the AI Service.

## In code

{% raw %}
```java
enum Sentiment { POSITIVE, NEUTRAL, NEGATIVE }
record TicketTriage(Sentiment sentiment, String category, boolean needsHuman) {}

interface SupportAssistant {
    @SystemMessage("You triage customer emails for Acme Tea. Categories: shipping, returns, billing, product, other.")
    @UserMessage("Triage this email:\n{{email}}")
    TicketTriage triage(@V("email") String email);

    @SystemMessage("You are Acme Tea's support assistant. Be brief and polite.")
    String chat(@MemoryId String conversationId, @UserMessage String message);
}

ChatModel model = AnthropicChatModel.builder()
    .apiKey(System.getenv("ANTHROPIC_API_KEY"))
    .modelName("claude-haiku-5-5")          // small, fast model for triage and chat
    .temperature(0.0)
    .build();

SupportAssistant assistant = AiServices.builder(SupportAssistant.class)
    .chatModel(model)
    .chatMemoryProvider(id -> MessageWindowChatMemory.withMaxMessages(20))
    .tools(new OrderTools(orderService))
    .build();

TicketTriage t = assistant.triage("My parcel has been stuck for 9 days and nobody answers!");
// TicketTriage[sentiment=NEGATIVE, category=shipping, needsHuman=true]
```
{% endraw %}

## Pitfalls & production gotchas

- **Too much magic**: debug by logging the actual prompts and responses.
- **Shared memory across users** if memory ids aren't set correctly.
- **Large interfaces** mixing unrelated tasks with different models and prompts.
- **Version churn**: pin versions and read migration notes (APIs were renamed around 1.0).

## Interview angle

> **What is an AI Service in LangChain4j?** An interface whose implementation is generated at runtime to build prompts, call the model, manage memory and tools, and map responses to return types.
>
> **Spring AI or LangChain4j?** Both are capable; Spring AI fits Spring conventions with ChatClient and advisors; LangChain4j offers declarative AI Services and works across frameworks.
>
> **How does LangChain4j keep separate conversations?** With `@MemoryId` and a memory provider that creates a chat memory per id.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: ai
n: 3
slug: spring-ai
title: "Spring AI"
gist: "Spring's portable API for chat, embeddings, vector stores, tools and RAG, with Boot auto-configuration for many model providers."
layers: [service]
permalink: /ai/spring-ai/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**Spring AI** brings LLMs into Spring applications the Spring way: a portable API over many providers (Anthropic, OpenAI, Azure OpenAI, Amazon Bedrock, Google Vertex AI, Mistral, Ollama and more), Boot starters with auto-configuration, and familiar patterns like templates and advisors.

The centre is the **`ChatClient`**: a fluent API to build a prompt (system and user messages, parameters), call the model, and get back text, a typed Java object, or a stream. **Advisors** wrap calls with cross-cutting behaviour such as chat memory, RAG retrieval and logging. Around it sit `EmbeddingModel`, `VectorStore` implementations, tool calling with `@Tool`, and observability through Micrometer.

**Words you'll meet below**

- **`ChatClient`**: fluent API for prompts and responses.
- **`ChatModel`**: the lower-level provider-specific model interface.
- **Advisor**: an interceptor around chat calls (memory, RAG, logging, guardrails).
- **`PromptTemplate`**: a template with placeholders filled at runtime.
- **`EmbeddingModel` / `VectorStore`**: vectors from text / storage and similarity search.
- **`@Tool`**: marks methods the model may call.
- **Starter**: a Boot dependency auto-configuring a provider, such as `spring-ai-starter-model-anthropic`.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Spring AI reached 1.0 in 2025, inspired by Python's LangChain and LlamaIndex but designed around Spring conventions. It integrates with Micrometer observations for tokens and latency, and supports the Model Context Protocol (MCP) for tools.

**In this track.** Spring AI implements [structured output]({{ site.baseurl }}/ai/structured-output/), [chat memory]({{ site.baseurl }}/ai/chat-memory/), [streaming]({{ site.baseurl }}/ai/streaming/), [tool calling]({{ site.baseurl }}/ai/tool-calling/), [embeddings]({{ site.baseurl }}/ai/embeddings/), [vector stores]({{ site.baseurl }}/ai/vector-stores/) and [RAG]({{ site.baseurl }}/ai/rag/). The alternative library is [LangChain4j]({{ site.baseurl }}/ai/langchain4j/). It builds on Spring Boot's [auto-configuration]({{ site.baseurl }}/boot/auto-configuration/).

**Where it shows up.** Spring Boot services adding chat, summarisation, extraction or search features, and internal assistants over company data.

</details>

## The idea

- **One `ChatClient` bean per use case** with its default system prompt and advisors.
- **Externalise the provider and model** in configuration; switching providers is mostly a dependency and property change.
- **Typed results** with `.entity(MyRecord.class)`.
- **Advisors** for memory and RAG instead of hand-building prompts everywhere.
- **Observability on**: Spring AI emits observations with token usage and latency.
- **Keep business logic outside prompts**; the model proposes, your code decides.

## In code

```properties
spring.ai.anthropic.api-key=${ANTHROPIC_API_KEY}
spring.ai.anthropic.chat.options.model=claude-sonnet-5-5
spring.ai.anthropic.chat.options.max-tokens=800
spring.ai.anthropic.chat.options.temperature=0.2
```

```java
@Configuration
class SupportAiConfig {
    @Bean
    ChatClient supportClient(ChatClient.Builder builder) {
        return builder
            .defaultSystem("""
                You are Acme Tea's support assistant. Answer in at most 4 sentences.
                If the answer is not in the provided policy text, say you don't know and offer a human.""")
            .build();
    }
}

@Service
class SupportService {
    private final ChatClient chat;
    SupportService(ChatClient supportClient) { this.chat = supportClient; }

    String answer(String question, String policyText) {
        return chat.prompt()
            .user(u -> u.text("Policy:\n{policy}\n\nQuestion: {question}")
                        .param("policy", policyText)
                        .param("question", question))
            .call()
            .content();
    }
}
```

## Pitfalls & production gotchas

- **API keys in properties files** committed to Git; use secrets management.
- **No timeouts or retries** configured for model calls (they can take many seconds).
- **Unbounded prompts** built by string concatenation of user input and documents.
- **Provider-specific options** sprinkled through code, defeating portability.
- **Not checking finish reasons** (output cut off by the token limit).

## Interview angle

> **What does Spring AI provide?** A portable Spring API for chat, embeddings, vector stores, tools and RAG over many providers, with Boot auto-configuration and observability.
>
> **What is an advisor in Spring AI?** An interceptor around chat calls that adds behaviour such as memory, retrieval augmentation or logging.
>
> **How do you get typed output?** Use `.entity(Class)` (or a parameterised type), which adds format instructions and converts the response.

## My notes

<p class="empty">Nothing here yet.</p>

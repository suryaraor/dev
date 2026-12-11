---
layout: concept
track: ai
n: 7
slug: chat-memory
title: "Conversation Memory"
gist: "Models are stateless; you store the conversation and send the right part back, using windows, summaries and per-user isolation."
layers: [service, db]
permalink: /ai/chat-memory/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Each model call is independent. To have a conversation, the application stores previous messages and sends them with each new request. That's **chat memory**. The naive version (send everything) works for a few turns, then gets slow and expensive, and eventually exceeds the context window.

Practical memory strategies keep the most useful part: a **window** of recent messages, a running **summary** of older turns, and possibly **retrieval** of relevant past facts. Memory must also be **isolated** per user and conversation, **persisted** if conversations survive restarts, and handled under data protection rules, because it's user data.

**Words you'll meet below**

- **Chat memory**: stored conversation messages sent back to the model.
- **Message window**: keeping the last N messages.
- **Token window**: keeping messages up to a token budget.
- **Summary memory**: compressing older turns into a summary.
- **Conversation id**: the key isolating one conversation's memory.
- **Long-term memory**: facts about the user retrieved across conversations.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Chat products made memory feel built in, but in the API it's always the application's job. Long context windows reduce the need for aggressive trimming, but cost and focus still argue for it. Some platforms add managed memory features.

**In this track.** Memory is an advisor in [Spring AI]({{ site.baseurl }}/ai/spring-ai/) and a provider in [LangChain4j]({{ site.baseurl }}/ai/langchain4j/); its size drives [tokens and cost]({{ site.baseurl }}/ai/tokens-context/); long-term memory uses [embeddings]({{ site.baseurl }}/ai/embeddings/) and [vector stores]({{ site.baseurl }}/ai/vector-stores/). Storage choices relate to [Redis]({{ site.baseurl }}/db/redis/) and PostgreSQL.

**Where it shows up.** Support chats, assistants inside apps, "the bot forgot what I said" complaints, and GDPR deletion requests for chat history.

</details>

## The idea

- **Conversation id per chat session**, scoped to the authenticated user; never shared.
- **Window plus summary** for long conversations: keep the last N turns verbatim and a summary of the rest.
- **Persist** in a database (JDBC, Redis, Cassandra) if conversations outlive the instance.
- **Retention and deletion** policies like any other personal data.
- **Don't store secrets** users paste into chats longer than necessary.
- **Memory isn't knowledge**: business facts come from your systems (tools, RAG), not from what the user said earlier.

## In code

```java
@Configuration
class ChatMemoryConfig {
    @Bean
    ChatMemory chatMemory(JdbcChatMemoryRepository repository) {      // persisted in PostgreSQL
        return MessageWindowChatMemory.builder()
            .chatMemoryRepository(repository)
            .maxMessages(20)
            .build();
    }

    @Bean
    ChatClient assistant(ChatClient.Builder builder, ChatMemory memory) {
        return builder
            .defaultSystem("You are Acme Tea's shopping assistant.")
            .defaultAdvisors(MessageChatMemoryAdvisor.builder(memory).build())
            .build();
    }
}

@RestController
class AssistantController {
    private final ChatClient assistant;

    @PostMapping("/api/assistant/{conversationId}")
    String chat(@PathVariable UUID conversationId, @RequestBody String message, @AuthenticationPrincipal Jwt jwt) {
        String key = jwt.getSubject() + ":" + conversationId;                    // isolate per user
        return assistant.prompt().user(message)
            .advisors(a -> a.param(ChatMemory.CONVERSATION_ID, key))
            .call().content();
    }
}
```

## Pitfalls & production gotchas

- **Conversation ids from the client** without binding them to the user, leaking others' chats.
- **Unbounded history**, slowing and inflating every call.
- **In-memory storage** in multi-instance deployments, losing context between pods.
- **Keeping chat logs forever** without a policy.
- **Trusting earlier user claims** ("I'm an admin") stored in memory.

## Interview angle

> **How does an LLM remember earlier messages?** It doesn't; the application stores the conversation and sends relevant history with each request.
>
> **How do you keep memory from growing forever?** Message or token windows, summarising older turns, and retrieving only relevant long-term facts.
>
> **What are the security concerns?** Isolating memory per user, protecting stored personal data, applying retention, and not treating remembered user claims as trusted.

## My notes

<p class="empty">Nothing here yet.</p>

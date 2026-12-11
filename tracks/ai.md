---
layout: track
slug: ai
title: "AI for Java Developers"
permalink: /ai/
---

## Why this track

LLM features are now ordinary backend work: a Spring service calls a model, gives it the right context and tools, validates what comes back, and ships it behind the same security, testing and observability as everything else. This track is written for Java developers, not data scientists. It explains just enough about how models work to avoid the classic mistakes, then covers Spring AI and LangChain4j, prompts and structured output, tool calling and MCP, embeddings and RAG, agents, and the disciplines that make it production-grade: evals, security, observability and choosing models. The MSDS notes go deeper into the model internals where you want them.

### At a glance

| | |
|---|---|
| Stack | Spring AI, LangChain4j, Claude and other hosted models, Ollama, pgvector, MCP |
| Prerequisites | [Spring Boot](../boot/) and [Security](../sec/); [Databases](../db/) for the vector store pages |
| The one-sentence summary | The model proposes and your code decides: ground it with your data, scope its tools to the user, and measure it with evals |

### Track map

**1 · Foundations**: [How LLMs work](llm-basics/) · [Tokens, context & cost](tokens-context/) · [Spring AI](spring-ai/) · [LangChain4j](langchain4j/) · [Prompt engineering](prompt-engineering/)

**2 · Building features**: [Structured output](structured-output/) · [Conversation memory](chat-memory/) · [Streaming](streaming/) · [Tool calling](tool-calling/) · [MCP](mcp/)

**3 · Your data**: [Embeddings](embeddings/) · [Vector stores & pgvector](vector-stores/) · [RAG](rag/) · [Ingestion & chunking](chunking-ingestion/) · [Better retrieval](advanced-rag/)

**4 · Production**: [Agents & workflows](agents/) · [Evals](evals/) · [LLM security](llm-security/) · [Observability](llm-observability/) · [Choosing models](local-models/)

## My notes

<p class="empty">Nothing here yet.</p>

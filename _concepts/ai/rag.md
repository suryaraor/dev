---
layout: concept
track: ai
n: 13
slug: rag
title: "Retrieval-Augmented Generation (RAG)"
gist: "Retrieve relevant passages from your own data and put them in the prompt, so the model answers from current, private, citable sources."
layers: [service, repository]
permalink: /ai/rag/
---

<div class="intro" markdown="1">

**New to this? Start here.**

The model doesn't know your return policy, your internal runbooks, or yesterday's price changes. Fine-tuning it on them is expensive, slow to update and still doesn't guarantee accurate recall. **Retrieval-augmented generation** takes a simpler route: at question time, **retrieve** the most relevant passages from your documents, **augment** the prompt with them, and let the model **generate** an answer grounded in that text, ideally with citations.

RAG is the most common pattern for enterprise LLM applications. The model provides language understanding; your retrieval provides the facts. Most quality problems in RAG are retrieval problems: the right passage wasn't found, or was buried among irrelevant ones.

**Words you'll meet below**

- **Retrieval**: finding relevant passages for a query.
- **Augmentation**: inserting them into the prompt.
- **Grounding**: answering only from provided sources.
- **Citation**: pointing to the source passages used.
- **Top-k**: how many passages are retrieved.
- **Similarity threshold**: minimum relevance to include a passage.
- **Faithfulness**: whether the answer is supported by the retrieved text.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** RAG was named in a 2020 research paper and became the default way to connect LLMs to private knowledge. The MSDS notes cover [RAG tools](https://suryarao.in/msds/adl/rag-tools/) and [question answering](https://suryarao.in/msds/nlp/question-answering/). Long-context models reduce but don't remove the need for retrieval: cost, freshness and focus still favour it.

**In this track.** RAG combines [embeddings]({{ site.baseurl }}/ai/embeddings/), [vector stores]({{ site.baseurl }}/ai/vector-stores/) and [ingestion]({{ site.baseurl }}/ai/chunking-ingestion/); [advanced RAG]({{ site.baseurl }}/ai/advanced-rag/) improves retrieval; [evals]({{ site.baseurl }}/ai/evals/) measure it; [LLM security]({{ site.baseurl }}/ai/llm-security/) covers injected instructions in documents.

**Where it shows up.** Help-centre assistants, internal knowledge bots, policy Q&A, developer documentation search, and contract or report analysis.

</details>

## The idea

1. **Ingest** (offline): load documents, split into chunks, embed, store with metadata.
2. **Retrieve** (per question): embed the question, find top-k chunks with filters (tenant, permissions).
3. **Augment**: put the chunks in the prompt with clear delimiters and source ids.
4. **Generate**: instruct the model to answer only from the sources, cite them, and say when it doesn't know.
5. **Evaluate**: retrieval quality and answer faithfulness on a test set.

## In code

```java
@Configuration
class PolicyAssistantConfig {
    @Bean
    ChatClient policyAssistant(ChatClient.Builder builder, VectorStore store) {
        return builder
            .defaultSystem("""
                Answer questions about Acme Tea policies using only the provided context.
                Cite the source titles in square brackets. If the context does not contain the answer,
                say "I don't know" and suggest contacting support.""")
            .defaultAdvisors(QuestionAnswerAdvisor.builder(store)
                .searchRequest(SearchRequest.builder().topK(4).similarityThreshold(0.6).build())
                .build())
            .build();
    }
}

String answer = policyAssistant.prompt()
    .user("Can I return an opened tin of oolong after 20 days?")
    .advisors(a -> a.param(QuestionAnswerAdvisor.FILTER_EXPRESSION, "tenant == 'acme-us'"))
    .call()
    .content();
// "Yes. Opened tea can be returned within 30 days for store credit [Returns policy, section 2]."
```

## Pitfalls & production gotchas

- **Retrieval misses** blamed on the model; inspect what was retrieved first.
- **Too many chunks**, diluting relevant context and raising cost.
- **No "I don't know" path**, so the model improvises.
- **Missing permission filters**, leaking restricted documents.
- **Stale indexes** answering from old policy versions.
- **Untrusted documents** containing instructions the model follows.

## Interview angle

> **What is RAG?** Retrieving relevant passages from your data at query time and including them in the prompt so the model answers grounded in those sources.
>
> **RAG vs fine-tuning?** RAG supplies current, citable knowledge without retraining; fine-tuning changes behaviour or style and is poor at reliably adding facts.
>
> **How do you debug a bad RAG answer?** Check the retrieved chunks first (missing, irrelevant, stale), then the prompt and grounding instructions, then the model.

## My notes

<p class="empty">Nothing here yet.</p>

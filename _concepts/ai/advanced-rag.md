---
layout: concept
track: ai
n: 15
slug: advanced-rag
title: "Better Retrieval: Hybrid Search, Reranking & Query Rewriting"
gist: "Combine keyword and vector search, rerank candidates with a cross-encoder, and rewrite vague questions before retrieving."
layers: [service, repository]
permalink: /ai/advanced-rag/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Basic RAG (embed the question, take the top 5 chunks) gets you surprisingly far, and then stalls. Questions with product codes miss because embeddings blur identifiers. Follow-up questions ("and what about opened ones?") retrieve nothing useful without the conversation's context. The right chunk is at position 14, outside the top 5.

Three techniques fix most of this. **Hybrid search** runs keyword (BM25) and vector search and merges results. **Reranking** retrieves more candidates (say 30), then scores each against the question with a more precise model and keeps the best 5. **Query rewriting** turns follow-ups and vague questions into standalone, specific search queries, sometimes several of them.

**Words you'll meet below**

- **BM25**: a classic keyword relevance ranking.
- **Hybrid search**: combining keyword and vector results.
- **Reciprocal rank fusion (RRF)**: a simple way to merge ranked lists.
- **Reranker / cross-encoder**: a model scoring query-passage pairs precisely.
- **Query rewriting / expansion**: reformulating the question for retrieval.
- **Multi-query retrieval**: retrieving with several query variants.
- **Recall@k / MRR**: retrieval quality metrics.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Search engineering knew these lessons long before LLMs; RAG rediscovered them. Spring AI's modular RAG components (query transformers, document retrievers, joiners) and LangChain4j's retrieval augmentor make them pluggable.

**In this track.** Improves on [RAG]({{ site.baseurl }}/ai/rag/) over [vector stores]({{ site.baseurl }}/ai/vector-stores/) and good [chunks]({{ site.baseurl }}/ai/chunking-ingestion/); measured with [evals]({{ site.baseurl }}/ai/evals/). Full-text search in PostgreSQL relates to [PostgreSQL features]({{ site.baseurl }}/db/postgres-features/).

**Where it shows up.** RAG systems that "almost work", search over technical docs with codes and versions, and chat assistants with follow-up questions.

</details>

## The idea

- **Measure first**: build a set of questions with known relevant chunks; track recall@k.
- **Hybrid** when content has identifiers, names or jargon.
- **Retrieve wide, rerank narrow**: 20–50 candidates, rerank, keep 3–6.
- **Rewrite follow-ups** using chat history into standalone queries.
- **Metadata filters** from the question (product, version) when they can be extracted reliably.
- **Each step adds latency and cost**; add them where evaluation shows gains.

## In code

```java
// Spring AI modular RAG: rewrite the query, retrieve, then answer
var rag = RetrievalAugmentationAdvisor.builder()
    .queryTransformers(
        CompressionQueryTransformer.builder().chatClientBuilder(smallModelBuilder).build(),   // follow-up -> standalone
        RewriteQueryTransformer.builder().chatClientBuilder(smallModelBuilder).build())       // vague -> specific
    .documentRetriever(VectorStoreDocumentRetriever.builder()
        .vectorStore(store).topK(30).similarityThreshold(0.4).build())
    .build();
```

```sql
-- hybrid search in PostgreSQL with reciprocal rank fusion (pgvector + full-text)
WITH semantic AS (
  SELECT id, row_number() OVER (ORDER BY embedding <=> $1) AS r
  FROM chunks WHERE tenant = $3 ORDER BY embedding <=> $1 LIMIT 30),
keyword AS (
  SELECT id, row_number() OVER (ORDER BY ts_rank_cd(tsv, q) DESC) AS r
  FROM chunks, plainto_tsquery('english', $2) q
  WHERE tenant = $3 AND tsv @@ q ORDER BY ts_rank_cd(tsv, q) DESC LIMIT 30)
SELECT id, sum(1.0 / (60 + r)) AS score
FROM (SELECT * FROM semantic UNION ALL SELECT * FROM keyword) s
GROUP BY id ORDER BY score DESC LIMIT 20;      -- then rerank these 20 and keep the top 5
```

## Pitfalls & production gotchas

- **Adding techniques without measuring**, increasing latency for no gain.
- **Query rewriting that drifts** from the user's intent.
- **Reranking too few candidates** to matter.
- **Keyword search without language-appropriate analysis** (stemming, stop words).

## Interview angle

> **What is hybrid search and why use it?** Combining keyword and vector search; keywords catch exact terms and identifiers, vectors catch meaning.
>
> **What does a reranker do?** It scores each candidate passage against the query with a more precise model, reordering a wide candidate set.
>
> **How do you handle follow-up questions in RAG?** Rewrite them into standalone queries using the conversation history before retrieval.

## My notes

<p class="empty">Nothing here yet.</p>

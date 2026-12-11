---
layout: concept
track: ai
n: 11
slug: embeddings
title: "Embeddings & Semantic Similarity"
gist: "Turn text into vectors so that similar meanings are close together, enabling semantic search, clustering, deduplication and RAG retrieval."
layers: [service]
permalink: /ai/embeddings/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Keyword search finds documents containing the words you typed. Search "cancel my order" and it misses the help article titled "How to stop a purchase before dispatch". **Embeddings** fix that: an embedding model turns a piece of text into a vector of numbers (often 768 to 3,072 dimensions) such that texts with similar meaning land close together in that space.

Compare a question's vector with document vectors using **cosine similarity**, and you find relevant content regardless of exact wording. That's the foundation of semantic search and of retrieval in RAG, and it's also useful for clustering tickets, finding duplicates and recommending similar products.

**Words you'll meet below**

- **Embedding**: a dense vector representing the meaning of text (or images).
- **Embedding model**: a model producing embeddings (separate from chat models).
- **Cosine similarity**: similarity of vectors by angle, from -1 to 1.
- **Dimensions**: the length of the vector.
- **Semantic search**: retrieval by meaning rather than keywords.
- **Hybrid search**: combining keyword (BM25) and vector search.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Embeddings evolved from [word2vec](https://suryarao.in/msds/nlp/word2vec/) word vectors to sentence and document embeddings from transformer encoders like [BERT](https://suryarao.in/msds/nlp/bert/) and dedicated embedding models. Embeddings can carry biases from training data ([embedding bias](https://suryarao.in/msds/nlp/embedding-bias/)).

**In this track.** Embeddings are stored and searched in [vector stores]({{ site.baseurl }}/ai/vector-stores/), produced during [ingestion and chunking]({{ site.baseurl }}/ai/chunking-ingestion/), and power [RAG]({{ site.baseurl }}/ai/rag/) and [advanced retrieval]({{ site.baseurl }}/ai/advanced-rag/).

**Where it shows up.** Help-centre search, "similar tickets" features, product recommendations, deduplication of records, and RAG pipelines.

</details>

## The idea

- **Use the same embedding model** for documents and queries; vectors from different models aren't comparable.
- **Changing the model means re-embedding** everything; record the model name and version with each vector.
- **Normalise and use cosine similarity** (or dot product on normalised vectors).
- **Embed meaningful units** (a paragraph or section), not whole books or single words.
- **Batch embedding calls** during ingestion; cache query embeddings for repeated queries.
- **Consider multilingual models** if users and content differ in language.
- **Hybrid search** for exact terms (product codes, error numbers) that embeddings handle poorly.

## In code

```java
@Service
class SimilarTickets {
    private final EmbeddingModel embeddings;

    double similarity(String a, String b) {
        float[] va = embeddings.embed(a);
        float[] vb = embeddings.embed(b);
        double dot = 0, na = 0, nb = 0;
        for (int i = 0; i < va.length; i++) { dot += va[i] * vb[i]; na += va[i] * va[i]; nb += vb[i] * vb[i]; }
        return dot / (Math.sqrt(na) * Math.sqrt(nb));
    }
}
```

```text
cosine("cancel my order", "How to stop a purchase before dispatch")   = 0.82   related
cosine("cancel my order", "Oolong brewing temperature guide")         = 0.11   unrelated
cosine("error E-4031", "error E-4013")                                = 0.93   looks similar, means different things -> hybrid search
```

## Pitfalls & production gotchas

- **Mixing embedding models** or versions in one index.
- **Embedding huge documents** into one vector, diluting meaning.
- **Expecting embeddings to match identifiers** and codes reliably.
- **No re-embedding plan** when switching models.
- **Ignoring language mismatch** between queries and content.

## Interview angle

> **What is an embedding?** A dense vector representation of text where semantically similar texts are close together.
>
> **Why can't you mix embedding models?** Each model defines its own vector space; similarities across models are meaningless.
>
> **When is keyword search better than embeddings?** For exact identifiers, codes and rare terms; hybrid search combines both.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: ai
n: 12
slug: vector-stores
title: "Vector Stores & pgvector"
gist: "Store embeddings with metadata and search them by similarity with approximate nearest-neighbour indexes, often right inside PostgreSQL."
layers: [repository, db]
permalink: /ai/vector-stores/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Once you have embeddings for a hundred thousand document chunks, you need to find the closest ones to a query vector quickly and filter by metadata ("only English articles for product line X that this tenant may see"). That's a **vector store**.

Options range from dedicated vector databases (Pinecone, Weaviate, Qdrant, Milvus) to vector support in databases you already run: **pgvector** for PostgreSQL, Elasticsearch/OpenSearch, Redis, MongoDB Atlas, and more. For many Java teams, pgvector is the pragmatic choice: one database, transactions, joins, backups and access control you already know. **Approximate nearest neighbour** (ANN) indexes like **HNSW** make searches fast at scale with a small accuracy trade-off.

**Words you'll meet below**

- **Vector store**: storage with similarity search over embeddings.
- **pgvector**: PostgreSQL extension adding a `vector` type and indexes.
- **ANN (approximate nearest neighbour)**: fast, slightly inexact similarity search.
- **HNSW / IVFFlat**: graph-based / clustering-based ANN index types.
- **Top-k**: the number of nearest results returned.
- **Metadata filtering**: restricting results by attributes.
- **Recall**: the share of true nearest neighbours an ANN search finds.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Dedicated vector databases boomed with RAG in 2023; mainstream databases quickly added vector types, and pgvector became popular for keeping vectors next to relational data. Spring AI and LangChain4j support many stores behind a common interface.

**In this track.** Stores hold [embeddings]({{ site.baseurl }}/ai/embeddings/) from [ingestion]({{ site.baseurl }}/ai/chunking-ingestion/) and serve [RAG]({{ site.baseurl }}/ai/rag/) and [hybrid retrieval]({{ site.baseurl }}/ai/advanced-rag/). Index internals connect to the DB track's [index types]({{ site.baseurl }}/db/index-types/) and [PostgreSQL features]({{ site.baseurl }}/db/postgres-features/).

**Where it shows up.** `vector_store` tables, HNSW index tuning, tenant filters on retrieval, and "do we need a separate vector database?" decisions.

</details>

## The idea

- **Start with what you run**: pgvector if you're on PostgreSQL, unless scale or features demand a dedicated store.
- **Store metadata** (source, tenant, language, access group, updated date, embedding model) with every vector.
- **Filter for authorization at query time**: users must only retrieve chunks they may see.
- **HNSW index** with the right distance operator; tune `ef_search` for recall vs speed.
- **Keep vectors in sync** with source documents (updates, deletions).
- **Measure retrieval quality** (recall at k) on a test set, not just latency.

## In code

```properties
spring.ai.vectorstore.pgvector.initialize-schema=true
spring.ai.vectorstore.pgvector.index-type=HNSW
spring.ai.vectorstore.pgvector.distance-type=COSINE_DISTANCE
spring.ai.vectorstore.pgvector.dimensions=1024
```

```java
@Service
class KnowledgeBase {
    private final VectorStore store;

    void add(String text, String source, String tenant) {
        store.add(List.of(new Document(text, Map.of("source", source, "tenant", tenant, "lang", "en"))));
    }

    List<Document> search(String query, String tenant) {
        return store.similaritySearch(SearchRequest.builder()
            .query(query)
            .topK(5)
            .similarityThreshold(0.55)
            .filterExpression("tenant == '" + tenant + "' && lang == 'en'")   // tenant from the auth context, not user input
            .build());
    }
}
```

```sql
-- what it looks like underneath (pgvector)
CREATE EXTENSION IF NOT EXISTS vector;
CREATE INDEX ON vector_store USING hnsw (embedding vector_cosine_ops);
SET hnsw.ef_search = 80;          -- higher = better recall, slower
SELECT content, 1 - (embedding <=> $1) AS similarity
FROM vector_store
WHERE metadata->>'tenant' = 'acme-eu'
ORDER BY embedding <=> $1
LIMIT 5;
```

## Pitfalls & production gotchas

- **No authorization filter**, so RAG leaks other tenants' or departments' documents.
- **Filter values built from user input** without validation (filter injection).
- **Stale vectors** after documents are edited or deleted.
- **Dimension mismatch** after changing embedding models.
- **Filters that defeat the ANN index**, returning too few results; test filtered recall.

## Interview angle

> **What does a vector store do?** Stores embeddings with metadata and returns the nearest vectors to a query, usually with approximate indexes and metadata filters.
>
> **Why might you choose pgvector?** It keeps vectors alongside relational data in a database you already operate, with transactions, joins, backups and access control.
>
> **What is HNSW?** A graph-based approximate nearest-neighbour index offering fast, high-recall similarity search.

## My notes

<p class="empty">Nothing here yet.</p>

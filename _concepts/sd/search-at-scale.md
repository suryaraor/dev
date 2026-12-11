---
layout: concept
track: sd
n: 12
slug: search-at-scale
title: "Search at Scale"
gist: "Keep the database as the source of truth and maintain a search index (Elasticsearch/OpenSearch) asynchronously for full-text, facets and relevance."
layers: [service, db]
permalink: /sd/search-at-scale/
---

<div class="intro" markdown="1">

**New to this? Start here.**

`WHERE name ILIKE '%oolong%'` works for a thousand products and falls apart for ten million: it can't use normal indexes, has no relevance ranking, no typo tolerance, no synonyms, no facets ("brand: X (42)"). PostgreSQL's full-text search goes a good distance; beyond that, teams add a **search engine** like Elasticsearch or OpenSearch.

The standard architecture keeps the **database as the source of truth** and maintains a **search index** as a derived, denormalised read model, updated asynchronously from change events. Search queries go to the index; anything that must be authoritative (price at checkout, stock) is confirmed against the database.

**Words you'll meet below**

- **Inverted index**: maps terms to documents containing them.
- **Analyser**: tokenising, lowercasing, stemming text for indexing and queries.
- **Relevance scoring**: ranking results (BM25 plus boosts).
- **Facets / aggregations**: counts by category, brand, price range.
- **Reindexing**: rebuilding an index, often into a new one behind an alias.
- **Index alias**: a stable name pointing to the current physical index.
- **Change data capture**: streaming database changes into the index.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Lucene underpins Elasticsearch, OpenSearch and Solr. Vector search has been added to these engines, enabling hybrid lexical and semantic search; managed services reduce operations.

**In this track.** Search is a specialised [read model]({{ site.baseurl }}/sd/read-scaling/), fed by [queues and events]({{ site.baseurl }}/sd/async-queues/), and pairs with [CDN caching]({{ site.baseurl }}/sd/cdn-edge/) for popular queries. See [PostgreSQL features]({{ site.baseurl }}/db/postgres-features/) for built-in full-text search, [Kafka Connect]({{ site.baseurl }}/kafka/kafka-connect/) for CDC, and semantic search in the AI track ([advanced RAG]({{ site.baseurl }}/ai/advanced-rag/)).

**Where it shows up.** Product search, admin back-office search, log search, autocomplete, and "search shows an item that's out of stock".

</details>

## The idea

- **Start with PostgreSQL full-text** (and trigram indexes for fuzzy matching) when data and needs are modest.
- **Move to a search engine** for relevance tuning, facets at scale, typo tolerance, autocomplete and high query volume.
- **Index asynchronously** from outbox events or CDC; accept seconds of lag.
- **Denormalise documents** for search (product with brand name, category path, price, availability).
- **Reindex via aliases**: build a new index, switch the alias, delete the old one.
- **Confirm critical data** (price, stock) from the source at checkout.

## In code

```json
PUT /products-v7
{
  "mappings": {
    "properties": {
      "name":        { "type": "text", "analyzer": "english", "fields": { "raw": { "type": "keyword" } } },
      "brand":       { "type": "keyword" },
      "categoryPath":{ "type": "keyword" },
      "price":       { "type": "scaled_float", "scaling_factor": 100 },
      "inStock":     { "type": "boolean" }
    }
  }
}
POST /_aliases
{ "actions": [ { "remove": { "index": "products-v6", "alias": "products" } },
               { "add":    { "index": "products-v7", "alias": "products" } } ] }
```

```java
@KafkaListener(topics = "catalog.product-changed", groupId = "search-indexer")
void index(ProductChanged e) {
    ProductDoc doc = catalogQueries.searchDocument(e.sku());          // build denormalised doc from the source
    if (doc == null) search.delete("products", e.sku());
    else search.index(i -> i.index("products").id(e.sku()).document(doc));   // idempotent upsert by id
}
```

## Pitfalls & production gotchas

- **Treating the search index as the source of truth**.
- **Dual writes** to database and index from the request path.
- **Reindexing in place**, causing downtime or mixed mappings.
- **Mapping explosions** from indexing arbitrary JSON fields.
- **Deep pagination** with `from` and `size`; use search-after.

## Interview angle

> **Why not search with SQL `LIKE`?** It can't use regular indexes for leading wildcards and offers no relevance ranking, stemming, typo tolerance or facets.
>
> **How do you keep a search index in sync with the database?** Asynchronously from change events (outbox or CDC), with idempotent upserts and periodic full reindexing.
>
> **How do you change index mappings without downtime?** Build a new index, backfill it, then switch an alias atomically.

## My notes

<p class="empty">Nothing here yet.</p>

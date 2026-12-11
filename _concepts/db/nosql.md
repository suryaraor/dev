---
layout: concept
track: db
n: 19
slug: nosql
title: "NoSQL: Document, Key-Value, Wide-Column, Graph & Search"
gist: "Different data models for different access patterns; choose them for a specific need, and keep a relational database as the default."
layers: [db]
permalink: /db/nosql/
---

<div class="intro" markdown="1">

**New to this? Start here.**

"NoSQL" covers databases that don't use the relational table model: **document** stores like MongoDB, **key-value** stores like DynamoDB and Redis, **wide-column** stores like Cassandra, **graph** databases like Neo4j, and **search engines** like Elasticsearch or OpenSearch. Each is optimised for particular access patterns, often trading joins, flexible queries or strong consistency for scale, write throughput or a more natural data shape.

The useful question isn't "SQL or NoSQL?" but "what are my access patterns, and which model serves them best?". For most business applications, PostgreSQL remains the right default, with a specialised store added for a specific need.

**Words you'll meet below**

- **Document store**: JSON-like documents, related data embedded together.
- **Wide-column store**: rows partitioned by key, designed around queries, huge write throughput.
- **Graph database**: nodes and relationships, for deep traversals.
- **Search engine**: inverted indexes for full-text search, relevance and facets.
- **Eventual consistency**: replicas converge over time; reads may be stale.
- **Single-table design**: modelling all entities in one DynamoDB table around access patterns.
- **CAP theorem**: during a network partition, choose consistency or availability.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** NoSQL grew in the late 2000s from web-scale needs (Google's Bigtable, Amazon's Dynamo). Since then, relational databases added JSON, horizontal scaling (distributed SQL) and better replication, while many NoSQL stores added transactions and SQL-like query languages. The lines have blurred; the choice is about data model and operations.

**In this track.** Contrast with [normalization]({{ site.baseurl }}/db/normalization/) and [joins]({{ site.baseurl }}/db/sql-joins/); PostgreSQL's [JSONB and search]({{ site.baseurl }}/db/postgres-features/) cover many document and search needs; [Redis]({{ site.baseurl }}/db/redis/) is the most common key-value companion. Feeding search indexes from the database uses change data capture ([replication]({{ site.baseurl }}/db/replication/)).

**Where it shows up.** Product search with Elasticsearch or OpenSearch, high-volume event data in Cassandra or DynamoDB, recommendation graphs, catalogue documents in MongoDB, and Spring Data's modules for each.

</details>

## The idea

| Model | Good for | Trade-offs |
|---|---|---|
| Document (MongoDB) | Aggregates read and written together, variable shape | Cross-document joins and transactions are weaker or costlier |
| Key-value (DynamoDB, Redis) | Known-key lookups at huge scale, low latency | Queries must be designed up front around keys |
| Wide-column (Cassandra) | Massive write throughput, time series, multi-region | Model per query; no joins; tunable consistency |
| Graph (Neo4j) | Many-hop relationship queries | Less suited to bulk aggregation |
| Search (OpenSearch) | Full-text, relevance, facets, logs | Not a system of record; near-real-time indexing |

- **Model around access patterns** in NoSQL stores: list your queries first, then design keys and documents.
- **Keep one system of record** (often PostgreSQL) and feed derived stores (search, cache) from it via events or CDC.
- **Polyglot persistence** has an operational cost: backups, monitoring, skills and consistency between stores.

## In code

```java
// Spring Data MongoDB: an order aggregate stored as one document
@Document("orders")
record OrderDoc(@Id String id, String customerId, Instant createdAt, List<Line> lines, Address shipTo, String status) {
    record Line(String sku, int qty, BigDecimal unitPrice) { }
}
interface OrderDocs extends MongoRepository<OrderDoc, String> {
    List<OrderDoc> findByCustomerIdOrderByCreatedAtDesc(String customerId);
}
```

```text
DynamoDB single-table design around access patterns
PK               SK                     attributes
CUSTOMER#42      PROFILE                name, email
CUSTOMER#42      ORDER#2026-12-10#981   total, status        <- "orders for a customer, newest first"
ORDER#981        LINE#1                 sku, qty, price      <- "lines of an order"
```

## Pitfalls & production gotchas

- **Choosing NoSQL for "scale"** you don't have, then rebuilding joins and transactions in code.
- **Unmodelled access patterns**: a new query requires a full scan or a new table or index.
- **Search index as the source of truth**, then losing data on a reindex.
- **Dual writes** (database and search in the same request) drifting apart; use the outbox or CDC.
- **Ignoring consistency settings**, reading stale data from eventually consistent replicas.

## Interview angle

> **When would you choose a document database over PostgreSQL?** When data is naturally an aggregate read and written as a whole with variable structure, and cross-aggregate queries are rare; often PostgreSQL's JSONB is enough.
>
> **How do you keep a search index in sync with the database?** Treat the database as the source of truth and update the index from change events (outbox or CDC), tolerating slight delay.
>
> **What does the CAP theorem say?** During a network partition, a distributed system must choose between consistency and availability.

## My notes

<p class="empty">Nothing here yet.</p>

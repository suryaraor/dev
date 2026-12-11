---
layout: concept
track: db
n: 7
slug: index-types
title: "Beyond the Basic Index: Partial, Covering, GIN, GiST & BRIN"
gist: "PostgreSQL's specialised indexes for subsets of rows, index-only answers, JSON and arrays, full-text, geometry and huge append-only tables."
layers: [db]
permalink: /db/index-types/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A plain B-tree on a column is the workhorse, but PostgreSQL offers more precise tools. A **partial index** covers only the rows you query (just the `OPEN` orders, a tiny fraction of the table). A **covering index** includes extra columns so a query can be answered from the index alone. **GIN** indexes look inside JSON documents, arrays and full-text vectors. **BRIN** indexes summarise huge, naturally ordered tables in a few kilobytes.

Picking the right type often turns an index that's too big or useless into one that's small and exactly fits the query.

**Words you'll meet below**

- **Partial index**: an index with a `WHERE` clause, covering only matching rows.
- **Covering index**: an index with extra `INCLUDE` columns enabling index-only scans.
- **GIN**: generalised inverted index, for "contains" queries on JSONB, arrays, full-text and trigrams.
- **GiST / SP-GiST**: generalised search trees for ranges, geometry, nearest-neighbour.
- **BRIN**: block range index, storing min/max per block range; tiny, for correlated data like timestamps in append-only tables.
- **Trigram index** (`pg_trgm`): supports `LIKE '%term%'` and fuzzy matching.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** PostgreSQL's extensible index framework is one reason it can replace specialised systems for many use cases: full-text search, geospatial (PostGIS), JSON documents and vector search (pgvector's HNSW and IVFFlat indexes). Other databases have some equivalents, but PostgreSQL's range is unusual.

**In this track.** These extend [B-tree indexes]({{ site.baseurl }}/db/indexes/); their use is visible in [query plans]({{ site.baseurl }}/db/query-plans/). GIN supports [JSONB features]({{ site.baseurl }}/db/postgres-features/); BRIN pairs well with [partitioning]({{ site.baseurl }}/db/partitioning/). Vector indexes return in the AI track's [vector stores]({{ site.baseurl }}/ai/vector-stores/) page.

**Where it shows up.** Status-filtered work queues, search boxes, JSONB attribute filters, event and log tables with billions of rows, and soft-deleted rows excluded from uniqueness.

</details>

## The idea

| Need | Index |
|---|---|
| Queries only touch a small subset (`status = 'OPEN'`, `deleted_at is null`) | Partial B-tree |
| Avoid visiting the table for a few extra columns | B-tree with `INCLUDE` |
| Unique only among active rows | Partial unique index |
| JSONB containment (`@>`), array membership, full-text `@@` | GIN |
| `LIKE '%term%'`, fuzzy search | GIN with `gin_trgm_ops` |
| Ranges, overlap, exclusion constraints, geometry | GiST |
| Huge append-only table filtered by time | BRIN |

- Partial indexes are only used when the query's condition implies the index's condition; write queries to match.
- Index-only scans need an up-to-date visibility map (regular vacuuming).

## In code

```sql
-- work queue: only open jobs are ever queried
create index job_open_ix on job (priority, created_at) where status = 'OPEN';

-- uniqueness among non-deleted rows (soft delete)
create unique index customer_email_active_uk on customer (lower(email)) where deleted_at is null;

-- covering index: answer from the index alone
create index order_cust_cover_ix on purchase_order (customer_id) include (status, total);

-- JSONB attributes and containment
create index product_attrs_gin on product using gin (attributes jsonb_path_ops);
select * from product where attributes @> '{"colour": "green", "organic": true}';

-- substring search
create extension if not exists pg_trgm;
create index product_name_trgm on product using gin (name gin_trgm_ops);
select * from product where name ilike '%oolong%';

-- billions of events, queried by time
create index event_created_brin on event using brin (created_at);
```

## Pitfalls & production gotchas

- **Partial index not used** because the query's predicate doesn't match (a parameterised status the planner can't prove equals `'OPEN'`).
- **GIN write cost**: big GIN indexes slow inserts; `fastupdate` and `gin_pending_list_limit` trade write speed for read latency.
- **BRIN on unordered data** is useless; it relies on physical correlation with the column.
- **`jsonb_path_ops` vs default GIN ops**: smaller and faster for `@>`, but doesn't support key-existence operators.
- **Covering indexes bloat** if you `INCLUDE` too much.

## Interview angle

> **What is a partial index and when would you use one?** An index over only rows matching a condition; for queries that target a small subset, such as open jobs or non-deleted rows.
>
> **How would you index JSONB queries?** A GIN index (often `jsonb_path_ops` for containment) or B-tree expression indexes on specific extracted keys.
>
> **When is BRIN a good choice?** Very large tables where the indexed column correlates with physical order, like insertion timestamps in append-only logs.

## My notes

<p class="empty">Nothing here yet.</p>

---
layout: concept
track: db
n: 14
slug: postgres-features
title: "PostgreSQL Power Features: Upsert, JSONB, Arrays & More"
gist: "Features that replace application code and extra systems: ON CONFLICT, RETURNING, JSONB, arrays, generated columns, full-text search and LISTEN/NOTIFY."
layers: [repository, db]
permalink: /db/postgres-features/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Many teams use PostgreSQL as if it were a generic SQL store, then write application code or add infrastructure for things it already does well. **Upsert** (`INSERT ... ON CONFLICT`) does insert-or-update atomically. **`RETURNING`** gives back generated ids and changed values without a second query. **JSONB** stores flexible documents with indexes. **Full-text search** covers many search boxes without Elasticsearch.

Knowing these features makes code simpler and often removes whole categories of race conditions, because the database does the work in one atomic statement.

**Words you'll meet below**

- **Upsert**: insert, or update if a conflicting row exists (`ON CONFLICT ... DO UPDATE`).
- **`RETURNING`**: return rows affected by an insert, update or delete.
- **JSONB**: binary JSON with operators (`->`, `->>`, `@>`) and indexing.
- **Generated column**: a column computed from others, stored automatically.
- **Full-text search**: `tsvector` documents, `tsquery` searches, ranking and stemming.
- **`LISTEN` / `NOTIFY`**: lightweight publish-subscribe between database sessions.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** PostgreSQL's extensibility (types, operators, index methods, extensions like PostGIS, pgvector and TimescaleDB) is why it's become the default open-source database. "Just use Postgres" for queues, search, documents and even vectors is a reasonable starting point for many teams before adding specialised systems.

**In this track.** JSONB uses [GIN indexes]({{ site.baseurl }}/db/index-types/); upserts and `RETURNING` avoid [isolation]({{ site.baseurl }}/db/isolation-levels/) races; when PostgreSQL isn't enough, see [Redis]({{ site.baseurl }}/db/redis/) and [NoSQL]({{ site.baseurl }}/db/nosql/). From Java these often go through native [queries]({{ site.baseurl }}/jpa/queries/) or JDBC.

**Where it shows up.** Idempotent event consumers, counters, product attributes that vary by category, settings stored as JSON, simple search, and cache invalidation signals.

</details>

## The idea

- **Upsert** needs a unique constraint or index to conflict on; `EXCLUDED` refers to the proposed row.
- **JSONB** for genuinely variable attributes; keep core, queried, related fields as real columns with constraints.
- **Generated columns** for derived values you filter on (search vectors, normalised keys).
- **Full-text search** is good for "search our products" with stemming and ranking; for typo tolerance, facets and relevance tuning at scale, consider a search engine.
- **`LISTEN/NOTIFY`** for low-volume signals (cache invalidation), not as a durable queue: notifications are lost if no one is listening.

## In code

```sql
-- idempotent consumer: insert once, ignore duplicates
insert into processed_event (event_id, processed_at) values ($1, now())
on conflict (event_id) do nothing
returning event_id;                         -- no row returned means "already processed"

-- upsert a daily counter atomically
insert into page_views (page, day, views) values ('/pricing', current_date, 1)
on conflict (page, day) do update set views = page_views.views + excluded.views;

-- JSONB attributes with a real column for what's always queried
create table product (
  id          bigint generated always as identity primary key,
  sku         text not null unique,
  category    text not null,
  attributes  jsonb not null default '{}',
  search      tsvector generated always as (to_tsvector('english', sku || ' ' || coalesce(attributes->>'name', ''))) stored
);
create index product_search_ix on product using gin (search);

select sku, attributes->>'name' as name, ts_rank(search, q) as rank
from product, websearch_to_tsquery('english', 'green tea organic') q
where search @@ q
order by rank desc limit 20;
```

```java
// Spring JDBC with RETURNING
Long id = jdbc.queryForObject(
    "insert into customer (email, full_name) values (?, ?) returning id", Long.class, email, name);
```

## Pitfalls & production gotchas

- **Everything in JSONB**, losing constraints, types and efficient queries; use it for the variable part only.
- **Upsert without the right unique index**, which errors ("there is no unique or exclusion constraint matching").
- **`ON CONFLICT DO UPDATE` with the same key twice in one statement** fails ("cannot affect row a second time").
- **JSON `->` vs `->>`**: the first returns JSON, the second text; comparisons silently misbehave.
- **`NOTIFY` as a job queue**, losing messages when listeners restart.

## Interview angle

> **How do you implement insert-or-update atomically in PostgreSQL?** `INSERT ... ON CONFLICT (key) DO UPDATE`, backed by a unique constraint.
>
> **When would you use JSONB?** For variable or sparse attributes and documents, while keeping frequently queried and related fields as typed columns.
>
> **Can PostgreSQL replace Elasticsearch?** For simple search with stemming and ranking, yes; for fuzzy matching, facets and large-scale relevance tuning, a search engine is better.

## My notes

<p class="empty">Nothing here yet.</p>

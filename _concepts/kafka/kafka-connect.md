---
layout: concept
track: kafka
n: 17
slug: kafka-connect
title: "Kafka Connect & Change Data Capture"
gist: "Move data between Kafka and databases, search engines and storage with configuration instead of code, including streaming every database change with Debezium."
layers: [db, container]
permalink: /kafka/kafka-connect/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A lot of Kafka work is plumbing: copy every change from the orders database into Kafka, sink a topic into Elasticsearch, archive events to S3. Writing a custom consumer or producer for each is repetitive and error-prone. **Kafka Connect** is a framework for running ready-made **connectors** that do this, configured with JSON, with offset tracking, scaling and retries built in.

The most transformative connector type is **change data capture** (CDC). **Debezium** reads the database's transaction log (PostgreSQL's WAL) and publishes every insert, update and delete as an event, in commit order, without changing the application and without polling.

**Words you'll meet below**

- **Source / sink connector**: brings data into Kafka / writes data from Kafka elsewhere.
- **Worker**: a Connect process running connector tasks; several form a Connect cluster.
- **Converter**: serialises records (JSON, Avro, Protobuf).
- **SMT**: single message transform, a lightweight per-record transformation.
- **CDC**: capturing database changes from its log.
- **Debezium**: the open-source CDC platform with connectors for PostgreSQL, MySQL, SQL Server, Oracle and more.
- **Logical replication slot**: PostgreSQL's mechanism letting Debezium read changes.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Connect turned many integration projects into configuration. CDC with Debezium is the standard way to stream legacy databases into event-driven systems, build search indexes and caches, and implement the outbox without a polling relay.

**In this track.** Debezium's outbox router implements the [transactional outbox]({{ site.baseurl }}/micro/outbox/); CDC helps [strangler fig]({{ site.baseurl }}/micro/decomposition/) migrations and feeds [search and NoSQL]({{ site.baseurl }}/db/nosql/) stores; connectors use [schemas]({{ site.baseurl }}/kafka/schemas/) through converters. It relies on PostgreSQL's [replication]({{ site.baseurl }}/db/replication/) features.

**Where it shows up.** Feeding OpenSearch or a warehouse from PostgreSQL, outbox relays, archiving topics to S3, and legacy-system integration.

</details>

## The idea

- **Run Connect as a cluster** (on Kubernetes, often via Strimzi) or use a managed service.
- **CDC with Debezium:** a logical replication slot and publication in PostgreSQL; one topic per table by default; events contain before/after images and metadata.
- **Outbox with Debezium:** capture only the outbox table and route events to topics by type (`EventRouter` SMT), giving low-latency, ordered publishing.
- **Keep transforms light**; heavy logic belongs in Kafka Streams or services.
- **Monitor replication slots**: a stopped connector makes PostgreSQL retain WAL, which can fill the disk.

## In code

```json
{
  "name": "orders-outbox",
  "config": {
    "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
    "database.hostname": "orders-db",
    "database.port": "5432",
    "database.user": "debezium",
    "database.password": "${file:/secrets/db.properties:password}",
    "database.dbname": "orders",
    "topic.prefix": "orders",
    "plugin.name": "pgoutput",
    "slot.name": "orders_outbox",
    "table.include.list": "public.outbox",
    "transforms": "outbox",
    "transforms.outbox.type": "io.debezium.transforms.outbox.EventRouter",
    "transforms.outbox.route.by.field": "topic",
    "transforms.outbox.table.field.event.key": "aggregate_id",
    "transforms.outbox.route.topic.replacement": "${routedByValue}"
  }
}
```

```sql
-- watch the replication slot: retained WAL grows if the connector stops
select slot_name, active, pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) as retained_wal
from pg_replication_slots;
```

## Pitfalls & production gotchas

- **Abandoned replication slots** filling the database disk with WAL.
- **Publishing raw table changes as public events**, coupling consumers to your schema; prefer the outbox for integration events.
- **Schema changes** in the source table breaking downstream consumers without warning.
- **Initial snapshots** of huge tables taking hours and loading the database.
- **Secrets in connector JSON**; use config providers.

## Interview angle

> **What is change data capture?** Reading a database's transaction log to stream every committed change as events, without application changes or polling.
>
> **How does Debezium help with the outbox pattern?** It captures inserts into the outbox table from the WAL and routes them to topics, giving reliable, ordered, low-latency publishing.
>
> **What operational risk does CDC add to PostgreSQL?** Replication slots retain WAL until consumed; a stopped connector can fill the disk.

## My notes

<p class="empty">Nothing here yet.</p>

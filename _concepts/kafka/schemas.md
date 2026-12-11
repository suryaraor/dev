---
layout: concept
track: kafka
n: 11
slug: schemas
title: "Schemas, Avro/Protobuf & the Schema Registry"
gist: "Treat event formats as versioned contracts, serialise compactly, and let a registry reject incompatible changes before they break consumers."
layers: [service]
permalink: /kafka/schemas/
---

<div class="intro" markdown="1">

**New to this? Start here.**

To Kafka, a record's value is just bytes. What those bytes mean is a contract between producers and every consumer, including consumers you don't know about yet. If a producer renames a field, every consumer that relied on it breaks, possibly days later when they read that record.

A **schema** makes the contract explicit. Formats like **Avro**, **Protobuf** or **JSON Schema** describe each event type. A **schema registry** stores every version and checks each new version against **compatibility rules** before it can be used. Records carry a small schema id, so consumers always know how to read them.

**Words you'll meet below**

- **Schema**: a formal definition of a record's structure and types.
- **Avro / Protobuf / JSON Schema**: common schema formats; the first two are compact binary.
- **Schema registry**: a service storing schemas by subject and version (Confluent, Apicurio, AWS Glue).
- **Subject**: the name under which a topic's schemas are versioned.
- **Backward / forward / full compatibility**: new readers can read old data / old readers can read new data / both.
- **Schema evolution**: changing schemas over time within the compatibility rules.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Schemas for events are the equivalent of [OpenAPI]({{ site.baseurl }}/api/openapi/) for HTTP. Data platforms and lakehouses depend on them for analytics. Protobuf is popular where gRPC is already used; Avro is traditional in the Kafka ecosystem; JSON with JSON Schema is easiest to debug.

**In this track.** Schemas formalise [event-driven]({{ site.baseurl }}/micro/event-driven/) contracts and follow the rules of [API evolution]({{ site.baseurl }}/api/api-evolution/); contract tests and registries complement each other ([contract testing]({{ site.baseurl }}/micro/contract-testing/)). [Kafka Connect]({{ site.baseurl }}/kafka/kafka-connect/) converters and [Kafka Streams]({{ site.baseurl }}/kafka/kafka-streams/) serdes use them.

**Where it shows up.** `.avsc` or `.proto` files in a shared repo, CI checks against the registry, `KafkaAvroSerializer` in producer config, and incidents where a "small change" broke consumers.

</details>

## The idea

- **Default to backward compatibility** (consumers upgraded first can read old records); `FULL` for topics with many independent consumers.
- **Safe changes:** add optional fields with defaults; remove optional fields (for backward). **Breaking:** rename, change types, add required fields without defaults.
- **Register schemas in CI**, not at runtime by producers (`auto.register.schemas=false` in production).
- **Breaking change?** Create a new topic or event version (`orders.v2`), dual-publish during migration.
- **JSON without a registry** can work for small setups, with contract tests and tolerant readers.

## In code

```json
{
  "type": "record", "name": "OrderPlaced", "namespace": "com.acme.orders.v1",
  "fields": [
    { "name": "orderId",    "type": "string" },
    { "name": "customerId", "type": "string" },
    { "name": "total",      "type": { "type": "bytes", "logicalType": "decimal", "precision": 12, "scale": 2 } },
    { "name": "currency",   "type": "string" },
    { "name": "channel",    "type": ["null", "string"], "default": null }
  ]
}
```

```yaml
spring:
  kafka:
    producer:
      value-serializer: io.confluent.kafka.serializers.KafkaAvroSerializer
      properties:
        schema.registry.url: https://schema-registry.internal
        auto.register.schemas: false
        use.latest.version: true
    consumer:
      value-deserializer: io.confluent.kafka.serializers.KafkaAvroDeserializer
      properties:
        schema.registry.url: https://schema-registry.internal
        specific.avro.reader: true
```

```bash
# CI: check compatibility before merging
curl -s -X POST -H "Content-Type: application/vnd.schemaregistry.v1+json" \
  --data @OrderPlaced.avsc.json \
  https://schema-registry.internal/compatibility/subjects/orders.v1-value/versions/latest
# {"is_compatible":true}
```

## Pitfalls & production gotchas

- **Producers auto-registering** whatever schema they have, bypassing review.
- **Compatibility set to `NONE`** "temporarily".
- **Serialising Java classes or JPA entities** as JSON without a schema, so refactoring breaks consumers.
- **Avro `decimal` and `timestamp` logical types** handled inconsistently across languages; test the round trip.
- **Registry as a single point of failure**: clients cache schemas, but new deployments need it available.

## Interview angle

> **Why use a schema registry with Kafka?** To version event schemas, enforce compatibility rules on changes, and let consumers deserialise using the schema id in each record.
>
> **Backward vs forward compatibility?** Backward: new consumers can read old data; forward: old consumers can read new data.
>
> **How do you make a breaking change to an event?** Publish a new versioned event or topic, run both during migration, then retire the old one.

## My notes

<p class="empty">Nothing here yet.</p>

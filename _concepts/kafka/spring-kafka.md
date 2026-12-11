---
layout: concept
track: kafka
n: 12
slug: spring-kafka
title: "Spring for Apache Kafka"
gist: "KafkaTemplate to send, @KafkaListener to consume, Boot auto-configuration for the rest, and Testcontainers to test it for real."
layers: [service]
permalink: /kafka/spring-kafka/
---

<div class="intro" markdown="1">

**New to this? Start here.**

**Spring for Apache Kafka** wraps the Kafka clients in familiar Spring idioms. `KafkaTemplate` sends records. `@KafkaListener` turns a method into a consumer, with the poll loop, threading, deserialisation, offset commits and error handling managed by a **listener container**. Spring Boot auto-configures both from `spring.kafka.*` properties.

The abstraction is thin by design: every Kafka client property is still reachable, and the behaviours from the rest of this track (commits, rebalances, retries, transactions) apply unchanged. Knowing what the container does for you is what makes production behaviour predictable.

**Words you'll meet below**

- **`KafkaTemplate`**: the producer abstraction for sending records.
- **`@KafkaListener`**: declares a consumer method for topics and a group.
- **Listener container**: runs consumers and invokes listeners (`ConcurrentMessageListenerContainer`).
- **`ConsumerRecord` / payload binding**: receive the full record or just the converted value.
- **`@EmbeddedKafka` / Testcontainers**: in-process broker / real broker in Docker for tests.
- **Observation**: Micrometer metrics and tracing for producers and listeners.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Spring Kafka is the standard way to use Kafka from Spring applications; Spring Cloud Stream adds a binder abstraction over Kafka and RabbitMQ; Kafka Streams has its own Spring integration. Spring Boot 3 integrates Micrometer observations for tracing through Kafka.

**In this track.** It implements [producer]({{ site.baseurl }}/kafka/producers/) and [consumer]({{ site.baseurl }}/kafka/consumers/) settings, [error handling]({{ site.baseurl }}/kafka/error-handling/) and [transactions]({{ site.baseurl }}/kafka/exactly-once/). Testing follows [testing slices]({{ site.baseurl }}/boot/testing-slices/); tracing across Kafka is covered in [context propagation]({{ site.baseurl }}/obs/context-propagation/).

**Where it shows up.** Every Spring Boot service using Kafka, `application.yml` Kafka sections, and integration tests with a containerised broker.

</details>

## The idea

- **Configuration in YAML**, beans only for what properties can't express (error handlers, custom serializers).
- **Typed payloads:** JSON with `JsonSerializer`/`JsonDeserializer` (trusted packages set, type info via headers or a default type), or Avro/Protobuf with a registry.
- **Listener methods** can take the payload, headers, `ConsumerRecord`, `Acknowledgment` or a list for batches.
- **Observability:** enable `spring.kafka.template.observation-enabled` and `spring.kafka.listener.observation-enabled` to propagate trace context through headers.
- **Testing:** Testcontainers with `@ServiceConnection` runs a real broker; Awaitility waits for asynchronous effects.

## In code

```java
@Service
class OrderEvents {
    private final KafkaTemplate<String, OrderPlaced> kafka;
    OrderEvents(KafkaTemplate<String, OrderPlaced> kafka) { this.kafka = kafka; }
    CompletableFuture<SendResult<String, OrderPlaced>> placed(Order o) {
        return kafka.send("orders.v1", o.id().toString(), OrderPlaced.from(o));
    }
}

@Component
class ShippingListener {
    @KafkaListener(topics = "orders.v1", groupId = "shipping")
    void on(OrderPlaced e, @Header(KafkaHeaders.RECEIVED_KEY) String key) {
        shipments.prepare(e.orderId());
    }
}
```

```java
@SpringBootTest
@Testcontainers
class ShippingListenerIT {
    @Container @ServiceConnection
    static KafkaContainer kafka = new KafkaContainer("apache/kafka-native:4.1.0");

    @Autowired KafkaTemplate<String, OrderPlaced> template;
    @Autowired ShipmentRepository shipments;

    @Test
    void createsShipment() {
        template.send("orders.v1", "981", new OrderPlaced("981", "42", new BigDecimal("64.92")));
        await().atMost(Duration.ofSeconds(10)).until(() -> shipments.existsByOrderId("981"));
    }
}
```

## Pitfalls & production gotchas

- **`@EmbeddedKafka` behaving differently** from a real cluster; prefer Testcontainers for integration tests.
- **Default JSON type headers** coupling consumers to the producer's Java class names; set a default type or use type mappings.
- **Listener exceptions without an error handler config**, getting the default (retry 9 times, then log and skip).
- **Forgetting `concurrency`** and wondering why one instance uses a single thread for 12 partitions.

## Interview angle

> **How do you consume Kafka messages in Spring Boot?** A `@KafkaListener` method with topics and a group id; Boot configures the consumer factory and listener container from `spring.kafka.*`.
>
> **What does the listener container do?** Runs the poll loop on its threads, deserialises, invokes your method, commits offsets, and applies the error handler.
>
> **How would you integration-test a Kafka listener?** Testcontainers with a real broker, send a record with `KafkaTemplate`, and assert the effect with Awaitility.

## My notes

<p class="empty">Nothing here yet.</p>

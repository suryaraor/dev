---
layout: concept
track: api
n: 18
slug: graphql
title: "GraphQL"
gist: "One endpoint where clients ask for exactly the fields they need across related data, at the cost of harder caching, security and performance control."
layers: [client, controller]
permalink: /api/graphql/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A mobile screen needs an order's id and total plus the customer's name; a desktop screen needs every field plus line items and shipments. With REST you either build an endpoint per screen or make clients call several endpoints and throw away half the data.

**GraphQL** lets the client write a **query** describing exactly the shape it wants, and the server returns exactly that. A typed **schema** describes all available data and operations. It's powerful for frontends with varied needs, but moves complexity to the server: performance, authorisation per field, and caching all need deliberate work.

**Words you'll meet below**

- **Schema**: the typed description of all queryable data and operations (SDL).
- **Query / mutation / subscription**: read / write / real-time stream.
- **Resolver**: server code that produces the value for a field.
- **N+1 in GraphQL**: resolvers fetching related data one parent at a time.
- **DataLoader / batch mapping**: batching resolver calls to avoid N+1.
- **Persisted queries**: pre-registered queries referenced by id, for security and caching.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Facebook built GraphQL in 2012 for its mobile apps and open-sourced it in 2015. GitHub, Shopify and many others offer GraphQL APIs. It suits aggregating many backends for many frontends (the "backend for frontend" idea); REST stays simpler for resource-oriented and cache-heavy APIs.

**In this track.** GraphQL replaces [field selection]({{ site.baseurl }}/api/pagination-filtering/) and multiple REST calls with one query; its schema plays the role of [OpenAPI]({{ site.baseurl }}/api/openapi/). It relies on batching to avoid the same [N+1 problem]({{ site.baseurl }}/jpa/n-plus-one/) as JPA, and needs its own [rate limiting]({{ site.baseurl }}/api/rate-limiting/) by query cost.

**Where it shows up.** Spring for GraphQL (`@QueryMapping`, `@SchemaMapping`, `@BatchMapping`), frontends using Apollo or urql, and API layers aggregating several microservices.

</details>

## The idea

- One endpoint (`POST /graphql`); errors come back in an `errors` array, often with HTTP 200.
- Resolvers per field; Spring for GraphQL maps them with annotations.
- **Batch** related lookups (`@BatchMapping`) so 100 orders' customers load in one query.
- **Protect the server:** limit query depth and complexity, add timeouts, and consider persisted queries for public clients.
- **Authorise per field or type**, not just per endpoint.
- **Caching:** HTTP caching mostly doesn't apply (POST to one URL); use persisted queries with GET, or client-side normalised caches.

## In code

```graphql
type Query { order(id: ID!): Order }
type Order { id: ID!  total: Money!  status: OrderStatus!  customer: Customer!  lines: [Line!]! }
type Customer { id: ID!  name: String! }
type Money { amount: String!  currency: String! }
```

```graphql
# client asks for exactly this
query { order(id: "42") { id total { amount currency } customer { name } } }
```

```java
@Controller
class OrderGraphql {
    @QueryMapping
    OrderView order(@Argument String id) { return orders.view(id); }

    @BatchMapping                                       // one call for all orders in the result
    Map<OrderView, CustomerView> customer(List<OrderView> orders) {
        return customers.byOrders(orders);
    }
}
```

```yaml
spring:
  graphql:
    graphiql:
      enabled: false        # disable the playground in production
```

## Pitfalls & production gotchas

- **N+1 resolvers** without batching hammer the database.
- **Expensive or deeply nested queries** from clients can take the server down; enforce depth and cost limits.
- **Authorisation gaps**: securing the `order` query but not `customer { orders { ... } }` paths that reach the same data.
- **200 OK with errors** confuses HTTP-based monitoring; track GraphQL errors separately.
- **Using GraphQL for simple CRUD** where REST would be easier to cache and operate.

## Interview angle

> **What problem does GraphQL solve?** Over- and under-fetching: clients get exactly the fields they need across related data in one request.
>
> **How do you avoid N+1 in GraphQL?** Batch resolvers (DataLoader, `@BatchMapping`) that load related data for all parents at once.
>
> **What are GraphQL's downsides?** Harder HTTP caching, query-cost attacks, per-field authorisation and more complex server performance tuning.

## My notes

<p class="empty">Nothing here yet.</p>

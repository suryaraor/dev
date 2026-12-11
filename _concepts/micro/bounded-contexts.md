---
layout: concept
track: micro
n: 3
slug: bounded-contexts
title: "Bounded Contexts & Domain-Driven Design"
gist: "Draw service boundaries around business language and capabilities, not technical layers or database tables."
layers: [service]
permalink: /micro/bounded-contexts/
---

<div class="intro" markdown="1">

**New to this? Start here.**

The hardest part of microservices (or modules) isn't the technology; it's deciding where the boundaries go. Split along the wrong lines and every feature touches five services. **Domain-driven design** (DDD) offers a guide: find the **bounded contexts**, areas of the business where a particular model and language apply consistently.

"Customer" means something different to Sales (a lead with a pipeline stage), Billing (an account with payment terms) and Shipping (an address and delivery preferences). Instead of one giant `Customer` model shared everywhere, each context has its own model, and contexts translate at their borders. Those contexts make natural service boundaries.

**Words you'll meet below**

- **Domain**: the business area the software serves.
- **Ubiquitous language**: terms shared by developers and domain experts within a context.
- **Bounded context**: a boundary within which one model and language are consistent.
- **Context map**: how contexts relate (upstream/downstream, shared kernel, anti-corruption layer).
- **Aggregate**: a cluster of objects changed together as one consistency unit, with a root entity.
- **Anti-corruption layer**: a translation layer protecting a context's model from another's.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** DDD comes from Eric Evans' 2003 book; Vaughn Vernon's work and event storming workshops made it practical. It's applied far beyond microservices, but microservices made bounded contexts the standard answer to "how big should a service be?".

**In this track.** Contexts map to [modules]({{ site.baseurl }}/micro/modular-monolith/) or services, guide [decomposition]({{ site.baseurl }}/micro/decomposition/), and own their data ([database per service]({{ site.baseurl }}/micro/database-per-service/)). Aggregates are the unit of [transactions]({{ site.baseurl }}/db/acid-transactions/) and of events in [event-driven]({{ site.baseurl }}/micro/event-driven/) designs.

**Where it shows up.** Service and module boundaries, JPA [entity design]({{ site.baseurl }}/jpa/entity-mapping/) (aggregate roots, referencing other aggregates by id), and integration code translating between systems.

</details>

## The idea

- **Find contexts by language:** where the same word means different things, or a team uses its own vocabulary, there's a boundary.
- **Align with capabilities and teams**: ordering, payments, fulfilment, catalogue; not "customer service", "database service" or "notification layer" by default.
- **Each context owns its model**; other contexts get data through APIs or events, translated into their own model.
- **Aggregates:** keep them small; one transaction changes one aggregate; reference other aggregates by id.
- **Event storming** with domain experts (sticky notes of domain events on a timeline) quickly reveals contexts and aggregates.

## In code

```java
// Sales context
record Prospect(ProspectId id, String company, PipelineStage stage, SalesRepId owner) { }

// Billing context: its own idea of a customer
record BillingAccount(AccountId id, String legalName, PaymentTerms terms, Currency currency, TaxId taxId) { }

// Shipping context
record Recipient(RecipientId id, String name, Address address, DeliveryPreference preference) { }

// anti-corruption layer: translate an external CRM's model into ours
class CrmCustomerTranslator {
    BillingAccount toBillingAccount(CrmContactDto dto) {
        return new BillingAccount(new AccountId(dto.getAcctNo()), dto.getOrgName().trim(),
                PaymentTerms.parse(dto.getTermsCode()), Currency.getInstance(dto.getCcy()), new TaxId(dto.getVat()));
    }
}

// aggregate root references other aggregates by id only
@Entity class PurchaseOrder {
    @Id Long id;
    Long customerId;                                   // not @ManyToOne Customer
    @OneToMany(cascade = ALL, orphanRemoval = true) List<OrderLine> lines;   // inside the aggregate
}
```

## Pitfalls & production gotchas

- **One canonical model for everything** (the enterprise `Customer` with 200 fields) that every service depends on.
- **Entity services** (`customer-service`, `product-service`) that are just CRUD over tables, forcing chatty calls for every use case.
- **Boundaries by technical layer** (a "database service", an "email service" owning business rules).
- **Huge aggregates** loaded and locked for every change.

## Interview angle

> **What is a bounded context?** A boundary within which a domain model and its language are consistent; the same term can mean different things in different contexts.
>
> **How do you decide microservice boundaries?** Around bounded contexts and business capabilities aligned with teams, so most changes stay within one service.
>
> **What is an aggregate?** A consistency boundary: a cluster of objects changed together through a root, typically one per transaction.

## My notes

<p class="empty">Nothing here yet.</p>

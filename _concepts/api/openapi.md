---
layout: concept
track: api
n: 12
slug: openapi
title: "OpenAPI & Contract-First Design"
gist: "A machine-readable description of your API that drives docs, client generation, validation and contract tests."
layers: [client, controller]
permalink: /api/openapi/
---

<div class="intro" markdown="1">

**New to this? Start here.**

An API is a contract between teams. If that contract only exists in the code and in people's heads, frontend developers guess field names, partners read outdated wiki pages, and breaking changes slip through review.

**OpenAPI** is the standard way to write the contract down: a YAML or JSON document listing every endpoint, parameter, request and response schema, and error. From it you get interactive documentation (Swagger UI), generated clients in TypeScript or Java, request validation and automatic breaking-change checks. You can write it first and generate code (**contract-first**) or generate it from annotated code (**code-first**).

**Words you'll meet below**

- **OpenAPI Specification**: the standard format for describing HTTP APIs (formerly Swagger), now at 3.1.
- **Schema**: a description of a JSON structure, based on JSON Schema.
- **Swagger UI**: interactive documentation generated from an OpenAPI document.
- **springdoc-openapi**: the library that generates OpenAPI from Spring controllers.
- **Contract-first vs code-first**: write the spec then the code / write the code then generate the spec.
- **OpenAPI Generator**: produces clients and server stubs from a spec.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Interface description languages are as old as distributed computing (CORBA IDL, WSDL for SOAP). OpenAPI brought the idea to REST and became the industry standard; gRPC uses Protocol Buffers and GraphQL uses its schema for the same purpose. API gateways, testing tools and AI agents all consume OpenAPI documents now.

**In this track.** OpenAPI documents [resources]({{ site.baseurl }}/api/resource-modeling/), [payloads]({{ site.baseurl }}/api/payload-design/), [errors]({{ site.baseurl }}/api/error-contracts/) and [versions]({{ site.baseurl }}/api/versioning/); diffing specs in CI enforces [compatible evolution]({{ site.baseurl }}/api/api-evolution/). [gRPC]({{ site.baseurl }}/api/grpc/) and [GraphQL]({{ site.baseurl }}/api/graphql/) have their own schemas.

**Where it shows up.** `/swagger-ui.html` in Spring services, TypeScript clients generated for the Vue frontend, API gateway configuration, and partner onboarding.

</details>

## The idea

- **Code-first** with springdoc: fast, always matches the code; quality depends on annotations and DTO design.
- **Contract-first**: design and review the API before building it, generate server interfaces and clients; better for public APIs and cross-team work.
- Either way, **commit the spec** (or generate it in CI), lint it (Spectral) and **diff it** against the last release (oasdiff, openapi-diff) to catch breaking changes.
- Generate the **frontend client** from the spec instead of hand-writing fetch calls.
- Document **errors and examples**, not only happy paths.

## In code

```xml
<dependency>
  <groupId>org.springdoc</groupId>
  <artifactId>springdoc-openapi-starter-webmvc-ui</artifactId>
</dependency>
```

```java
@Operation(summary = "Get one order")
@ApiResponse(responseCode = "200", description = "The order")
@ApiResponse(responseCode = "404", description = "No such order",
        content = @Content(mediaType = "application/problem+json", schema = @Schema(implementation = ProblemDetail.class)))
@GetMapping("/{id}")
OrderView get(@PathVariable String id) { return service.view(id); }
```

```yaml
# contract-first excerpt (openapi.yaml)
openapi: 3.1.0
info: { title: Orders API, version: "2.3.0" }
paths:
  /orders/{id}:
    get:
      operationId: getOrder
      parameters: [ { name: id, in: path, required: true, schema: { type: string } } ]
      responses:
        "200": { description: The order, content: { application/json: { schema: { $ref: "#/components/schemas/Order" } } } }
        "404": { $ref: "#/components/responses/NotFound" }
```

```bash
npx @openapitools/openapi-generator-cli generate -i openapi.yaml -g typescript-fetch -o web/src/api
npx oasdiff breaking openapi-main.yaml openapi.yaml       # fail CI on breaking changes
```

## Pitfalls & production gotchas

- **Specs that drift** from code (hand-written and never checked); generate or test against them.
- **Swagger UI exposed publicly** for internal APIs reveals your surface area; restrict it in production.
- **Missing error responses** in the spec, so generated clients can't type them.
- **Over-annotated controllers** that bury the code; keep annotations focused, move descriptions to the DTOs.
- **Generated server code** that developers then edit by hand; regenerate cleanly instead (use interfaces or delegates).

## Interview angle

> **What is OpenAPI used for?** Describing an HTTP API in a machine-readable way, for docs, client generation, validation, gateway config and compatibility checks.
>
> **Contract-first or code-first?** Contract-first for public or cross-team APIs where design review matters; code-first for internal services where speed matters, with the spec still checked in CI.
>
> **How do you catch breaking API changes automatically?** Diff the new OpenAPI document against the released one in CI.

## My notes

<p class="empty">Nothing here yet.</p>

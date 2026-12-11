---
layout: concept
track: ai
n: 6
slug: structured-output
title: "Structured Output: Getting JSON and Java Objects Back"
gist: "Ask for a schema, use the provider's structured output or tool features, map to records, and validate before trusting."
layers: [service]
permalink: /ai/structured-output/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Many LLM features aren't chat at all: extract invoice fields from an email, classify a ticket, turn a description into search filters, summarise into a fixed set of bullet points. Your code needs **data**, not prose: a Java record with typed fields.

Modern APIs support **structured output**: you supply a JSON schema and the model returns JSON matching it, sometimes with guaranteed schema conformance. Spring AI and LangChain4j generate the schema from your Java type and parse the response back. Even so, *valid JSON* isn't *correct data*: validate values with Bean Validation and business rules, and decide what to do when it fails.

**Words you'll meet below**

- **JSON schema**: a description of the expected JSON structure.
- **Structured outputs / JSON mode**: provider features constraining output to JSON or a schema.
- **Output converter**: Spring AI's `BeanOutputConverter`, generating schema and parsing.
- **Constrained decoding**: generation restricted to valid tokens for a grammar.
- **Extraction**: turning unstructured text into structured fields.
- **Retry with feedback**: re-asking with the validation error.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Early LLM apps parsed free text with regexes. JSON modes, tool calling and schema-constrained outputs made extraction reliable. Information extraction was a classic NLP task (see [question answering](https://suryarao.in/msds/nlp/question-answering/)); LLMs make it general-purpose.

**In this track.** Implemented with [Spring AI]({{ site.baseurl }}/ai/spring-ai/) `.entity()` and [LangChain4j]({{ site.baseurl }}/ai/langchain4j/) return types; it underpins [tool calling]({{ site.baseurl }}/ai/tool-calling/) arguments and [agents]({{ site.baseurl }}/ai/agents/), and is measured by [evals]({{ site.baseurl }}/ai/evals/). Validation follows the Boot track's [validation]({{ site.baseurl }}/boot/validation/).

**Where it shows up.** Email and document data extraction, ticket classification, natural-language search filters, content moderation labels, and form pre-filling.

</details>

## The idea

- **Model the output as a record** with clear field names, enums for closed sets, and descriptions where helpful.
- **Use native structured output** where the provider supports it; otherwise the library's format instructions.
- **Validate** with Bean Validation and business checks (dates in range, totals consistent, ids exist).
- **Handle failure**: retry once with the error message, then fall back (human review, default).
- **Nullable fields** for information that may be absent, plus an instruction not to invent values.
- **Low temperature** for extraction.

## In code

```java
record InvoiceData(
    @NotBlank String supplierName,
    @Pattern(regexp = "\\d{4}-\\d{2}-\\d{2}") String invoiceDate,
    @NotNull @Positive BigDecimal totalAmount,
    @NotBlank @Size(min = 3, max = 3) String currency,
    List<@Valid Line> lines,
    String purchaseOrderNumber      // null if not present: do not invent
) {
    record Line(@NotBlank String description, @Positive int quantity, @NotNull BigDecimal amount) {}
}

@Service
class InvoiceExtractor {
    private final ChatClient chat;
    private final Validator validator;

    InvoiceData extract(String emailText) {
        InvoiceData data = chat.prompt()
            .system("Extract invoice data. Use null for missing fields. Never guess numbers.")
            .user(emailText)
            .call()
            .entity(InvoiceData.class);

        var violations = validator.validate(data);
        if (!violations.isEmpty()) throw new ExtractionFailedException(violations);
        BigDecimal sum = data.lines().stream().map(InvoiceData.Line::amount).reduce(BigDecimal.ZERO, BigDecimal::add);
        if (sum.compareTo(data.totalAmount()) != 0) throw new ExtractionFailedException("line sum != total");
        return data;
    }
}
```

## Pitfalls & production gotchas

- **Trusting parsed output** without validation.
- **Invented values** for missing fields when nulls aren't explicitly allowed.
- **Free-text enums** ("Shipping", "shipping issue") instead of a closed set.
- **Huge nested schemas** that models fill poorly; split into steps.
- **No fallback** when extraction fails.

## Interview angle

> **How do you get reliable structured data from an LLM?** Define a schema (from a Java type), use the provider's structured output or tool-calling features, then validate and handle failures.
>
> **Is schema-valid JSON enough?** No; values can still be wrong or invented. Validate business rules and allow nulls for missing data.
>
> **What do you do when extraction fails validation?** Retry with the error as feedback, then route to a fallback such as human review.

## My notes

<p class="empty">Nothing here yet.</p>

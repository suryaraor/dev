---
layout: concept
track: claude
n: 5
slug: long-context-files
title: "Long Context, Files & Citations"
gist: "Send whole PDFs and codebases into a 1M-token window, upload once with the Files API, and get answers that cite the exact passage."
layers: [service, client]
permalink: /claude/long-context-files/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Current Claude models accept up to a **million tokens** in one request: hundreds of pages of contracts, a whole service's source, months of tickets. That changes the design question from "how do I squeeze this in?" to "what is worth putting in, and how do I prove where an answer came from?".

Three features help. **Document blocks** let you send PDFs and text as documents rather than pasted strings. The **Files API** lets you upload a file once and reference it by ID in many requests. **Citations** make Claude return the exact sentences it relied on, with page or character positions, so your UI can show the source.

**Words you'll meet below**

**Words you'll meet below**

- **Document block**: a content block holding a PDF, plain text or custom content.
- **Files API**: upload once (`POST /v1/files`), then reference by `file_id`.
- **Citations**: response text annotated with `cited_text` and its location in the source.
- **Page location / char location**: where the cited text sits in a PDF or text document.
- **Long-context degradation**: quality dropping when relevant facts are buried in huge inputs.
- **Token counting**: `count_tokens` to measure a request before sending it.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Retrieval (RAG) was invented partly because context windows were small. Large windows do not kill RAG, since cost and focus still matter, but they make "just send the whole document" a legitimate design for many internal tools.

**In this track.** What to include and in what order is ({{ site.baseurl }}/agentic/context-engineering/); caching big documents is ({{ site.baseurl }}/claude/prompt-caching/). Retrieval when the corpus is too big is ({{ site.baseurl }}/ai/rag/).

**Where it shows up.** Contract review, policy Q&A, codebase questions, incident timelines and any feature where users need to check the source.

</details>

## The idea

- **Prefer whole documents for bounded corpora** (one contract, one service) and retrieval for unbounded ones (all of Confluence).
- **Put long documents before the question** and the instructions after them; this ordering measurably helps.
- **Upload once, reference many times** with the Files API, and cache the document prefix.
- **Turn on citations** when a human must trust the answer; show the quoted passage next to the claim.
- **Count tokens before sending** large inputs; never silently truncate a document to fit.
- **Big context is not free**: a million input tokens per question is expensive without caching.

## In code

```java
// a PDF as a document block, with citations on
DocumentBlockParam contract = DocumentBlockParam.builder()
    .source(Base64PdfSource.builder().data(Base64.getEncoder().encodeToString(pdfBytes)).build())
    .title("Master Services Agreement 2026")
    .citations(CitationsConfigParam.builder().enabled(true).build())
    .build();

MessageCreateParams params = MessageCreateParams.builder()
    .model("claude-opus-5-5")
    .maxTokens(8000L)
    .addUserMessageOfContentBlockParams(List.of(
        ContentBlockParam.ofDocument(contract),
        ContentBlockParam.ofText(TextBlockParam.builder()
            .text("What is the termination notice period? Quote the clause.").build())))
    .build();

for (ContentBlock b : client.messages().create(params).content()) {
    b.text().ifPresent(t -> {
        System.out.println(t.text());
        t.citations().ifPresent(cs -> cs.forEach(c -> System.out.println("  source: " + c)));
    });
}
```

## Pitfalls & production gotchas

- **Truncating input to fit** without telling anyone, then answering from half a document.
- **Question first, document after**, which tends to give weaker answers on long inputs.
- **Re-uploading the same large file on every request** instead of using a file ID and caching.
- **Citations combined with structured JSON output**, which the API does not allow together.
- **Trusting the summary without showing sources** in regulated or legal workflows.

## Interview angle

> **When would you send a whole document instead of using RAG?** When the corpus is bounded and fits comfortably, and you can cache it; RAG remains better for large, changing corpora.
>
> **How do you make long-document answers verifiable?** Enable citations so the response carries the exact quoted passages and their locations.
>
> **What is the right order of a long-context prompt?** Documents first, then instructions and the question at the end.

## My notes

<p class="empty">Nothing here yet.</p>

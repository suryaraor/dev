---
layout: concept
track: ai
n: 14
slug: chunking-ingestion
title: "Document Ingestion & Chunking"
gist: "Load, clean and split documents into meaningful chunks with metadata, and keep the index in sync as sources change."
layers: [service, repository]
permalink: /ai/chunking-ingestion/
---

<div class="intro" markdown="1">

**New to this? Start here.**

RAG quality is decided long before a user asks anything, in the **ingestion pipeline**: extracting text from PDFs, HTML, Word files and wikis; cleaning out navigation, headers and boilerplate; splitting into **chunks**; attaching **metadata**; embedding; and storing. Garbage in, confident garbage out.

**Chunking** is the key decision. Too large, and a chunk mixes topics and wastes context. Too small, and it loses the context that makes it meaningful ("it" refers to what?). Splitting along the document's own structure (headings, sections, paragraphs) with a size limit and some overlap usually works better than fixed character counts.

**Words you'll meet below**

- **Document reader**: extracts text from a format (PDF, HTML, Markdown, DOCX).
- **Chunk**: a piece of a document embedded and retrieved as a unit.
- **Chunk size / overlap**: target length in tokens / shared text between adjacent chunks.
- **Structure-aware splitting**: splitting on headings and sections.
- **Contextual enrichment**: adding document title or section path to each chunk.
- **Incremental sync**: re-ingesting only changed documents.
- **ETL pipeline**: extract, transform, load.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Document parsing remains one of the hardest parts of RAG: tables, scanned PDFs and multi-column layouts need specialised tools (Apache Tika, layout-aware parsers, or vision-capable models). Techniques like contextual retrieval (prepending a short context summary to each chunk) improve retrieval noticeably.

**In this track.** Ingestion produces [embeddings]({{ site.baseurl }}/ai/embeddings/) in [vector stores]({{ site.baseurl }}/ai/vector-stores/) for [RAG]({{ site.baseurl }}/ai/rag/); [advanced RAG]({{ site.baseurl }}/ai/advanced-rag/) builds on good chunks. Scheduling and batch processing relate to [async and scheduling]({{ site.baseurl }}/boot/async-scheduling/) and event-driven updates via [Kafka]({{ site.baseurl }}/kafka/kafka-connect/).

**Where it shows up.** Nightly indexing jobs, "the bot can't read our PDFs" complaints, wiki sync connectors, and re-indexing after chunking changes.

</details>

## The idea

- **Extract cleanly**: strip navigation and boilerplate; handle tables deliberately; OCR or vision models for scans.
- **Split by structure** (sections, paragraphs) with a token limit (for example 300–800 tokens) and modest overlap.
- **Enrich chunks**: prepend document title and section heading; store source URL, version, updated date, permissions.
- **Stable ids** per chunk (document id plus section) so updates replace rather than duplicate.
- **Incremental sync**: detect changed and deleted documents (hashes, timestamps, change events).
- **Re-index fully** when chunking or embedding models change; keep the old index until the new one is validated.

## In code

```java
@Service
class PolicyIngestion {
    private final VectorStore store;

    void ingest(Resource pdf, String docId, String tenant) {
        List<Document> pages = new PagePdfDocumentReader(pdf).get();
        List<Document> chunks = TokenTextSplitter.builder()
            .withChunkSize(500)
            .withMinChunkSizeChars(200)
            .build()
            .apply(pages);

        List<Document> enriched = new ArrayList<>();
        for (int i = 0; i < chunks.size(); i++) {
            Document c = chunks.get(i);
            String title = (String) c.getMetadata().getOrDefault("title", docId);
            enriched.add(Document.builder()
                .id(UUID.nameUUIDFromBytes((docId + "#" + i).getBytes()).toString())     // stable id
                .text("Document: " + title + "\n\n" + c.getText())                    // context in the chunk
                .metadata(Map.of("docId", docId, "tenant", tenant, "chunk", i, "embeddingModel", "text-embed-v3"))
                .build());
        }
        store.delete("docId == '" + docId + "'");     // replace old chunks for this document
        store.add(enriched);
    }
}
```

## Pitfalls & production gotchas

- **Boilerplate in every chunk** (menus, footers) dominating similarity.
- **Tables flattened into nonsense**.
- **Fixed-size splits mid-sentence** losing meaning.
- **Duplicates** from re-ingestion without stable ids.
- **Deleted documents still answerable** because chunks were never removed.

## Interview angle

> **How do you choose a chunk size?** Balance specificity and context: split by document structure with a token limit, then tune using retrieval evaluation.
>
> **Why add metadata to chunks?** For filtering (tenant, permissions, language), citations, freshness and managing updates.
>
> **How do you keep a RAG index current?** Incremental sync of changed and deleted documents with stable chunk ids, plus full re-indexing when chunking or embedding models change.

## My notes

<p class="empty">Nothing here yet.</p>

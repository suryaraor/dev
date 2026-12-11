---
layout: concept
track: api
n: 20
slug: file-transfer
title: "File Uploads & Downloads"
gist: "Stream large files instead of buffering them, validate what you receive, and offload big transfers to object storage with pre-signed URLs."
layers: [client, controller, service]
permalink: /api/file-transfer/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Files are where API servers quietly run out of memory. A user uploads a 2 GB video; a naive endpoint reads it all into a byte array; three users do it at once and the service crashes. Downloads have the same problem in reverse.

Doing it well means **streaming** (handling data in chunks, never holding the whole file), **validating** uploads (size, type, content, malware), and for large files, not passing them through your service at all: the client uploads directly to **object storage** like S3 using a short-lived **pre-signed URL** your API hands out.

**Words you'll meet below**

- **Multipart upload**: a `multipart/form-data` request carrying files and fields.
- **Streaming**: processing data in chunks as it arrives instead of buffering it.
- **Object storage**: S3, Azure Blob or GCS, storing files as objects with keys.
- **Pre-signed URL**: a time-limited URL granting permission to upload or download one object.
- **`Content-Disposition`**: the header telling browsers to download a file and with what name.
- **Range request**: downloading part of a file (`Range: bytes=0-1023`), enabling resume.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Moving files out of application servers into object storage and CDNs is a standard cloud architecture: storage is cheaper, scales independently and serves bytes faster. Upload validation matters because file handling is a classic attack surface (path traversal, polyglot files, decompression bombs).

**In this track.** Upload endpoints are [resources]({{ site.baseurl }}/api/resource-modeling/) like any other; large processing jobs fit the [long-running]({{ site.baseurl }}/api/long-running/) pattern; downloads use [HTTP caching]({{ site.baseurl }}/api/http-caching/) and conditional requests. Memory behaviour ties to [object layout]({{ site.baseurl }}/jvm/object-layout/) and [OOM errors]({{ site.baseurl }}/jvm/oom-errors/).

**Where it shows up.** Document uploads, CSV imports, report exports, profile pictures, and Spring's `MultipartFile`, `StreamingResponseBody` and the AWS SDK's `S3Presigner`.

</details>

## The idea

- **Limits:** `spring.servlet.multipart.max-file-size` and `max-request-size`; reject early.
- **Stream** to disk or storage with `MultipartFile.getInputStream()` / `transferTo`, never `getBytes()` on large files.
- **Validate:** size, extension *and* content type sniffed from bytes (Apache Tika), filename sanitised (never use client names as paths), malware scan for user-shared files.
- **Direct-to-storage uploads:** API issues a pre-signed `PUT` URL (minutes of validity, fixed key and content type); client uploads; storage event or client callback tells the API it's done.
- **Downloads:** `StreamingResponseBody` or `Resource` for streaming; or redirect to a pre-signed `GET` URL or CDN.

## In code

```java
@PostMapping(path = "/documents", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
ResponseEntity<DocumentView> upload(@RequestPart("file") MultipartFile file) throws IOException {
    String type = tika.detect(file.getInputStream());                     // sniff, don't trust the header
    if (!ALLOWED.contains(type)) throw new UnsupportedFileTypeException(type);
    String key = "docs/" + UUID.randomUUID();                             // never the client's filename
    try (InputStream in = file.getInputStream()) {
        s3.putObject(b -> b.bucket(bucket).key(key).contentType(type),
                     RequestBody.fromInputStream(in, file.getSize()));
    }
    return ResponseEntity.status(201).body(documents.register(key, file.getOriginalFilename(), type));
}

@PostMapping("/uploads")                                                  // large files: direct to S3
UploadTicket ticket(@Valid @RequestBody UploadRequest req) {
    String key = "videos/" + UUID.randomUUID();
    var presigned = presigner.presignPutObject(p -> p.signatureDuration(Duration.ofMinutes(10))
            .putObjectRequest(o -> o.bucket(bucket).key(key).contentType(req.contentType())));
    return new UploadTicket(key, presigned.url().toString());
}

@GetMapping("/exports/{id}")
ResponseEntity<StreamingResponseBody> export(@PathVariable String id) {
    StreamingResponseBody body = out -> exports.writeCsv(id, out);       // rows written as they're read
    return ResponseEntity.ok()
            .header(HttpHeaders.CONTENT_DISPOSITION, ContentDisposition.attachment().filename("orders.csv").build().toString())
            .contentType(MediaType.parseMediaType("text/csv"))
            .body(body);
}
```

```yaml
spring:
  servlet:
    multipart:
      max-file-size: 20MB
      max-request-size: 25MB
```

## Pitfalls & production gotchas

- **`getBytes()` on uploads** loads whole files into the heap.
- **Trusting the filename or `Content-Type`** from the client: path traversal (`../../etc/passwd`) and disguised executables.
- **Gateway body-size limits** (nginx's default 1 MB) rejecting uploads before they reach Spring, with confusing 413 errors.
- **Pre-signed URLs with long lifetimes** or without fixed content type become open upload points.
- **Serving user uploads from your own domain** with their declared type enables stored XSS; serve from a separate domain or force downloads.

## Interview angle

> **How do you handle large file uploads?** Stream them (never buffer whole files), enforce limits, and for very large files issue pre-signed URLs so clients upload directly to object storage.
>
> **What should you validate on upload?** Size, real content type from the bytes, a safe generated name, and malware scanning for files shared with others.
>
> **How do you stream a large download in Spring?** `StreamingResponseBody` or a `Resource`, or redirect to a pre-signed storage URL.

## My notes

<p class="empty">Nothing here yet.</p>

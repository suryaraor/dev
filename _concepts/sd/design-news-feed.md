---
layout: concept
track: sd
n: 17
slug: design-news-feed
title: "Worked Design: Activity Feed"
gist: "Precompute feeds on write for most users, merge at read time for accounts with huge followings, and keep feed entries small references."
layers: [client, service, db]
permalink: /sd/design-news-feed/
---

<div class="intro" markdown="1">

**New to this? Start here.**

An activity feed shows each user recent posts from people and things they follow: a social timeline, a team activity stream, a "new from brands you follow" list. The core tension is **fan-out**: when someone posts, do you push the post into every follower's feed (**fan-out on write**), or assemble each feed when it's read (**fan-out on read**)?

Fan-out on write makes reads fast (the feed is precomputed) but is expensive for accounts with millions of followers. Fan-out on read keeps writes cheap but makes every read a merge across many sources. Real systems use a **hybrid**: push for normal accounts, pull for celebrities, merged at read time.

**Words you'll meet below**

- **Fan-out on write (push)**: insert each new post into every follower's feed.
- **Fan-out on read (pull)**: gather posts from followees at read time.
- **Hybrid fan-out**: push for most, pull for high-follower accounts.
- **Feed entry**: a small reference (post id, author id, time), not the post itself.
- **Hydration**: loading full post details for feed entries.
- **Cursor pagination**: paging by a position marker.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Twitter's timeline architecture (precomputed timelines in Redis with special handling for high-follower accounts) is the well-known example; ranking with machine learning was added on top in most products.

**In this track.** Uses [estimation]({{ site.baseurl }}/sd/estimation/), [caching]({{ site.baseurl }}/sd/caching-strategies/), [async queues]({{ site.baseurl }}/sd/async-queues/), [sharding]({{ site.baseurl }}/sd/sharding/) by user, and eventual [consistency]({{ site.baseurl }}/sd/consistency-models/). Pagination follows [pagination]({{ site.baseurl }}/api/pagination-filtering/); event streaming via [Kafka]({{ site.baseurl }}/kafka/kafka-basics/).

**Where it shows up.** Social apps, collaboration tools' activity streams, notification centres, and marketplace "followed sellers" pages.

</details>

## The idea

**Requirements**: 50M DAU; each user follows ~200 accounts; feeds load in under 200 ms; new posts appear within a few seconds; some accounts have 10M followers.

**Estimates**: 5M posts/day (about 60/s); average 500 followers → 2.5B feed inserts/day (about 30,000/s) with push; feed reads 500M/day (about 6,000/s, peaks 30,000/s).

**Design**:

- **Post service** stores posts (source of truth) and emits `PostCreated`.
- **Fan-out workers** consume events and push `(postId, authorId, ts)` into followers' feed lists (Redis sorted sets or a wide-column store), capped at the latest ~800 entries.
- **Celebrity accounts** (followers above a threshold) skip fan-out; their recent posts are fetched at read time and merged.
- **Read path**: fetch the user's precomputed entries + celebrity posts → merge by time (or rank) → hydrate posts from cache → return with a cursor.
- **Inactive users** don't get fan-out; their feed is rebuilt on return.

## In code

```java
// fan-out worker
@KafkaListener(topics = "posts.created", groupId = "feed-fanout", concurrency = "16")
void fanOut(PostCreated e) {
    if (followers.count(e.authorId()) > CELEBRITY_THRESHOLD) return;       // pulled at read time instead
    for (List<String> batch : followers.activeFollowerIdsInBatches(e.authorId(), 1000)) {
        redis.executePipelined((RedisCallback<Object>) conn -> {
            for (String f : batch) {
                byte[] key = ("feed:" + f).getBytes();
                conn.zSetCommands().zAdd(key, e.createdAt().toEpochMilli(), e.postId().getBytes());
                conn.zSetCommands().zRemRange(key, 0, -801);                // keep latest 800
            }
            return null;
        });
    }
}

// read path: merge precomputed feed with celebrity posts
List<FeedItem> feed(String userId, long beforeMs, int size) {
    var pushed = feedStore.range(userId, beforeMs, size);
    var pulled = celebrityPosts.recent(follows.celebritiesOf(userId), beforeMs, size);
    return hydrate(mergeByTime(pushed, pulled, size));
}
```

## Pitfalls & production gotchas

- **Pure push** with celebrity accounts (millions of writes per post).
- **Storing full posts in every feed** instead of references.
- **Offset pagination** on fast-changing feeds (duplicates and gaps).
- **Fan-out to inactive users**, wasting most of the work.
- **Deleted or private posts** still appearing; filter at hydration.

## Interview angle

> **Fan-out on write vs read?** Write: precompute each follower's feed at post time (fast reads, expensive for big accounts). Read: assemble at request time (cheap writes, slower reads).
>
> **How do you handle accounts with millions of followers?** Skip fan-out for them and merge their recent posts into followers' feeds at read time.
>
> **What do you store in a feed?** Small references (post id, author, timestamp), hydrated from a post cache at read time.

## My notes

<p class="empty">Nothing here yet.</p>

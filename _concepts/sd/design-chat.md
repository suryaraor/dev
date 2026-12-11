---
layout: concept
track: sd
n: 18
slug: design-chat
title: "Worked Design: Real-Time Chat"
gist: "Persistent connections through gateway servers, messages stored durably with per-conversation ordering, and delivery via a routing layer plus push for offline users."
layers: [client, service, db]
permalink: /sd/design-chat/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A chat system (customer support chat, team messaging, in-app messaging) needs messages to arrive in real time, in the right order, without loss, on several devices, including for users who were offline when the message was sent. That combines persistent connections, durable storage, ordering and presence.

The usual architecture separates **connection gateways** (holding WebSocket connections) from **chat services** (validating, storing and routing messages). A message is stored first, then delivered to recipients' active connections via a routing layer, and to offline devices via push notifications. Clients sync missed messages on reconnect using per-conversation sequence numbers.

**Words you'll meet below**

- **WebSocket**: a persistent, bidirectional connection.
- **Connection gateway**: servers holding client connections.
- **Presence**: online or offline status.
- **Sequence number**: a per-conversation ordering of messages.
- **Delivery and read receipts**: acknowledgements per message.
- **Sync on reconnect**: fetching messages after the last seen sequence.
- **Push notification**: delivery to offline mobile devices via APNs or FCM.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Large messaging apps (WhatsApp with Erlang, Slack, Discord) handle millions of concurrent connections; managed services offer chat as a component. The patterns are the same at smaller scale.

**In this track.** Chat uses [load balancing]({{ site.baseurl }}/sd/load-balancing/) for long-lived connections, [ID generation]({{ site.baseurl }}/sd/id-generation/), [sharding]({{ site.baseurl }}/sd/sharding/) by conversation, and [notifications]({{ site.baseurl }}/sd/design-notifications/). Real-time transport options are in [real-time APIs]({{ site.baseurl }}/api/realtime/); Redis pub/sub in [Redis]({{ site.baseurl }}/db/redis/).

**Where it shows up.** Support chat widgets, marketplace buyer-seller messaging, team collaboration tools, and in-game chat.

</details>

## The idea

**Requirements**: one-to-one and group chats (up to 500 members); delivery under 500 ms when online; no lost messages; history on all devices; 5M concurrent connections.

**Design**:

- **Gateways**: stateless apart from connections; each holds, say, 50,000 WebSockets; a registry (Redis) maps user/device → gateway.
- **Send**: client sends `{conversationId, clientMessageId, body}`; chat service checks membership, assigns the next **sequence number** for the conversation, stores the message (partitioned by conversation id), acknowledges to the sender.
- **Deliver**: the service publishes to recipients' gateways (via the registry and a pub/sub channel per gateway); offline devices get a push notification.
- **Sync**: on reconnect, the client asks for messages after its last sequence per conversation.
- **Idempotency**: `clientMessageId` deduplicates retries.
- **Large groups**: deliver via the conversation channel rather than per-member fan-out.

## In code

```java
@Service
class ChatService {
    @Transactional
    public StoredMessage send(String senderId, SendMessage cmd) {
        if (!members.isMember(cmd.conversationId(), senderId)) throw new AccessDeniedException("not a member");
        Optional<StoredMessage> dup = messages.findByClientId(cmd.conversationId(), cmd.clientMessageId());
        if (dup.isPresent()) return dup.get();                                   // retry

        long seq = conversations.nextSequence(cmd.conversationId());           // UPDATE ... SET last_seq = last_seq + 1 RETURNING
        StoredMessage m = messages.save(StoredMessage.of(cmd, senderId, seq));
        outbox.add("MessageStored", m.conversationId(), m);                   // delivery after commit
        return m;
    }
}

// delivery worker: route to gateways or push
void deliver(StoredMessage m) {
    for (String member : members.of(m.conversationId())) {
        var devices = registry.connectedDevices(member);
        if (devices.isEmpty()) push.notify(member, m.preview());
        else devices.forEach(d -> gateways.publish(d.gatewayId(), d.deviceId(), m));
    }
}
```

## Pitfalls & production gotchas

- **Delivering before storing**, losing messages on crashes.
- **Ordering by timestamps** from clients or different servers.
- **No resync protocol**, so reconnecting clients miss messages.
- **Unbalanced gateways** after deploys (long-lived connections stay put); drain and rebalance.
- **Membership checks only in the UI**.

## Interview angle

> **How do you guarantee message order?** Assign a monotonically increasing sequence number per conversation on the server when storing the message.
>
> **How do offline users get messages?** Messages are stored durably; devices sync from their last sequence on reconnect, and push notifications alert them meanwhile.
>
> **How do you route a message to the right server?** A registry maps users' devices to gateway servers holding their connections, and the service publishes to those gateways.

## My notes

<p class="empty">Nothing here yet.</p>

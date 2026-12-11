---
layout: concept
track: agentic
n: 20
slug: agent-identity
title: "Credentials, Identity & Least Privilege for Agents"
gist: "An agent should act as a specific user with only the permissions the task needs, using short-lived credentials it never sees in plain text."
layers: [service, filter]
permalink: /agentic/agent-identity/
---

<div class="intro" markdown="1">

**New to this? Start here.**

"Which account does the agent use?" is the security question that matters most and is most often answered badly. The easy answer, one service account with broad access, means every user of the agent can reach everything that account can. The right answer is the same as for any delegated system: the agent acts **on behalf of a user**, with that user's permissions, narrowed further to what the task needs, using **short-lived, scoped credentials**.

Equally important is where the secret lives. An agent that can read a key can leak it through a bad tool call or an injection. Better designs keep secrets outside the model's reach: the tool layer or a vault injects them into outbound requests, and the agent only ever sees a placeholder.

**Words you'll meet below**

**Words you'll meet below**

- **Delegated access**: the agent acting with the user's identity and consent, usually via OAuth.
- **Scope**: the narrow set of permissions a token grants.
- **Short-lived credential**: a token that expires in minutes or hours.
- **Vault / credential injection**: secrets added to outbound requests outside the agent's view.
- **Agent identity**: a distinct principal for the agent, so its actions are attributable.
- **Audit trail**: a record of who, which agent, which tool and which data.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** OAuth was designed so that third-party apps could act for users without their passwords. Agents are the newest kind of third-party app, and the same delegation, scoping and audit principles apply, now with a model choosing the calls.

**In this track.** OAuth basics are in ({{ site.baseurl }}/sec/oauth2/) and secrets in ({{ site.baseurl }}/sec/secrets-management/); the threat model is ({{ site.baseurl }}/agentic/agent-security/); remote MCP servers that act per user are ({{ site.baseurl }}/claude/mcp-claude/); vaults in a hosted agent platform are ({{ site.baseurl }}/claude/managed-agents/).

**Where it shows up.** Assistants with access to mail, calendars and documents, internal data agents, MCP servers and CI agents with repository tokens.

</details>

## The idea

- **Act as the user, not as the system**: propagate the end user's identity to every tool call.
- **Narrow scopes per task**: read-only unless the task writes; one repository, not the organisation.
- **Short-lived tokens**, refreshed by the platform, revoked when the run ends.
- **Keep secrets out of prompts, files and environment** the agent can read; inject them at the tool or network layer.
- **Give the agent its own identity marker** in audit logs: "agent X on behalf of user Y".
- **Authorise in the tool**, not in the prompt: the tool checks the user may do this, every time.

## In code

```java
// every tool call carries the end user's identity; the tool authorises, the token is scoped and short-lived
String execute(FindInvoices f, AgentRun run) {
    UserPrincipal user = run.onBehalfOf();                         // the human, not the agent
    if (!authz.can(user, "invoices:read", f.customerId()))
        return "Error: you do not have access to customer " + f.customerId() + ".";
    var token = tokens.exchange(user, Set.of("invoices:read"), Duration.ofMinutes(10));   // scoped, short-lived
    var invoices = billingClient.withToken(token).find(f.customerId(), f.month());
    audit.log(run.agentId(), user.id(), "find_invoices", f.customerId());
    return summarize(invoices);
}
```

## Pitfalls & production gotchas

- **One powerful service account** behind every agent request.
- **API keys in the system prompt** or in files inside the agent's workspace.
- **Long-lived tokens** that stay valid after the run.
- **Authorisation left to the model** ("only show the user their own data").
- **Audit logs that cannot tell an agent's actions from the user's.**

## Interview angle

> **Which identity should an agent use?** The end user's, via delegated access, narrowed to the scopes the task needs.
>
> **Why should the agent never see raw secrets?** Anything it can read it can leak through a tool call or injection; inject credentials outside its view.
>
> **Where is authorisation enforced in an agent system?** In each tool, on every call, against the user the agent acts for.

## My notes

<p class="empty">Nothing here yet.</p>

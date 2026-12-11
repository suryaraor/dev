---
layout: concept
track: agentic
n: 9
slug: human-in-the-loop
title: "Human in the Loop: Approvals & Checkpoints"
gist: "Agents propose, people approve what is risky: gate irreversible actions, pause for decisions only a person can make, and make review fast."
layers: [service, client]
permalink: /agentic/human-in-the-loop/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Full autonomy is rarely the goal. A refund agent can look up orders and draft a reply on its own, but issuing a large refund should wait for a person. A coding agent can edit and test freely in a branch, but merging is a human decision. **Human in the loop** means designing where the agent stops and asks, what it shows the person, and how the answer flows back.

The guiding principle is **reversibility**: actions that are easy to undo can run freely; actions that are hard to undo (sending messages, moving money, deleting data, deploying) need an approval. The approval should be on the action itself, and showing a clear summary makes approving quick and meaningful.

**Words you'll meet below**

**Words you'll meet below**

- **Approval gate**: a point where an action waits for a person's decision.
- **Reversibility**: how easily an action can be undone; the main criterion for gating.
- **Confirmation payload**: what the person sees: the action, its arguments, the agent's reason.
- **Escalation**: handing the case to a person when the agent is unsure or out of scope.
- **Approval fatigue**: people approving without reading because they are asked too often.
- **Durable pause**: saving the agent's state so it can resume hours later after approval.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Agent failures in production have mostly been actions, not words: an email sent, a record deleted, a command run in the wrong place. Gating the few irreversible actions removes most of that risk while keeping the agent useful.

**In this track.** Making risky actions into dedicated, gateable tools is ({{ site.baseurl }}/agentic/tool-design/); the threat side is ({{ site.baseurl }}/agentic/agent-security/); Claude Code's permission model is ({{ site.baseurl }}/claude/claude-code-permissions/).

**Where it shows up.** Customer service actions, finance and HR workflows, infrastructure agents and coding agents that push or deploy.

</details>

## The idea

- **Gate by consequence**: irreversible, external, financial or high-volume actions need approval.
- **Gate the tool call, not the conversation**: the approval names the exact action and arguments.
- **Show why**: the agent's one-line reason and the relevant facts next to the approve button.
- **Escalate on uncertainty**: give the agent a tool to hand over to a person, and reward its use.
- **Pause durably**: persist state so a decision can come later without losing work.
- **Keep prompts rare** so each one gets attention; pre-approve the routine.

## In code

```java
// a tool that never acts directly: it creates an approval request
@JsonClassDescription("Issue a refund. Refunds over 100 USD wait for a supervisor's approval.")
record IssueRefund(String orderId, BigDecimal amount, String reason) {}

String execute(IssueRefund r, AgentRun run) {
    if (r.amount().compareTo(new BigDecimal("100")) <= 0) {
        return refunds.issue(r.orderId(), r.amount(), r.reason()).summary();
    }
    var ticket = approvals.request(run.id(), "Refund %s USD on %s".formatted(r.amount(), r.orderId()),
                                   r.reason(), r);
    run.suspendUntil(ticket);                 // state saved; resumes when a supervisor decides
    return "Refund submitted for supervisor approval (" + ticket.id() + "). Tell the customer it is pending.";
}
```

## Pitfalls & production gotchas

- **Approving every step**, leading to fatigue and rubber-stamping.
- **Approvals without context**: an ID and a button, nothing to judge by.
- **Gates enforced only by the prompt** ("ask before refunding"), which the model may skip.
- **In-memory waiting** that loses the agent's state when a pod restarts.
- **No escalation path**, so a confused agent improvises.

## Interview angle

> **Which agent actions need human approval?** Those that are hard to undo or affect others: payments, external messages, deletions, deployments.
>
> **Why enforce approvals in code rather than the prompt?** Prompts are followed most of the time; a gate in the tool is enforced every time.
>
> **What makes an approval request good?** The exact action and arguments, the agent's reason and the relevant facts, presented rarely enough to be read.

## My notes

<p class="empty">Nothing here yet.</p>

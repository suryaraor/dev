---
layout: concept
track: claude
n: 21
slug: managed-agents
title: "Claude Managed Agents"
gist: "Anthropic runs the agent loop and a sandbox per session; you define a versioned agent once, start sessions, and stream their events."
layers: [service, container]
permalink: /claude/managed-agents/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Hosting an agent means more than calling a model: you need a loop, a sandbox where its tools run, session state, credentials, scheduling and observability. **Claude Managed Agents** (in beta) provides all of that as a service. You create an **agent** (model, system prompt, tools, skills, MCP servers) once, define an **environment** (the container and its network rules), and start **sessions** that run the agent and stream events back.

Agents are versioned: changing the prompt or tools creates a new version, running sessions keep theirs, and you can roll back. Secrets go into **vaults** and are injected at the network edge, so the sandbox never sees the raw key. For a Java team it turns "build and operate an agent platform" into a few API calls from the Java SDK.

**Words you'll meet below**

**Words you'll meet below**

- **Agent**: a stored, versioned configuration of model, prompt, tools and skills.
- **Environment**: the sandbox definition, including networking limits.
- **Session**: one run of an agent in its own container, with an event stream.
- **Events**: messages, tool calls, approvals and status updates streamed from a session.
- **Vault**: stored credentials that the platform substitutes on outbound requests.
- **Permission policy**: whether each tool call runs automatically or waits for approval.
- **Outcome**: a deliverable plus a rubric that a grader checks the agent against.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Most teams that built agents ended up rebuilding the same platform: a job runner, sandboxes, logs and secret handling. Managed Agents is that platform, offered so the team can concentrate on the agent's job.

**In this track.** The self-hosted alternative is ({{ site.baseurl }}/claude/agent-sdk/); credentials and least privilege are ({{ site.baseurl }}/agentic/agent-identity/); grading deliverables is ({{ site.baseurl }}/agentic/evaluator-optimizer/).

**Where it shows up.** Scheduled report agents, code-maintenance agents working on mounted repositories, research agents and long-running background tasks.

</details>

## The idea

- **Create the agent once, start sessions per run**: never create agents in the request path.
- **Manage agent definitions as versioned files** and sync them, so changes are reviewed.
- **Limit networking** to the hosts the job needs, and switch web tools off unless the job needs the web.
- **Put credentials in vaults**, not in prompts or environment files inside the sandbox.
- **Use approval policies** for actions that are hard to undo.
- **Give one-deliverable jobs an outcome and a rubric**, so a grader checks the work before it finishes.

## In code

```java
var env = client.beta().environments().create(EnvironmentCreateParams.builder()
    .name("reports-env")
    .config(BetaCloudConfigParams.builder()
        .networking(BetaLimitedNetworkParams.builder().allowPackageManagers(true).build())
        .build())
    .build());

var agent = client.beta().agents().create(AgentCreateParams.builder()      // once, at setup
    .name("Weekly SLO report")
    .model(BetaManagedAgentsModel.of("claude-opus-5-5"))
    .system("Build the weekly SLO report from the CSV exports in /mnt/data. Output report.md.")
    .addTool(BetaManagedAgentsAgentToolset20260401Params.builder()
        .defaultConfig(BetaManagedAgentsAgentToolsetDefaultConfigParams.builder()
            .permissionPolicy(BetaManagedAgentsAutoPolicy.builder().build()).build())
        .addConfig(BetaManagedAgentsWebSearchToolConfigParams.builder().enabled(false).build())
        .addConfig(BetaManagedAgentsWebFetchToolConfigParams.builder().enabled(false).build())
        .build())
    .build());

var session = client.beta().sessions().create(SessionCreateParams.builder()  // every run
    .agent(BetaManagedAgentsAgentParams.builder().id(agent.id()).version(agent.version()).build())
    .environmentId(env.id())
    .build());
```

## Pitfalls & production gotchas

- **Creating a new agent on every request** instead of reusing a stored, versioned one.
- **Open networking and web tools** for a job that only reads mounted files.
- **Secrets in the system prompt** or copied into the container.
- **Auto-approving destructive custom tools.**
- **No budget or outcome** on long sessions, so cost and "done" are undefined.

## Interview angle

> **What does Managed Agents host that the Messages API does not?** The agent loop and a per-session sandbox, plus versioned agent definitions, sessions, event streams and vaults.
>
> **Why are agents versioned?** So you can change prompts and tools without breaking running sessions, and roll back.
>
> **How are credentials kept away from the agent?** Vaults store them and the platform substitutes them on outbound requests, so the sandbox holds only placeholders.

## My notes

<p class="empty">Nothing here yet.</p>

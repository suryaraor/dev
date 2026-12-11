---
layout: concept
track: agentic
n: 3
slug: tool-design
title: "Designing Tools for Agents"
gist: "Tools are the agent's interface to your system: few, well-named, task-shaped, with clear descriptions, compact results and errors that explain what to do next."
layers: [service, controller]
permalink: /agentic/tool-design/
---

<div class="intro" markdown="1">

**New to this? Start here.**

A model can only be as good as the tools it is given. Tool design is interface design for a new kind of user: one that reads every description literally, has limited memory, cannot see your source code, and will happily call the wrong thing if the names are ambiguous. Anthropic calls this the **agent-computer interface**, and recommends putting as much care into it as into a human UI.

Good agent tools match tasks, not database tables. `schedule_meeting` beats `list_calendars`, `get_free_busy` and `create_event` used in sequence. They return what the model needs to decide its next step, in compact form, and their errors say how to fix the call.

**Words you'll meet below**

**Words you'll meet below**

- **Agent-computer interface (ACI)**: the tools, their descriptions and their results, seen from the model's side.
- **Tool description**: the text the model reads to decide when and how to use a tool.
- **Task-shaped tool**: one call per meaningful action, not per low-level API.
- **Response shaping**: returning concise, relevant fields instead of raw payloads.
- **Actionable error**: an error message that tells the model what to change.
- **Bash vs dedicated tool**: broad power versus a typed action your harness can gate.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Early agents were given hundreds of thin API wrappers and struggled. Fewer, richer tools with good descriptions consistently do better, the same way a good SDK beats raw HTTP for people.

**In this track.** The loop that calls tools is ({{ site.baseurl }}/agentic/agent-loop/); scaling to many tools is in ({{ site.baseurl }}/claude/tool-search/); exposing tools over MCP is ({{ site.baseurl }}/claude/mcp-claude/); guaranteed argument shapes are ({{ site.baseurl }}/claude/structured-outputs/).

**Where it shows up.** Every agent, and especially MCP servers shared across many clients.

</details>

## The idea

- **Fewer, task-shaped tools**: merge calls that are always used together.
- **Descriptions like documentation for a new hire**: what it does, when to use it, when not to, what the inputs mean, examples.
- **Unambiguous names and parameters**: `customer_email`, not `id`; namespaced names when there are many tools.
- **Compact results**: the fields that matter, IDs the next tool needs, pagination for long lists.
- **Errors that guide**: "No order 123 for this customer; use find_orders to list valid IDs".
- **Dedicated tools for actions you must gate** (payments, emails, deletes); broad tools such as bash for exploration in a sandbox.
- **Test tools with the model**: run real tasks, read the transcripts, fix descriptions where it stumbles.

## In code

```java
// task-shaped: one tool that does what the user actually asks for
@JsonClassDescription("""
    Reschedule an existing appointment for the current customer to a new time slot.
    Use after the customer has chosen a slot from find_available_slots.
    Do not use to book a new appointment; use book_appointment for that.""")
record RescheduleAppointment(
    @JsonPropertyDescription("Appointment ID from list_my_appointments, e.g. APT-20931") String appointmentId,
    @JsonPropertyDescription("Slot ID from find_available_slots, e.g. SLOT-2026-12-14T10:30") String slotId
) {}

String execute(RescheduleAppointment a) {
    var appt = appointments.findForCustomer(currentCustomer(), a.appointmentId());
    if (appt.isEmpty())
        return "Error: no appointment " + a.appointmentId() + " for this customer. Call list_my_appointments.";
    var moved = scheduler.reschedule(appt.get(), a.slotId());
    return "Rescheduled %s to %s. Confirmation sent to %s.".formatted(moved.id(), moved.start(), moved.email());
}
```

## Pitfalls & production gotchas

- **One tool per REST endpoint**, forcing long fragile chains of calls.
- **Descriptions of three words** that leave the model guessing.
- **Raw JSON payloads** with fifty irrelevant fields filling the context.
- **Opaque errors** ("400 Bad Request") the model cannot act on.
- **Tools that act with more permission than the user has.**

## Interview angle

> **What makes a good tool for an agent?** A task-shaped action with a clear name and description, typed inputs, compact results and actionable errors.
>
> **Why not expose every API endpoint as a tool?** Too many thin tools confuse the model, cost context and require long call chains; fewer task-level tools work better.
>
> **When should an action be a dedicated tool instead of a shell command?** When it must be gated, audited or rendered: payments, messages, deletions.

## My notes

<p class="empty">Nothing here yet.</p>

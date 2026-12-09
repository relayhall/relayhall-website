---
title: "Tasks"
summary: "Task overview, Agent Sessions & Spend calculation (wall-clock vs summed), and disclosure boundaries."
section: "reference"
sourcePath: "docs/tasks.md"
order: 20
---

Tasks are the core unit of planned work on RelayHall. For lifecycle states,
automated verification, execution profiles, and options, see:

- [Task Orchestration](https://github.com/relayhall/relayhall/blob/main/docs/task-orchestration.md) — status flow, review handoff,
  Task Role Model boundaries, and Verifier checks
- [Task Elements](https://github.com/relayhall/relayhall/blob/main/docs/task-elements.md) — core fields vs composed elements
- [Task Execution Options](https://github.com/relayhall/relayhall/blob/main/docs/task-execution-options.md) — connector option slots
- [Execution Profiles](https://github.com/relayhall/relayhall/blob/main/docs/execution-profiles.md) — role profiles and authority

<a id="agent-sessions-spend"></a>

## Agent Sessions & Spend

Every Task page shows linked agent and MCP sessions (`GET /tasks/:id/sessions`
and `GET /tasks/session-activity`, see
[Observability](https://github.com/relayhall/relayhall/blob/main/docs/observability.md#sessions-on-a-task-telemetry-design-v3-migration-201)):

- **Wall-clock time:** Spans from the earliest linked session start to the most
  recent session activity, counting overlapping work once.
- **Summed session duration:** Adds each individual linked session's active span,
  so concurrent runs add together.
- **Cost basis:** Labels whether reported cost comes directly from the provider
  telemetry envelope or an estimated model-rate calculation.
- **Disclosure boundaries:** Sessions belonging to other Accounts never appear on
  your Task view; within your own Account, Connector names, models, and token
  details require `services:read`.

---
name: decomposition
description: "Use when converting a discovered task into a StepWise PLAN.md with Mermaid flowchart nodes and staged v1, v2, vN increments."
user-invocable: false
---

# Decomposition Skill

## Goal

Create `.stepwise/PLAN.md` as the source of truth before implementation starts.

## Rules

- `v1` is the walking skeleton: the smallest runnable or inspectable path through the idea.
- Each later version adds exactly one capability when practical.
- Use `atomic-bundle` only for up to `atomic_bundle_max` tightly coupled functions in one file.
- Respect `max_versions` from `.stepwise/config.toml`.
- Every version row must map to one Mermaid node.

## PLAN.md Requirements

Use `.stepwise/templates/PLAN.template.md` and include:

1. Task mode: `greenfield`, `extend`, or `refactor`.
2. Mermaid flowchart.
3. Version table with `Version`, `Title`, `Flowchart node`, `Scope`, `Status`, and `Atomic bundle` columns.
4. Alignment checklist.
5. Risks and deliberately omitted work.

## Alignment

After writing `.stepwise/PLAN.md`, stop and ask for approval of the flowchart and version split. Do not write implementation code until the developer approves.

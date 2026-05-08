---
name: discovery
description: "Use when starting StepWise work: classify greenfield, extend, or refactor tasks and gather just enough context before decomposition."
user-invocable: false
---

# Discovery Skill

## Goal

Classify the request and gather enough context to create a useful flowchart without starting implementation.

## Procedure

1. Classify the task as `greenfield`, `extend`, or `refactor`.
2. Ask at most three clarifying questions only when the next step would otherwise be ambiguous.
3. Read relevant files for `extend` and `refactor` tasks before proposing the plan.
4. Summarize the discovered context in `.stepwise/JOURNAL.md` once `.stepwise/` exists.

## Branches

### Greenfield

- Confirm the intended user, input/output shape, and acceptance criteria.
- Skip broad repository search unless the user points to existing code.

### Extend

- Locate the insertion point.
- Identify directly affected files and call sites.
- Summarize any public API or compatibility constraints.

### Refactor

- Describe the current behavior before proposing changes.
- Produce an as-is Mermaid sketch and a to-be Mermaid sketch.
- Keep behavior-preserving work separate from behavior changes.

## Output

End discovery with a concise context summary and move to decomposition. Do not edit product code in discovery.

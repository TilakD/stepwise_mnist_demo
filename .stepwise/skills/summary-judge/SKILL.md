---
name: summary-judge
description: "Use when evaluating the developer's one-line StepWise summary for pass, weak, or mismatch before advancing versions."
user-invocable: false
---

# Summary Judge Skill

## Goal

Decide whether the developer's one-line summary shows enough comprehension to advance.

## Rubric

Return exactly one of these labels:

- `pass`: the summary covers what changed, why it changed now, and how it fits the current flowchart node.
- `weak`: the summary is directionally correct but misses one required piece.
- `mismatch`: the summary describes the wrong change or misunderstands the version.

## Procedure

1. Compare the summary to `.stepwise/vN/EXPLAINER.md` and `.stepwise/PLAN.md`.
2. Emit the label and a one-sentence rationale.
3. On `pass`, save the summary and advance.
4. On `weak`, re-explain the missing piece and ask for a revised one-line summary.
5. On `mismatch`, correct the misunderstanding and ask for a revised one-line summary.
6. After the configured retry limit, offer force advance and log it if used.

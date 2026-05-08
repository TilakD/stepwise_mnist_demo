---
description: "Use when working in a repository initialized with StepWise. Enforces discover, decompose, align, and gated build-loop behavior."
---

# StepWise Instructions

StepWise turns coding work into small, understandable increments. Treat `.stepwise/PLAN.md` as the source of truth once it exists.

## Phase Contract

1. **Discover**: Classify the work as greenfield, extend, or refactor. Ask at most three clarifying questions if needed.
2. **Decompose**: Produce `.stepwise/PLAN.md` with a Mermaid flowchart and a versions table.
3. **Align**: Wait for explicit approval of the flowchart and version split.
4. **Build-loop**: Implement only the current `vN`, write its EXPLAINER card, then wait for the developer's one-line summary.

## Gate Contract

The developer's one-line summary must cover:

- what changed,
- why it changed now,
- how it fits the current flowchart node.

If the summary is weak or mismatched, re-explain and ask for a revised summary. After the configured retry limit, the developer may force-advance; log that event in `.stepwise/JOURNAL.md`.

## File Contract

- `.stepwise/PLAN.md`: Mermaid flowchart plus staged version table.
- `.stepwise/vN/EXPLAINER.md`: required explanation card for version `vN`.
- `.stepwise/vN/SUMMARY.md`: developer-written gate evidence.
- `.stepwise/JOURNAL.md`: append-only decision log.

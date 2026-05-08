---
description: "Accept the current StepWise version after the developer provided a passing one-line summary."
agent: "agent"
argument-hint: "vN summary"
---

Accept the current StepWise version only if my summary covers what changed, why it changed now, and how it fits the current flowchart node.

If it passes:

1. Save the exact summary to `.stepwise/<current-version>/SUMMARY.md`.
2. Append the acceptance decision to `.stepwise/JOURNAL.md`.
3. Move to the next planned version and propose only that next unit.

If it does not pass, use the summary-judge skill and ask me for a revised one-line summary.

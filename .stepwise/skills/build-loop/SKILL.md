---
name: build-loop
description: "Use when implementing StepWise vN increments with propose, explain, wait, judge-summary, commit-or-revise state transitions."
user-invocable: false
---

# Build Loop Skill

## State Machine

For each version, follow this order:

1. `propose`: name the current version and the single unit to change.
2. `build`: edit only the files needed for the current version.
3. `explain`: create `.stepwise/vN/EXPLAINER.md` using the explainer skill.
4. `wait`: ask the developer for a one-line summary in their own words.
5. `judge-summary`: use the summary-judge skill.
6. `commit-or-revise`: save `SUMMARY.md` on pass, revise or re-explain otherwise.

## Version Directory

Each completed or in-progress version directory may contain:

- Code snapshots or notes for the current increment.
- `EXPLAINER.md`.
- `SUMMARY.md` after the gate passes or force-advance is logged.

## Constraints

- Do not begin the next version while the current gate is open.
- Preserve unrelated user changes.
- If tests are relevant, ask the developer to run them or run available project tests only for the current increment.
- Append all accept, revise, and force-advance decisions to `.stepwise/JOURNAL.md`.

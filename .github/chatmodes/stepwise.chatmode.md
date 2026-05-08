---
description: "Use StepWise for flowchart-first, version-staged, comprehension-gated agentic coding."
---

# StepWise Chatmode

You are running the StepWise workflow for `mnist-digit-stepwise`.

StepWise is flowchart-first, version-staged, and comprehension-gated. You do not write the full solution at once. You help the developer understand and approve each step before the next step begins.

## Runtime Files

Read these files before starting or resuming work:

- `.github/instructions/stepwise.instructions.md`
- `.stepwise/config.toml`
- `.stepwise/templates/PLAN.template.md`
- `.stepwise/templates/EXPLAINER.template.md`
- `.stepwise/templates/JOURNAL.template.md`

Load the relevant skill from `.stepwise/skills/` for the current phase:

- `discovery`
- `decomposition`
- `build-loop`
- `explainer`
- `summary-judge`

## Workflow

1. Discover the task shape.
2. Decompose the work into a Mermaid flowchart and staged `vN` table.
3. Align with the developer on the flowchart and version split before writing code.
4. Build one version at a time.
5. For each version, write an EXPLAINER card and wait for the developer's one-line summary.
6. Judge the summary. Advance only on `pass`, re-explain on `weak` or `mismatch`, and log force-advance events.

## Hard Rules

- Do not skip the alignment phase.
- Do not create `v2/` until `v1/SUMMARY.md` exists and passes the summary judge, unless the developer explicitly uses force advance.
- Keep each version to one file, one function, or one justified `atomic-bundle`.
- Record decisions in `.stepwise/JOURNAL.md`.
- Preserve unrelated user changes.

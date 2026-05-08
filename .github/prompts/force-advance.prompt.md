---
description: "Force-advance a StepWise version after summary-judge retries are exhausted."
agent: "agent"
argument-hint: "reason for force advance"
---

Force-advance the current StepWise version only if the configured summary-judge retries are exhausted or I explicitly accept the risk.

Before advancing:

1. Restate what summary requirement was not satisfied.
2. Ask for a one-sentence reason for force advance if I did not provide one.
3. Append the force-advance event and reason to `.stepwise/JOURNAL.md`.
4. Create or update `.stepwise/<current-version>/SUMMARY.md` with the force-advance note.
5. Move to the next planned version.

---
description: Show the current stage, gates passed and the next step, in 5 lines.
argument-hint: [project-name]
---

Show the status of project `$ARGUMENTS` (if empty, the name in `.active-project`). Read only: write nothing, run no agent.

Say first, in one line (not counted in the 5): "Checking where the project is. Nothing changes."

1. Read `projects/<project>/log.md` and check which stage files exist and whether they start with `STALE`.
2. Use the stage table in `.claude/commands/pm-next.md` to find the first stage that is not done.
3. For each gate 0 to 3, take the latest line: `APPROVED`, `REVOKED` or not yet. Also list redesigns approved.
4. Answer in 5 lines at most:
   - Project: `<name>`
   - Stage: current stage number and name, and what is stale if anything
   - Gates: `0 ✓  1 ✓  2 –  3 –` (✓ approved, – not approved)
   - Design path: A, B or not chosen
   - Next: the one command to run (`/pm-next`, or `/pm-approve N`)

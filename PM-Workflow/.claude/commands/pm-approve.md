---
description: The only way to approve a gate. Shows what is being approved, asks to confirm, then writes the gate line.
argument-hint: <0-3 | redesign N> [note]
---

Approve: `$ARGUMENTS`. Act on the project in `.active-project`.

Only this command writes approval lines. Never approve unless the human confirms in this session.

## Steps
1. Parse the arguments: a gate number 0 to 3, or `redesign N`. Anything else: stop and show the usage.
2. Find what is being approved, and check it exists and does not start with `STALE`. If not, stop and say so.

| Approves | File to show | Extra check |
|---|---|---|
| Gate 0 | `02-context.md` (problem, goal, metrics) | none |
| Gate 1 | `03-options.md` | must name one option. Note `2` or `option 2` becomes `option 2`. If missing, ask which option. |
| Gate 2 | `04-prd.md` | none |
| Gate 3 | `08-qa.md` | first verdict must be `QA: PASS`. If FAIL, warn clearly and ask again. |
| redesign N | `redesign-N-plan.md` (Apply result) | plan must have no `BLOCKED` section, Gate 3 must be approved, and Apply result must be filled in |

3. Show the human a short summary of the file. Ask: "Confirm: approve <gate>? (yes/no)". Wait.
4. On no: log nothing, stop.
5. On yes, write the line. The note defaults to `approved by human` if none was given.
   - Gate: `python .claude/scripts/pm_write.py gate <N> approved "<note>"`
   - Redesign: `python .claude/scripts/pm_write.py redesign <N> approved "<note>"`
6. If `pm_write.py` prints an error, show it and stop.
7. Commit: `git -C projects add -A` then `git -C projects commit -m "<project>: gate <N> approved"` (for redesign: `<project>: redesign <N> approved`).
8. Tell the human the next step: `/pm-next`.

Do not use the long dash character `—` inside the note.

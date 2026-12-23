---
description: The only way to approve a gate. Shows what is being approved, asks to confirm, then writes the gate line.
argument-hint: <0-3 | redesign N> [note]
---

Approve: `$ARGUMENTS`. Act on the project in `.active-project`.

Only this command writes approval lines. Never approve unless the human confirms in this session.

**Say first (what to expect), before anything else:**
- What happens: I check the file, settle open questions with you, then record your approval.
- You do: answer the questions and say yes or no.
- You get: the gate recorded, so the next stage can run.

## Steps
1. Parse the arguments: a gate number 0 to 3, or `redesign N`. Anything else: stop and show the usage.
2. Find what is being approved, and check it exists and does not start with `STALE`. If not, stop and say so.

| Approves | File to show | Extra check |
|---|---|---|
| Gate 0 | `02-context.md` (problem, goal, metrics) | every `Answer:` in `02-challenge.md` is filled in, or it says `No strong objections.` If not, stop: run `/pm-next`. |
| Gate 1 | `03-options.md` | must name one option. Note `2` or `option 2` becomes `option 2`. If missing, ask which option. |
| Gate 2 | `04-prd.md` | same check on `04-challenge.md` |
| Gate 3 | `08-qa.md` | first verdict must be `QA: PASS`. If FAIL, warn clearly and ask again. Then ask "Did you try it?" (see below). |
| redesign N | `redesign-N-plan.md` (Apply result) | plan must have no `BLOCKED` section, Gate 3 must be approved, and Apply result must be filled in |

3. Run `python .claude/scripts/pm_write.py check <file>` (gates only). If it lists open questions, follow "Settle open questions" below, then run it again.
4. Show the human a short summary of the file. Ask: "Confirm: approve <gate>? (yes/no)". Wait.
5. On no: log nothing, stop.
6. On yes, write the line. The note defaults to `approved by human` if none was given.
   - Gate: `python .claude/scripts/pm_write.py gate <N> approved "<note>"`
   - Redesign: `python .claude/scripts/pm_write.py redesign <N> approved "<note>"`
7. If `pm_write.py` prints an error, show it and stop.
8. Commit: `git -C projects add -A` then `git -C projects commit -m "<project>: gate <N> approved"` (for redesign: `<project>: redesign <N> approved`).
9. Tell the human the next step: `/pm-next`.

## Did you try it? (Gate 3 only)
Do this before step 4.
1. If the log has a `TRIED:` line after the last `STAGE 8: DONE` line, show it and ask "Anything else that felt wrong?" Otherwise ask "Did you try it? What felt wrong?"
2. Not tried: suggest `/pm-run` and stop. If the human wants to approve without trying, say that nobody but QA has used the app, and continue.
3. Log a new answer in their words: `python .claude/scripts/pm_write.py log "TRIED: <answer>"`.
4. If something felt wrong, name the way to fix it and let the human choose: approve now, or fix first.
   - How it looks, or where a button is: approve, then `/pm-redesign`.
   - It does not do what the PRD says: `/pm-back 7 <what>`.
   - It should do something else: `/pm-back 4 <what>`.

## Settle open questions
Also used by `/pm-next`. Ask **one question at a time**, in plain words. The human picks:
1. **Answer it:** replace the `[open question]` tag with the answer.
2. **Accept a guess:** say your guess. If accepted, write it with `[assumption]` in place of the tag.
3. **Move it:** replace the tag with `[later: stage N]`, where N is a stage that has not run yet (0 to 9). Stage N will not start until it is settled.

Never pick for the human. Edit only the lines of those questions (this is the one allowed edit to a stage file outside its agent, even if approved). If an answer changes anything else in an approved file, suggest `/pm-back`. Then log `QUESTIONS SETTLED: <file>` with `pm_write.py log`.

Do not use the long dash character `—` inside the note.

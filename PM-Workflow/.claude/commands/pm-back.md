---
description: Go back to an earlier stage. Marks later stage files STALE, revokes later gates, then reruns the stage.
argument-hint: <stage 0-9> [reason]
---

Go back to stage `$ARGUMENTS` (first word = stage number, the rest = reason). Act on the project in `.active-project`.

**Say first (what to expect), before anything else:**
- What happens: I mark later work as out of date, then rerun the stage you chose.
- You do: confirm with yes or no.
- You get: a fresh stage file. Later stages need to run again.

## Steps
1. If the stage is not 0 to 9, stop and show the usage. If there is no reason, ask the human for one.
2. Read `log.md` and find the gates that are currently approved (latest line per gate says `APPROVED`).
3. Show the human what will happen and ask "Confirm go back to stage N? (yes/no)":
   - stage files after N that will be marked `STALE`;
   - gates that will be revoked.
4. On yes:
   1. `python .claude/scripts/pm_write.py log "BACK to stage N — <reason>"`
   2. For every later stage file that exists, mark it: `python .claude/scripts/pm_write.py stale <file>`.
      Later files by stage: 1 `01-research.md`; 2 `02-why-chain.md`, `02-context.md`, `02-challenge.md`; 3 `03-options.md`; 4 `04-prd.md`, `04-challenge.md`; 5 `05-api-contract.md`; 6 `06-design.md`, `06-design-prompt.md`, `06-sample.html`; 7 `07-build-notes.md`; 8 `08-qa.md`; 9 `09-tech-stack.md`. Mark files of stages **after** N only. Also mark any `redesign-N-plan.md` and `redesign-N-sample.html` if N is 8 or lower, since the app changed under it.
   3. Revoke every approved gate that comes after stage N: Gate 0 follows stage 2, Gate 1 follows stage 3, Gate 2 follows stage 4, Gate 3 follows stage 8. A gate is revoked when N is at or before its stage. For each: `python .claude/scripts/pm_write.py gate <G> revoked "<reason>"`. Revoked lines never edit old lines; the latest line wins.
   4. Commit: `git -C projects add -A` then `git -C projects commit -m "<project>: back to stage N"`.
5. Rerun stage N, following the `/pm-next` procedure for that stage (including the discussion for stage 2, started fresh, the challenge for stages 2 and 4, the app list for stage 5, the sample screen for stage 6, or the brief questions for stage 0, which overwrite the old file). The stage file must end up without a `STALE` line. The agent rewrites it in full. Give the agent the reason in its prompt. For stage 7, tell the dev agents to keep the existing code and change only what the reason needs.
6. Say which later stages are stale and which gates were revoked. End with one next action: `/pm-approve N` if the rerun stage has a gate, else `/pm-next`.

## Rules
- Never delete or edit a log line. Never edit a gate line.
- Writes to the log, gates and `STALE` marks go only through `pm_write.py`.
- Never run a rollback. If something breaks, suggest `git -C projects reset --hard <commit>` and let the human run it.

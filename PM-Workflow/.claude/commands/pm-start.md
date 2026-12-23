---
description: Start a new PM project. Creates the project folder and saves the brief.
argument-hint: <project-name>
---

Start project `$ARGUMENTS`. This command talks to the human; agents do not.

**Say first (what to expect), before anything else:**
- What happens: I create the project folder and ask you for the brief.
- You do: answer four short questions, one at a time, in your own words.
- You get: `00-brief.md`, saved and committed.

## Steps
1. The name must match `[A-Za-z0-9][A-Za-z0-9_-]*`. If empty or bad, stop and ask for a name.
2. **First run only:** if `projects/.git` is missing, run `git init projects`. Then create `projects/.gitignore` with `node_modules/`, `.venv/`, `*.db`, `__pycache__/`, `test-results/`, `playwright-report/`, `.env`, `.env.local`, `.run` (if missing).
3. If `projects/owner-profile.md` is missing, copy `templates/owner-profile.md` to it. If `projects/lessons.md` is missing, copy `templates/lessons.md` to it. Never overwrite either.
4. If `projects/<name>/` already exists: **stop and warn** the human. Do not touch anything.
5. Create `projects/<name>/` with `app/frontend/stitch-export/`, `app/frontend/redesign-input/` and `app/backend/`. Create `log.md` from `templates/log.md` (replace `<project-name>`).
6. Write `<name>` into `.active-project`.
7. Ask the human for the brief, **one question at a time**, waiting for each answer. Follow `templates/brief.md`: the problem in their words, who has it, what good looks like, limits. Give a short example with each question. Fix spelling when you save; meaning and wording stay theirs.
8. Save the answers to `projects/<name>/00-brief.md` from `templates/brief.md`.
9. Log: `python .claude/scripts/pm_write.py --project <name> log "STAGE 0: DONE — brief saved"`.
10. Commit: `git -C projects add -A` then `git -C projects commit -m "<name>: stage 0 done"`.
11. Tell the human the next step: `/pm-next`.

## Rules
- Write the log only through `pm_write.py`.
- If a step fails halfway, say which step, and suggest `git -C projects reset --hard <commit>` or deleting the new folder. The human runs it. Never run a rollback yourself.

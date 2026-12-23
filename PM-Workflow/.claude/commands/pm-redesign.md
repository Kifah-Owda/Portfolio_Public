---
description: Redesign a working app's frontend without restarting the workflow. Needs Gate 3 approved.
argument-hint: [project-name]
---

Redesign the frontend of project `$ARGUMENTS` (if empty, the name in `.active-project`). Work from `projects/<project>/`.

Do **not** restart the PM workflow. Do not rerun research, context, ideation, PRD writing or backend development.

**Say first (what to expect), before anything else:**
- What happens: I plan a new frontend design, apply it after your yes, then test it. The backend stays as is.
- You do: give a design reference, look at one sample screen, and approve the plan.
- You get: an updated app, ready for `/pm-approve redesign N`.

## Steps
0. Read `log.md`. If Gate 3 is not approved (latest `GATE 3:` line is not `APPROVED`), stop and tell the human to finish the workflow and run `/pm-approve 3`. Redesign number N = highest existing `redesign-N-plan.md` + 1 (1 if none). If the last redesign has no `REDESIGN N: APPROVED` line, ask the human whether to continue it or start a new one.
1. Ask the human whether they have a new Stitch export or want to use another design reference (screenshots, a URL, notes). Save it in `app/frontend/redesign-input/`. Check the folder has files.
2. Run `frontend-redesigner` in **plan** mode (redesign number N). It writes `redesign-N-plan.md` and `redesign-N-sample.html`.
3. If the plan has a `BLOCKED` section: log `REDESIGN N: BLOCKED — <dependency>`, stop, explain the dependency, and suggest `/pm-back <stage>` (usually 5 for an API contract change, 4 for a PRD change).
4. Otherwise show the plan, open `redesign-N-sample.html` in the browser (the built-in one if you have it, else the default browser) and give the human the link. Say its buttons are not connected yet. Ask "Approve this plan and look? (yes / change something / no)". Wait. On a change: run plan mode again with the word "revision" and the human's words, then show both again. On no: log `REDESIGN N: PLAN REJECTED` and stop. This is not the sign-off line; only `/pm-approve redesign N` writes that.
5. On yes: log `REDESIGN N: PLAN OK`. Run `frontend-redesigner` in **apply** mode.
6. Run `qa-tester` on the frontend and integration to check that existing functionality still works. Tell it: "redesign regression for redesign N: do not rewrite `08-qa.md`; append a section `## Redesign N regression` and leave the rest unchanged".
7. Log `REDESIGN N: DONE — awaiting approval`, commit (`git -C projects add -A`, then `git -C projects commit -m "<project>: redesign N done"`), and tell the human to run `/pm-approve redesign N`.

## Rules
- Write the log only through `pm_write.py log`. Never write a `REDESIGN N: APPROVED` line.
- If an agent asks to change a file outside its scope, show the human the file, change and reason, and ask first.
- If something breaks, suggest `git -C projects reset --hard <commit>`. The human runs it.

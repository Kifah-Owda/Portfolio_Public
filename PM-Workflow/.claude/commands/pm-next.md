---
description: Find and run the next stage. Checks the log for gate approvals first.
argument-hint: [project-name]
---

Run the next stage for project `$ARGUMENTS` (if empty, the name in `.active-project`; if both are missing, stop). Work from `projects/<project>/`.

**You never approve a gate.** You only check the log. A missing approval means stop and tell the human which `/pm-approve` to run.

**Say first (what to expect), before anything else:**
- What happens: name the one stage you are about to run and what it does.
- You do: say whether you will be asked anything (discussion, objections, design path, open questions) or just wait.
- You get: name the file it produces.

## 1. Read the state
- Read `log.md`. For each gate, use the **latest** line starting `GATE N:`. A gate is approved only if that line says `APPROVED`.
- A stage file is **done** if it exists and its first line is not `STALE`.

## 2. Stage order, outputs, required gate
| Stage | Agent / who | Done when | Needs approved before it runs |
|---|---|---|---|
| 0 Brief | `/pm-start` | `00-brief.md` | none (if missing: tell the human to run `/pm-start`) |
| 1 Research | `researcher` | `01-research.md`, with `Stopped because:` filled in if it has a `## Research log` | none |
| 2 Context | you (discussion), then `context-analyst`, then `challenger` | `02-why-chain.md`, `02-context.md` and an answered `02-challenge.md`* | none |
| 3 Options | `ideator` | `03-options.md` | Gate 0 |
| 4 PRD | `prd-writer`, then `challenger` | `04-prd.md` and an answered `04-challenge.md`* | Gate 1 |
| 5 API contract | `api-designer` | `05-api-contract.md` | Gate 2 |
| 6 Design | `design-prompter` | `06-design.md` and `06-design-prompt.md` | Gate 2 |
| 7 Build | `backend-dev`, then `frontend-dev` | `07-build-notes.md` with `Run:` filled in under both `## Backend` and `## Frontend` | Gate 2 and a design path (see below) |
| 8 QA | `qa-tester` | `08-qa.md` with `QA: PASS` | Gate 2 |
| 9 Tech stack | `tech-stack-advisor` | `09-tech-stack.md` (or log line `STAGE 9: SKIPPED`) | Gate 3 |

\* Answered = every `Answer:` is filled in, or it says `No strong objections.` Not needed if the gate after that stage (0 or 2) is already approved. If only this part is missing, run only this part.

Next stage = the first stage that is not done. Check its required gate first. If the gate is not approved, stop and say: "Run `/pm-approve <N>` after you review `<file>`."
Before running stage N, run `python .claude/scripts/pm_write.py --project <project> later N`. If it lists questions, settle them with the human ("Settle open questions" in `pm-approve.md`) and run it again. Do not start the stage until it passes.

If stages 0 to 8 are done, QA passed and Gate 3 is not approved, stop and say: "Run `/pm-approve 3`."

## 3. Run the stage
Agents are called with the Agent tool, using the agent name as `subagent_type`. The prompt gives the project name, the folder `projects/<project>/` and any mode. Agents cannot ask the human questions, so everything interactive happens here.

After an agent returns: if it reports it needs to modify a file outside its scope, show the human the file, the change and the reason, and ask. Change nothing without a yes.

Verify the output file exists and starts with the right problem line (`Problem (from brief): …` for stage 1 and 2, `Problem we're solving: …` for 3 to 9). If not, report it.

Then log, commit, give the 5-line summary, and tell the human the one next step:
- `python .claude/scripts/pm_write.py --project <project> log "STAGE N: DONE — <file>"`
- `git -C projects add -A` then `git -C projects commit -m "<project>: stage N done"`

### Stage 1 (research)
If `01-research.md` has a `## Research log` but `Stopped because:` is empty, the research was cut off. Tell the human, then run `researcher` with the word "continue".

### After stage 1
Do this before logging the stage as done.
1. Report from `## Research log`: what was searched, why it stopped, what was not found, what is left.
2. If anything is left, ask: "Continue the research? (yes/no)". Yes: run `researcher` again with the word "continue", then repeat from 1.
3. Do not ask the research questions yet. Say how many there are and that the discussion in stage 2 covers them.

### Stage 2 (discussion)
Before calling `context-analyst`, talk with the human. Ask **one question at a time**, with a short example, and react to the last answer. Follow `templates/why-chain.md`:
1. Two whys, for the motive.
2. The four product questions.
3. Every question in `00-brief.md` and every `[open question]` in `01-research.md`. If an earlier answer already settles one, say so and check. "I don't know" is fine: save it as `not answered`.
4. Say "Here is what I understood. What did I get wrong?" with a short summary. Correct it until the human agrees.

- Weak or vague answer ("it's annoying", "make it easier"): ask one follow-up for a real example. If still vague, save it and move on. The human may skip any question.
- Save to `02-why-chain.md` after each answer. Fix spelling only; meaning and wording stay theirs.
- If the file exists but `What I understood` is empty, the discussion was cut off: continue from the first empty answer.

Log `STAGE 2: discussion saved`, then call `context-analyst`.

When it returns, compare: every question from `00-brief.md` and `01-research.md` must be under `## Questions` in `02-context.md`. If any is missing, run `context-analyst` again and name the missing ones. Then run the challenge.

### Challenge (stages 2 and 4)
1. Run `challenger`: mode `problem` after stage 2, mode `scope` after stage 4. It writes `02-challenge.md` or `04-challenge.md`.
2. Show the objections **one at a time**, each with its simpler alternative. The human picks: **change it**, or **keep it** and say why. Never pick for them or argue back.
3. Save each choice on its `Answer:` line, as `Change: <what>` or `Keep: <reason>`.
4. If anything changed, rerun `context-analyst` (stage 2) or `prd-writer` (stage 4) with the word "revision". For stage 2, compare the questions again. Do not run `challenger` a second time.

Only then log the stage as done.

### After stage 6: design path
Show the human `06-design.md`. Ask: "A: Claude builds the frontend from these specs (default), or B: you design in Google Stitch?"
- Log `DESIGN PATH: A` or `DESIGN PATH: B`.
- **A:** the Stitch prompt stays saved in `06-design-prompt.md` for later. Continue to stage 7.
- **B:** pause. Tell the human to paste `06-design-prompt.md` into Stitch and export to `app/frontend/stitch-export/`. Check the folder has files. Ask "Is the export ready and does it match the PRD?" Only a yes continues. Log `DESIGN PATH B: export confirmed`.
- A design path line counts only if it comes after the last `STAGE 6: DONE` line. Otherwise ask again.

### Stage 7 (build)
- First run `python .claude/scripts/pm_write.py --project <project> check 05-api-contract.md`. If it lists open questions, settle them ("Settle open questions" in `pm-approve.md`) before any dev agent runs.
- If `07-build-notes.md` is `STALE`, tell `backend-dev` to recreate it fresh from `templates/build-notes.md` (no STALE line), then `frontend-dev` fills its section.
- Run `backend-dev` first, wait, then `frontend-dev`. Tell `frontend-dev` the design path.

### Stage 8 (QA) and the fix loop
- Run `qa-tester`. Read the verdict at the top of `08-qa.md`.
- `QA: FAIL`: count log lines starting `FIX RUN` after the last `STAGE 6: DONE` or `BACK` line.
  - Fewer than 2: log `FIX RUN <k>`, rerun stage 7 in **fix mode** with `08-qa.md` as input, only for the agents with fixes listed (tell them "fix run"), then rerun stage 8.
  - 2 or more: stop. Show the human the open fails and ask what to do.
- `QA: PASS`: log it, commit, and tell the human to run `/pm-approve 3`.

### After Gate 3
Ask "Run the tech-stack review (stage 9)? y/n". Yes: run `tech-stack-advisor`. No: log `STAGE 9: SKIPPED`.

## Rules
- Write the log only through `pm_write.py`. Never write a gate line.
- Run one stage per call, then stop and report. (Stage 7 runs both dev agents. A fix run plus its QA rerun count as one call.)
- If a stage breaks or stops halfway, name the last good commit and suggest `git -C projects reset --hard <commit>`. The human runs it. Never run it yourself.

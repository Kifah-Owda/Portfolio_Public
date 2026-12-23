---
description: Find and run the next stage. After Gate 2, runs API contract, design, build and test in one go. Checks the log for gate approvals first.
argument-hint: [project-name]
---

Run the next stage for project `$ARGUMENTS` (if empty, the name in `.active-project`; if both are missing, stop). Work from `projects/<project>/`.

**You never approve a gate.** You only check the log. A missing approval means stop and tell the human which `/pm-approve` to run.

**Say first (what to expect), before anything else:**
- What happens: name the stage you are about to run and what it does. For stages 5 to 8, say that they run one after the other, and which ones are left.
- You do: say whether you will be asked anything (discussion, objections, what the app can do, sample screen, open questions) or just wait.
- You get: name the file it produces. For stages 5 to 8: the app, open in the browser.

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
| 5 API contract | `api-designer` | `05-api-contract.md` and a log line `APP LIST: OK`** | Gate 2 |
| 6 Design | `design-prompter` | `06-design.md`, `06-design-prompt.md` and `06-sample.html`** | Gate 2 |
| 7 Build | `backend-dev`, then `frontend-dev` | `07-build-notes.md` with `Run:` filled in under both `## Backend` and `## Frontend` | Gate 2 and a design path (see below) |
| 8 QA | `qa-tester` | `08-qa.md` with `QA: PASS` | Gate 2 |
| 9 Tech stack | `tech-stack-advisor` | `09-tech-stack.md` (or log line `STAGE 9: SKIPPED`) | Gate 3 |

\* Answered = every `Answer:` is filled in, or it says `No strong objections.` Not needed if the gate after that stage (0 or 2) is already approved. If only this part is missing, run only this part.

\*\* The `APP LIST: OK` line counts only if it comes after the last `BACK` line to stage 5 or earlier. The line and the sample are not needed if `07-build-notes.md` exists and is not `STALE` (the app was built before these existed). If only the `APP LIST: OK` line is missing, run only "After stage 5".

Next stage = the first stage that is not done. Check its required gate first. If the gate is not approved, stop and say: "Run `/pm-approve <N>` after you review `<file>`."
Before running stage N, run `python .claude/scripts/pm_write.py --project <project> later N`. If it lists questions, settle them with the human ("Settle open questions" in `pm-approve.md`) and run it again. Do not start the stage until it passes.

If stages 0 to 8 are done, QA passed and Gate 3 is not approved, stop and say: "Run `/pm-approve 3`."

## 3. Run the stage

### One run after Gate 2
Stages 0 to 4 and stage 9: run **one stage per call**, then stop and report.
Stages 5 to 8: run them **one after the other in the same call**, until QA passes and the app is open. For each stage, do every check in this file, then log and commit it on its own. Between stages, say one line only ("API contract done, starting the design").

Stop only when:
- a question needs the human: an open question, the app list, the sample screen, the Stitch export, an API key, or a file outside an agent's scope. After the answer, **continue the same run**. Do not ask for `/pm-next` again.
- something fails: a stage breaks, or QA still fails after 2 fix tries.
- a gate is missing or revoked.

**An agent that finishes is not a stop.** Wait for it. If it works in the background, say "`<agent>` is working, nothing to do for you", and when its result arrives, start the next step at once. The end of `backend-dev` always starts `frontend-dev`. The end of `frontend-dev` always starts QA.

### Every stage
Agents are called with the Agent tool, using the agent name as `subagent_type`. The prompt gives the project name, the folder `projects/<project>/` and any mode. Agents cannot ask the human questions, so everything interactive happens here.

After an agent returns: if it reports it needs to modify a file outside its scope, show the human the file, the change and the reason, and ask. Change nothing without a yes.

Verify every output file exists, and that each `.md` output starts with the right problem line (`Problem (from brief): …` for stage 1 and 2, `Problem we're solving: …` for 3 to 9). If not, report it.

Then log and commit. At the end of the call, give the 5-line summary and the one next step:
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

### After stage 5: what the app can do
Do this before logging the stage as done.
1. Show only the `## What the app can do` list, not the technical contract. Ask: "Is there anything you don't want? (name it, or say it's fine)". Wait.
2. The human removes an `[Extra …]` line: run `api-designer` with the word "revision" and what to remove. Then show the new list and ask again.
3. The human removes a `[Must …]` line, or wants to add something: this changes the approved PRD. Explain that, and suggest `/pm-back 4 <reason>`. Stop there.
4. The human says it is fine: log `APP LIST: OK`. If anything was removed, add it: `APP LIST: OK, removed: <what>`.

If stage 5 is rerun later, tell `api-designer` what earlier `APP LIST` lines say was removed.

### After stage 6: sample screen and design path
The build waits for this answer. Open `06-sample.html` in the browser (the built-in one if you have it, else the default browser) and give the human the link. Say which screen it is and that its buttons are not connected yet. Link `06-design.md` for the rest. Ask: "Build it (A), change something, or design it yourself in Google Stitch (B)?"
- **Change something:** run `design-prompter` with the word "revision" and the human's words. Log `SAMPLE: changed, <what>`, commit, open it again and ask again.
- Log `DESIGN PATH: A` or `DESIGN PATH: B`.
- **A (build it):** the Stitch prompt stays saved in `06-design-prompt.md` for later. Continue to stage 7.
- **B:** pause. Tell the human to paste `06-design-prompt.md` into Stitch and export to `app/frontend/stitch-export/`. Check the folder has files. Ask "Is the export ready and does it match the PRD?" Only a yes continues. Log `DESIGN PATH B: export confirmed`.
- A design path line counts only if it comes after the last `STAGE 6: DONE` line. Otherwise show the sample and ask again.

### Stage 7 (build)
- If the app is open (`app/.run` exists), close it first with the "Stop" steps in `pm-run.md`. Do the same before stage 8.
- **AI key:** if `05-api-contract.md` has a `## AI` section that names a key, do "Check the key" below before any dev agent runs.
- First run `python .claude/scripts/pm_write.py --project <project> check 05-api-contract.md`. If it lists open questions, settle them ("Settle open questions" in `pm-approve.md`) before any dev agent runs.
- If `07-build-notes.md` is `STALE`, tell `backend-dev` to recreate it fresh from `templates/build-notes.md` (no STALE line), then `frontend-dev` fills its section.
- Run `backend-dev` first, wait, then `frontend-dev`. Tell `frontend-dev` the design path.

### Check the key
1. `git -C projects check-ignore <project>/app/backend/.env` must print the path. If not, add `.env` to `projects/.gitignore` first.
2. See if the key is there **without printing it**: `grep -qE "^<KEY NAME>=[\"']?[^\"'[:space:]]" projects/<project>/app/backend/.env && echo set || echo missing`
3. Missing: create `app/backend/.env` with the line `<KEY NAME>=` if the file or line is not there. Change nothing else in it. Give the human the link, say where to get the key, and ask them to paste it **in that file and save it, never in the chat**. Wait, then check again.
4. If they have no key: when the `## AI` section says `Needed for a Must item: yes`, stop the run here. When it says `no`, continue without it.

Never open, print, copy or log what is in `.env`.

### Stage 8 (QA) and the fix loop
- Run `qa-tester`. Read the verdict at the top of `08-qa.md`.
- `WITH AI: BLOCKED` (the key is missing or refused, or the AI service does not answer): if the overall line is `QA: PASS`, AI is not needed for a Must item, so tell the human and continue. Otherwise stop and tell the human the reason. Do "Check the key" if it is about the key. This is **not** a fix try: do not log `FIX RUN`. When the human says it is solved, run `qa-tester` again.
- `QA: FAIL` with no fix listed for a dev agent (for example, a Must item is `NOT TESTED`): run `qa-tester` once more and name what was not tested. If it still fails, stop and show the human. This is not a fix try either.
- Any other `QA: FAIL`: count log lines starting `FIX RUN` after the last `STAGE 6: DONE` or `BACK` line.
  - Fewer than 2: log `FIX RUN <k>`, rerun stage 7 in **fix mode** with `08-qa.md` as input, only for the agents with fixes listed (tell them "fix run"), then rerun stage 8.
  - 2 or more: stop. Show the human the open fails and ask what to do.
- `QA: PASS`: log it and commit. Then open the app: follow the "Start" steps in `pm-run.md`. End with `/pm-approve 3`.

### After Gate 3
Ask "Run the tech-stack review (stage 9)? y/n". Yes: run `tech-stack-advisor`. No: log `STAGE 9: SKIPPED`.

## Rules
- Write the log only through `pm_write.py`. Never write a gate line.
- Stages 0 to 4 and 9: one stage per call. Stages 5 to 8: one run (see "One run after Gate 2").
- If a stage breaks or stops halfway, name the last good commit and suggest `git -C projects reset --hard <commit>`. The human runs it. Never run it yourself.

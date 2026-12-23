# PM AI Workflow — Build Brief for Claude Code (v3, updated for v4)

> Open Claude Code in the `PM-Workflow/` folder and say:
> "Read this brief and build the whole system. Ask me before guessing anything."

## What changed in v4
The sections below describe v3. **Where they differ from this list, v4 wins.** The files in `.claude/` and `templates/` are the exact rules. The reasons are in `PM_WORKFLOW_V4_PLAN.md`.
- **Strict gates.** A gate refuses while its file has an `[open question]`. A question can be moved to a later stage with `[later: stage N]`, and that stage waits for it. `pm_write.py` has two new checks: `check <file>` and `later <N>`.
- **Discussion instead of a Why chain** (stage 2). It is still saved in `02-why-chain.md`.
- **New agent 12, `challenger`** (opus, base tools). At most 3 objections before Gate 0 (`02-challenge.md`) and before Gate 2 (`04-challenge.md`). The human answers each one.
- **Research** has a plan, a stop budget, a research log and a "continue" mode.
- **Only Must items are built.** Each has an ID, one action and a reason. Each endpoint names its Must item. The human checks a plain list, "What the app can do", after stage 5 (log line `APP LIST: OK`).
- **Sample screen.** Stage 6 also writes `06-sample.html`, and a redesign writes `redesign-N-sample.html`. The build waits for the human's answer.
- **`frontend-design` skill** from Anthropic in `.claude/skills/`, used by `design-prompter`, `frontend-dev` and `frontend-redesigner`. The last two also check screenshots at phone and laptop size.
- **One run after Gate 2.** One `/pm-next` runs stages 5 to 8 and stops only when the human is needed or something fails. Each stage is still logged and committed on its own.
- **New command `/pm-run`** opens the app with 3 things to try, and `/pm-run stop` closes it. It runs by itself after QA passes. Answers are logged as `TRIED: …`, and Gate 3 asks for them.
- **QA.** A Must item that was not tested means `QA: FAIL`. Apps with AI have a "Use AI" switch and two more results, `WITHOUT AI` and `WITH AI`. A missing or refused key is `BLOCKED` and does not count as a fix try.
- **Keys** live only in `app/backend/.env`. The human puts them there. `projects/.gitignore` ignores `.env`.

## What changed in v3
- **Public system, private projects.** The system files are public, as a portfolio piece. `projects/` has its own local git repo, which is never pushed and is ignored by the public repo.
- **Personal files are private.** The real `owner-profile.md` and `lessons.md` live in `projects/`. The public repo holds only empty templates, and §4 no longer contains profile content.
- **File scope lives in each agent's `.md` file.** There is no hook. Each agent file lists the files it may read and modify. To change any other file, the agent stops and asks for human approval. Git tracks every change, so an accidental edit can be reverted. `pm_write.py` is the only writer of the log, gates and lessons.
- **The log is append-only.** `/pm-back` adds `GATE N: REVOKED` lines instead of deleting lines. The latest line for each gate wins.
- **Active project.** `.active-project` remembers the current project, and every command takes an optional `<name>`.
- **Stage 6 has two design paths:** A, Claude builds from design specs (the default), or B, the human designs in Google Stitch. `/pm-next` asks which.
- **QA-fail loop.** When QA fails, stage 7 reruns in fix-only mode, at most 2 tries, then the workflow asks the human. A fix run never re-converts the Stitch export.
- **New stage files:** `02-why-chain.md`, `06-design.md`, `07-build-notes.md`. Stage 9 is offered after Gate 3.
- **Redesign.** A new `frontend-redesigner` agent and `/pm-redesign` command redesign a working app without restarting the workflow, with their own sign-off `REDESIGN N: APPROVED`.
- **Bash only where needed,** for 4 agents. The build runs in 2 parts: path A first (Tests 1–2), then redesign (Test 3).

---

## 1. What we're building
A multi-agent PM workflow in Claude Code. Everything is `.md` files so the owner (Kifah) can read and understand every part.

- Input: a PM job (client ask, feature idea, problem).
- Output: research → problem framing → 3 options → PRD → local prototype.
- The human PM decides at 4 gates. Agents draft, the human decides.
- No deployment. Local dev only.
- Location: `Portfolio_Public/PM-Workflow/`, inside a **public** GitHub repo. The system files are public. Everything in `projects/` (client work, profile, lessons) stays private.

---

## 2. Folder structure to create
```
PM-Workflow/
├── CLAUDE.md                 # rules, stages, gates
├── README.md                 # plain-language guide to the system (for learning)
├── .gitignore                # node_modules, .venv, *.db, __pycache__
├── .active-project           # name of the current project (written by /pm-start)
├── .claude/
│   ├── scripts/
│   │   └── pm_write.py       # the only writer of log, gates, lessons (section 3b)
│   ├── agents/               # one .md per agent (see section 5)
│   └── commands/             # one .md per command (see section 6)
├── templates/                # one template per stage output (see section 7)
│   ├── owner-profile.md      # empty version (public)
│   └── lessons.md            # empty version (public)
└── projects/                 # PRIVATE: own local git repo, never pushed
    ├── .git/
    ├── owner-profile.md      # real profile — every agent reads this
    ├── lessons.md            # real lessons from /pm-retro — every agent reads this
    └── <project-name>/
        ├── log.md
        ├── 00-brief.md … 09-tech-stack.md
        ├── 02-why-chain.md, 06-design.md, 07-build-notes.md
        ├── redesign-N-plan.md
        └── app/
            ├── frontend/
            │   ├── stitch-export/   # path B: human puts the Stitch export here
            │   └── redesign-input/  # /pm-redesign: new export or design reference
            └── backend/
```
**Two git repos:**
- The public repo (`Portfolio_Public`) holds the system files. Its root `.gitignore` excludes `PM-Workflow/projects/`. Nothing is pushed unless Kifah asks.
- The private repo (`projects/.git`) holds all project work, the profile and the lessons. `/pm-start` creates it on first run. Git is the undo button for the whole system.

---

## 3. CLAUDE.md — must contain these rules
1. **Stage order:** 0 Brief → 1 Research → 2 Context (Why chain) → [Gate 0] → 3 Options → [Gate 1] → 4 PRD → [Gate 2] → 5 API contract → 6 Design → (human picks design path A or B; on B the human designs in Stitch and confirms the export) → 7 Backend + Frontend → 8 QA → [Gate 3] → 9 Tech stack (optional).
2. **Human PM role:** the human writes the brief, answers the Why chain, and approves every gate. Agents never approve a gate.
3. **Gates are checked by `/pm-next`, not by agents.** Before running any stage, `/pm-next` checks the log for the required gate line. If missing → stop and tell the human.
4. **Gate line format** (only `/pm-approve` and `/pm-back` write them, through `pm_write.py`):
   - `GATE 1: APPROVED — option 2 — 2026-12-17`
   - `GATE 1: REVOKED — reason — 2026-12-17`
   - `REDESIGN 1: APPROVED — note — 2026-12-17`

   The latest line for each gate wins. `log.md` is append-only: no line is ever edited or deleted. No agent may write gate lines.
5. **Handoff by files only.** Each agent reads only its listed inputs and writes only its listed outputs.
6. **Protected files:** no agent edits `CLAUDE.md`, `projects/owner-profile.md`, `projects/lessons.md`, `.claude/`, `.active-project`, `log.md`, or another stage's file. Changes to approved files go through `/pm-back`. Each agent's `.md` file lists the files it may read and modify. For any other file, the agent stops and asks for human approval (section 3b). Git tracks every change, so mistakes can be reverted.
7. **Length:** aim for 1 page per stage file. Research may go to 2. Code has no limit.
8. **Every agent reads `projects/owner-profile.md` and `projects/lessons.md` first** (only lessons tagged for that agent + `[general]`).
9. **Problem line:**
   - `00-brief.md` holds the problem in the human's own words.
   - `01-research.md` starts with `Problem (from brief): …`
   - `02-context.md` writes the validated problem statement.
   - Stages 3–9 start with `Problem we're solving: …` copied from `02-context.md`.
10. **Log every event** as one line in `log.md`: `YYYY-MM-DD HH:MM — <event>`. Commands write the log through `pm_write.py`, not agents.
11. **Git commit after every stage and gate,** in the private `projects/` repo: `git commit -m "<project>: stage N done"`. If something breaks or a stage stops halfway, the command suggests the rollback command (for example, `git -C projects reset --hard <commit>`) and the human runs it. Commands never run a rollback themselves.
12. **Plain words.** No jargon without a one-line explanation.
13. **Mark evidence** in research and context: `[fact: source URL, date]`, `[assumption]`, `[open question]`.

---

## 3b. File scope and single writer
There is no hook and no Bash restriction. File access is kept simple, in three parts:

1. **Scope in each agent's `.md` file.** Every agent file has a **File scope** section with two lists: `May read` and `May modify`, taken from the table in section 5. The agent reads only what is in `May read` and changes only what is in `May modify`. Protected files (`log.md`, `CLAUDE.md`, `projects/owner-profile.md`, `projects/lessons.md`, `.claude/**`, `.active-project`) are never in any agent's `May modify` list.
2. **Human approval for anything outside scope.** If an agent needs to change a file that is not in `May modify`, it does not change it. Subagents can't talk to the human while they run, so the agent stops and reports the file, the change and the reason. The command that called the agent shows this to the human and asks for approval. The change happens only after a yes.
3. **Git as the undo button.** Every stage and gate is committed (rule 11). If a file changes by accident, `git diff` shows it. The command suggests the revert command (for example, `git -C projects checkout -- <file>`) and the human runs it.

**`.claude/scripts/pm_write.py`** is a small stdlib Python script. It is the only way to change the log, gate lines and lessons. Commands call it and never Write or Edit those files directly. Agents never call it.
- `pm_write.py log "<event>"`: appends `YYYY-MM-DD HH:MM — event` to the active project's `log.md`.
- `pm_write.py gate <N> approved|revoked "<note>"`: checks the format, then appends the gate line.
- `pm_write.py redesign <N> approved "<note>"`: the same, for redesign sign-off.
- `pm_write.py lesson "<tag>" "<text>"`: appends to `projects/lessons.md`.
- `pm_write.py stale <file>`: adds `STALE` at the top of a stage file.
- It rejects bad input (a malformed gate, an unknown project) with a clear error.

---

## 4. owner-profile.md — content
See `templates/owner-profile.md`. The real profile lives in `projects/owner-profile.md` (private).

---

## 5. Agents (`.claude/agents/<name>.md`)
Each agent file needs frontmatter: `name`, `description`, `tools`, `model`. Then: role, inputs, outputs, steps, rules, and a **File scope** section (section 3b):
- `May read`: the files in the Reads column, plus `projects/owner-profile.md` and `projects/lessons.md`.
- `May modify`: the files in the Writes column, and nothing else.
- The rule, word for word: "Before modifying any file not listed in `May modify`, stop and ask for human approval. Report the file, the change and the reason. Never call `pm_write.py`."

**Important:** subagents can't talk to the human while they run. Anything that needs live questions (the brief, the Why chain, the design-path choice, approvals) happens in the main session, inside a command. Agents only do work that needs no back-and-forth.

**Tools:** only agents that run code get Bash. Base set = `Read, Write, Edit, Glob, Grep`.

| # | Agent | Model | Tools | Reads | Writes | Notes |
|---|---|---|---|---|---|---|
| 1 | `researcher` | sonnet | base + WebSearch, WebFetch | 00 | 01-research.md | Target segment, pains, current alternatives, **competitor scan** (what exists, why not enough), assumptions + questions to validate. Every fact has a source URL and date. |
| 2 | `context-analyst` | sonnet | base | 00, 01, 02-why-chain.md | 02-context.md | Does NOT ask questions — `/pm-next` runs the Why chain first. Writes: validated problem statement, goal, **success metrics** (baseline → target → how measured), constraints, edge cases, open questions. |
| 3 | `ideator` | opus | base | 01, 02 | 03-options.md | Up to 3 options. Each: summary, pros, cons, effort (S/M/L), risk. Show the decision criteria, then a recommendation. |
| 4 | `prd-writer` | opus | base | 02, 03 + chosen option from log | 04-prd.md | Problem, users, solution, **MoSCoW** scope, **Not doing** list, user stories with **acceptance criteria** ("done when…"), metrics, **risks & dependencies**. |
| 5 | `api-designer` | sonnet | base | 04 | 05-api-contract.md | Endpoints, request/response JSON with examples, validation rules, error responses, data model (SQLite tables + relationships), seed data rules. The single source of truth for frontend + backend. |
| 6 | `design-prompter` | sonnet | base | 04, 05 | 06-design.md + 06-design-prompt.md | `06-design.md`: screens, user flow, components, visual direction (colors, type, spacing). `06-design-prompt.md`: ready-to-paste **Google Stitch** prompt. Only screens the API supports. Does NOT ask the human which path — `/pm-next` does. |
| 7 | `backend-dev` | sonnet | base + Bash | 04, 05 | app/backend, 07-build-notes.md | **Python FastAPI + SQLite**. Follow the API contract exactly. Meet the PRD acceptance criteria. Seed data. Basic pytest tests per endpoint. Writes run commands + port in `07-build-notes.md`. |
| 8 | `frontend-dev` | sonnet | base + Bash | 04, 05, 06-design.md, Stitch export (path B) | app/frontend, 07-build-notes.md | **React (Vite) + Tailwind**. Path A: build from `06-design.md`. Path B: convert `stitch-export/` HTML/Tailwind and keep the Stitch look. Wire to the API contract. Meet the PRD acceptance criteria. Loading, empty, error states. **Fix run** (after a QA fail): apply only the fixes in `08-qa.md`; never re-convert the Stitch export. Never edits `app/backend`. |
| 9 | `qa-tester` | sonnet | base + Bash | 04, 05, app/ | 08-qa.md | Starts both apps. Checks 3 areas: **Backend** (run pytest + check every endpoint against the contract), **Frontend** (Playwright: one test per main user journey), **Integration** (frontend really talks to backend). For each acceptance criterion: steps, expected, actual, pass/fail. On a fail: lists fixes grouped by agent (backend-dev / frontend-dev). |
| 10 | `tech-stack-advisor` | sonnet | base + WebSearch, WebFetch | 04, 08 | 09-tech-stack.md | Only if requested. Production stack, hosting options, rough cost, trade-offs. |
| 11 | `frontend-redesigner` | sonnet | base + Bash | app/frontend, 04, 05, 06-design.md, redesign-input/ | redesign-N-plan.md, app/frontend | See below. |

**`frontend-redesigner`** changes the design of an existing, working app without restarting the PM workflow. It runs in two modes:
- **`plan` mode:**
  - Reads the existing frontend code, the PRD, the API contract, the design specs and the new design input.
  - Writes a short change plan to `redesign-N-plan.md`: what changes, what stays, which features are kept.
  - If the new design needs a backend, database or API change, it writes a `BLOCKED` section naming the dependency and the stage to go back to, then stops without changing anything.
- **`apply` mode** (only after the human approves the plan):
  - Updates the existing frontend to match the new design.
  - Preserves existing functionality, API integrations and business logic.
  - Runs the frontend build and the existing Playwright tests as a regression check.

Strict boundaries:
- Do not rebuild the backend.
- Do not modify database tables.
- Do not change API contracts.
- Do not remove existing functionality without human approval.
- If the new design requires backend or API changes, stop and explain the dependency rather than making those changes.

**Model rule:** Sonnet by default. Opus only for options and PRD (hardest thinking). If a Sonnet agent gets stuck twice, rerun it on Opus. Review this after the first real project.

---

## 6. Commands (`.claude/commands/<name>.md`)
Commands run in the main session, so they can talk to the human.

All commands:
- write the log through `pm_write.py`;
- act on the project named in `.active-project`, unless an optional `<name>` is given;
- commit to the private `projects/` repo after each stage or gate.

| Command | What it does |
|---|---|
| `/pm-start <name>` | First run only: `git init` in `projects/` and copy `templates/owner-profile.md` + `templates/lessons.md` into `projects/` if they are missing. If `projects/<name>/` exists → stop and warn. Else create it, write `.active-project`, ask the human for the brief (one question at a time), save `00-brief.md`, start `log.md`, git commit. |
| `/pm-next [name]` | 1. Read `log.md`. 2. Find the next stage. 3. Check its input files exist. 4. Check the required gate line exists (the latest line must say APPROVED) — if not, stop and ask. 5. Run the stage (see special cases). 6. Log it and git commit. |
| `/pm-approve <gate> [note]` | The ONLY way to write an approval line. `<gate>` is a number (0–3) or `redesign N`. Shows what's being approved, asks "confirm?", then calls `pm_write.py gate` or `pm_write.py redesign`, git commits. |
| `/pm-back <stage> [reason]` | Log the change request. Mark every later stage file `STALE` at the top (`pm_write.py stale`). Append a `GATE N: REVOKED` line for every gate after that stage (they must be approved again). Git commit. Then rerun the stage. |
| `/pm-retro` | Ask: what went wrong? what should change? Save one tagged line with `pm_write.py lesson`. Keep the file under ~30 lines. |
| `/pm-status [name]` | Current stage, gates passed, next step — 5 lines max. |
| `/pm-redesign [name]` | Redesign a working app. Requires Gate 3 approved. See below. |

**`/pm-next` special cases:**
- **Stage 2 (Why chain):** before calling `context-analyst`, ask the human "why?" one question at a time, 3–5 levels, until it hits a real user or business pain. Save the answers to `02-why-chain.md`, log one line, then call the agent.
- **After stage 6 (design path):** show the human `06-design.md` and ask: "A — Claude builds the frontend from these specs (default), or B — you design in Google Stitch?" Log `DESIGN PATH: A` or `DESIGN PATH: B`.
  - **Path A:** the Stitch prompt stays saved in `06-design-prompt.md` for later. Continue to stage 7.
  - **Path B:** pause. Tell the human to paste `06-design-prompt.md` into Stitch and export to `app/frontend/stitch-export/`. Check the folder has files, then ask "Is the export ready and does it match the PRD?" Only a yes starts stage 7. Log the confirmation.
  - Both paths continue at the same stage 7.
- **Stage 7:** run `backend-dev` first, then `frontend-dev`.
- **Stage 8 fails:** rerun stage 7 in fix-only mode with `08-qa.md` as input (only the agents with listed fixes), then rerun stage 8. At most 2 tries, then stop and ask the human.
- **After Gate 3:** ask "Run the tech-stack review (stage 9)? y/n".

**`/pm-redesign` steps:**
1. Ask whether the human has a new Stitch export or wants to use another design reference (screenshots, a URL, notes). Save it in `app/frontend/redesign-input/`.
2. Run `frontend-redesigner` in `plan` mode. It inspects the existing frontend and project documents and writes `redesign-N-plan.md`.
3. If the plan says `BLOCKED`: log it, stop, explain the dependency, and suggest `/pm-back <stage>` (usually 5 for an API contract change, or 4 for a PRD change).
4. Otherwise show the plan and wait for approval. On "no", log it and stop.
5. Run `frontend-redesigner` in `apply` mode.
6. Run `qa-tester` on the frontend and integration to check that existing functionality still works.
7. Log, git commit, and tell the human to run `/pm-approve redesign N`.

This command must NOT restart the original PM workflow or rerun research, context analysis, ideation, PRD writing or backend development.

---

## 7. Templates (`templates/`)
One template per stage file: `brief`, `research`, `why-chain`, `context`, `options`, `prd`, `api-contract`, `design`, `design-prompt`, `build-notes`, `qa`, `tech-stack`, `redesign-plan`, `log`. Plus empty `owner-profile` and `lessons` (copied into `projects/` on first run). Headings + short guidance only.

---

## 8. lessons.md — format
Lives at `projects/lessons.md` (private). The empty version is at `templates/lessons.md`.
```
# Lessons (max ~30 lines — merge duplicates, roll old ones into a summary)
- [general] …
- [frontend-dev] Always add loading + empty states. (Project X, Dec 2026)
- [prd-writer] Write "Not doing" before scope. (Project Y)
```
Lessons come only from the human, through `/pm-retro`.

---

## 9. Stack (fixed for prototypes)
- Design: Claude from design specs (path A) or Google Stitch (path B, human-driven)
- Frontend: React (Vite) + Tailwind
- Backend: Python FastAPI
- Database: SQLite
- Tests: pytest (backend), Playwright (frontend)
- Run: local dev only (`npm run dev` + `uvicorn`)
- Version control: git — public repo for system files, private local repo for `projects/`

---

## 10. Build order for Claude Code

### Part 1 — core + path A
1. `git init` in `projects/`, root `.gitignore` entry for `PM-Workflow/projects/`, local `.gitignore`, CLAUDE.md, empty `templates/owner-profile.md` + `templates/lessons.md`
2. Templates
3. Agents 1–10
4. `.claude/scripts/pm_write.py`
5. Commands (all except `/pm-redesign`)
6. README.md — explain the system in plain words with a simple diagram of the flow, including both design paths
7. **Test 1 — workflow test (fake documents, no real research):**
   - `/pm-next` refuses to pass a gate that isn't approved
   - `/pm-approve` writes the gate line correctly
   - `/pm-back 3` marks later files STALE and appends REVOKED lines
   - `/pm-start` refuses to overwrite an existing project
   - Every agent file has a File scope section with the approval rule
   - An agent asked to edit a file outside its scope stops and asks for approval instead of editing it
   - After an accidental edit, `git diff` shows it and `git -C projects checkout -- <file>` reverts it
   - `pm_write.py` rejects a malformed gate line
   - This brief contains no profile content
   - Show the human the results.
8. **Test 2 — end to end:** one tiny app (e.g. a to-do list) from brief to QA on **path A**. Show the human the result and run `/pm-retro`.

### Part 2 — redesign
9. Agent 11 `frontend-redesigner`, command `/pm-redesign` (its File scope: `May modify` only `app/frontend/**` and its plan file), README section explaining `/pm-redesign` with a simple diagram
10. **Test 3 — redesign:** the human drops a real Stitch export in `redesign-input/`. `/pm-redesign` runs plan → approve → apply → QA regression → `/pm-approve redesign 1`. Also check that a design needing a new field stops as `BLOCKED` and suggests `/pm-back 5`.

**Final check:** from the public repo, `git status` shows nothing under `projects/` and no personal profile or lessons content.
## Build checklist
- [x] 1. Core: folders, .gitignore, CLAUDE.md, gates, log, lessons.md
- [x] 2. Thinking agents: research, project context, competitor scan, options, PRD
- [x] 3. Build agents: design paths, frontend, backend, tech stack, QA, redesign and go-back commands
- [ ] 4. Test: one small idea from start to finish
- [x] 5. v4 improvements, steps 1 to 5 of `PM_WORKFLOW_V4_PLAN.md`

## Decisions made while building
- **2026-12-17, checklist item 1:**
  - The log is a template: `templates/log.md` (header and line format only). `/pm-start` creates each project's `log.md` from it. There is no project yet, so there is no real log.
  - Templates created now: `templates/lessons.md` and `templates/owner-profile.md` (empty). `templates/lessons.md` is copied to `projects/lessons.md`. The existing `projects/owner-profile.md` is untouched.
  - `git init` in `projects/` is NOT done now. `/pm-start` does it on first run (§6). This overrides §10 step 1.
  - The root `Portfolio_Public/.gitignore` already ignores `PM-Workflow/projects/`, so it is unchanged. The local `.gitignore` has only `node_modules/`, `.venv/`, `*.db` and `__pycache__/`.
  - The `.claude/scripts`, `.claude/agents`, `.claude/commands` and `templates/` folders are created empty for later parts. Git does not track empty folders until they hold files.
  - CLAUDE.md is a short summary of §3 and §3b and points to this brief for the full spec. It also lists `06-design-prompt.md`, which the §2 tree leaves out.
  - `.active-project` is in the local `.gitignore`. It sits outside `projects/`, and a client name in it must not become public.
- **2026-12-17, checklist item 2:**
  - Built agents 1–4: `researcher`, `context-analyst`, `ideator`, `prd-writer`. The competitor scan is a section of `researcher`, not a separate agent.
  - Built their 5 output templates now: `research`, `why-chain`, `context`, `options`, `prd`. The other templates (§7) come with checklist item 3.
  - `prd-writer` may read `log.md` (read only) to find the Gate 1 option. It cannot modify `log.md`.
  - `01-research.md` and `02-context.md` start with `Problem (from brief): …`. `03-options.md` and `04-prd.md` start with `Problem we're solving: …`. This follows rule 9 of §3.
  - The "Part 2" in §10 means redesign. I read "part 2" as checklist item 2 because you asked for "part 1 of the checklist" before. Redesign is still to do.
  - The agents refer to `/pm-next`, `/pm-approve` and `pm_write.py`, which do not exist yet. Nothing has been tested.
- **2026-12-17, checklist item 3 (agents part):**
  - Built agents 5–10: `api-designer`, `design-prompter`, `backend-dev`, `frontend-dev`, `qa-tester`, `tech-stack-advisor`. Agent 11 `frontend-redesigner` is Part 2, not built.
  - Built their 6 templates: `api-contract`, `design`, `design-prompt`, `build-notes`, `qa`, `tech-stack`. Still missing: `brief`, `redesign-plan`.
  - `backend-dev` and `frontend-dev` may read `08-qa.md`, in fix runs only (human approved). Each edits only its own section (`## Backend` / `## Frontend`) of `07-build-notes.md`.
  - `qa-tester` may also modify `app/frontend/e2e/**` and the Playwright dependency in `app/frontend/package.json` (human approved). `frontend-dev` may not touch `e2e/`.
  - Still to do for item 3: commands, `pm_write.py`.
- **2026-12-17, checklist item 3 (completed):**
  - Built the last templates (`brief`, `redesign-plan`), agent 11 `frontend-redesigner`, `.claude/scripts/pm_write.py`, all 7 commands (`pm-start`, `pm-next`, `pm-approve`, `pm-back`, `pm-retro`, `pm-status`, `pm-redesign`) and `README.md`. This includes the Part 2 redesign pieces, because the checklist item lists them. Nothing is tested yet.
  - Checklist item 2 is ticked as already done earlier. Item 3 is now ticked. Item 4 is the test.
  - **Stage done = file exists and does not start with `STALE`.** Stage 7 also needs `Run:` filled in under both sections of `07-build-notes.md`. Stage 8 needs `QA: PASS`. `/pm-next` reads the log only for gates, the design path and the fix-run count.
  - Extra log events written by commands: `STAGE N: DONE`, `DESIGN PATH: A|B`, `DESIGN PATH B: export confirmed`, `FIX RUN k`, `BACK to stage N`, `STAGE 9: SKIPPED`, `REDESIGN N: PLAN OK | PLAN REJECTED | BLOCKED | DONE`. Only `GATE` and `REDESIGN N: APPROVED` lines count as approvals.
  - `/pm-start` also writes `projects/.gitignore` (`node_modules/`, `.venv/`, `*.db`, `__pycache__/`, `test-results/`, `playwright-report/`) so the private repo does not store dependencies.
  - `pm_write.py` rules: the long dash `—` is not allowed in a gate note or lesson (it separates the fields); a Gate 1 approval must name an option (`option N`); lesson tags must be `general` or an agent file name; `lessons.md` is refused at 30 lines; `--project NAME` overrides `.active-project`.
  - **Redesign QA regression:** `qa-tester` has a second mode. It appends `## Redesign N regression` to `08-qa.md` and leaves the rest unchanged, because `qa-tester` may modify only `08-qa.md` and the brief gives the redesign QA no other file. This edits a file approved at Gate 3 (append only).

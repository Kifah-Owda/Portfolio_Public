# PM Workflow

A set of AI agents that help a product manager (PM) go from a rough idea to a researched, planned and working local prototype. **The agents draft. You decide.** Nothing moves forward until you approve it.

Everything here is a plain `.md` file you can read. Local only: nothing is deployed.

## What goes in, what comes out
- **In:** a PM job: a client ask, a feature idea or a problem.
- **Out:** research, a validated problem, 3 options, a PRD (product requirements document), an API contract (how frontend and backend talk), a design, a working prototype and a QA report.

## The flow

```
 0 Brief ─▶ 1 Research ─▶ 2 Context (discussion, challenge) ─▶ [Gate 0]
                                                                  │
 3 Options ─▶ [Gate 1] ─▶ 4 PRD (challenge) ─▶ [Gate 2] ◀─────────┘
                                                  │
        one /pm-next runs everything below, until Gate 3
                                                  ▼
   5 API contract ─▶ you check "what the app can do"
                                                  ▼
   6 Design ─▶ you see one sample screen and pick a path
                                                  │
                 ┌────────────────────────────────┴──────────┐
          Path A (default)                              Path B
   Claude builds the frontend                    You design in Google Stitch,
   from the sample screen                        export to stitch-export/, confirm
                 └─────────────────────┬─────────────────────┘
                                       ▼
        7 Backend + Frontend ─▶ 8 QA ──fail──▶ fix run (max 2) ─▶ 8 QA
                                       │pass
                                       ▼
              the app opens, you try it ─▶ [Gate 3] ─▶ 9 Tech stack (optional)
```

`[Gate N]` is a stop sign. You review the file and run `/pm-approve N`. Agents can never approve a gate. A gate refuses while its file still has an open question.

## Your commands
| Command | What it does |
|---|---|
| `/pm-start <name>` | New project. Asks you for the brief, one question at a time. |
| `/pm-next` | Runs the next stage. After Gate 2 it runs API contract, design, build and test in one go, and stops only when it needs you. Refuses if a gate is not approved. |
| `/pm-run` | Opens the finished app in the browser with 3 things to try. `/pm-run stop` closes it. |
| `/pm-approve <0-3>` | The only way to approve a gate. Shows it, asks "confirm?", writes the line. |
| `/pm-back <stage>` | Go back. Later files are marked `STALE`, later gates are revoked. |
| `/pm-retro` | Save a lesson (what went wrong, what to change). |
| `/pm-status` | Where am I? 5 lines. |
| `/pm-redesign` | Redesign a finished app (see below). |

## The agents
Each agent has one job, reads only the files it needs and writes only its own file. The file scope is written in each agent's file in `.claude/agents/`.

| # | Agent | Stage | Writes |
|---|---|---|---|
| 1 | `researcher` | 1 | `01-research.md` |
| 2 | `context-analyst` | 2 | `02-context.md` |
| 3 | `ideator` | 3 | `03-options.md` |
| 4 | `prd-writer` | 4 | `04-prd.md` |
| 5 | `api-designer` | 5 | `05-api-contract.md` |
| 6 | `design-prompter` | 6 | `06-design.md`, `06-sample.html`, `06-design-prompt.md` |
| 7 | `backend-dev` | 7 | `app/backend` (FastAPI + SQLite) |
| 8 | `frontend-dev` | 7 | `app/frontend` (React Vite + Tailwind) |
| 9 | `qa-tester` | 8 | `08-qa.md` |
| 10 | `tech-stack-advisor` | 9 | `09-tech-stack.md` |
| 11 | `frontend-redesigner` | redesign | `redesign-N-plan.md`, `redesign-N-sample.html`, `app/frontend` |
| 12 | `challenger` | after 2 and 4 | `02-challenge.md`, `04-challenge.md` |

Agents cannot ask you questions while they run. So the brief, the discussion, your answers to the `challenger`, the sample screen and every approval happen in the commands.

The three design and frontend agents use Anthropic's `frontend-design` skill (a skill is a set of instructions an agent loads for one kind of task). It is in `.claude/skills/`, with its Apache 2.0 license.

## What gets built
- **Only Must items.** Each one passes the test "Without this, does the app still solve the problem?" and has a reason. Should and Could items are a list for later.
- **You see it before it is built.** First a plain list of what the app can do, then one sample screen.
- **Untested means not passed.** If QA could not test a Must item, the result is `QA: FAIL`.
- **Apps with AI** have a "Use AI" switch. QA tests with it off and on, using the real AI service.

## Safety rules, in plain words
- **Gates:** only `/pm-approve` writes an approval, and it asks you first.
- **File scope:** an agent that needs to change a file outside its list stops and asks you.
- **One writer:** `.claude/scripts/pm_write.py` is the only thing that writes the log, gate lines, lessons and `STALE` marks.
- **Append-only log:** `log.md` is never edited. Going back adds a `REVOKED` line. The latest line for a gate wins.
- **Git is the undo button:** every stage and gate is committed to the private `projects/` repo. If something breaks, the command suggests a rollback command. You run it.

- **Keys stay with you:** if an app needs an API key, you put it in `app/backend/.env`. Never paste it in the chat. Git ignores that file.

## Redesign
After Gate 3, you can change how the app looks without redoing the project.

```
/pm-redesign ─▶ you drop a design in redesign-input/ ─▶ agent writes the plan
      ─▶ BLOCKED? ─yes─▶ stop, suggest /pm-back 5 (API) or 4 (PRD)
      ─▶ you approve the plan and a sample screen ─▶ agent applies it to app/frontend
      ─▶ QA regression check ─▶ you run /pm-approve redesign N
```
It never touches the backend, the database or the API contract. If a new design needs a new field, it stops and tells you which stage to go back to.

## Where things live
| Path | What | Public? |
|---|---|---|
| `CLAUDE.md`, `README.md` | rules, this guide | public |
| `.claude/agents`, `.claude/commands`, `.claude/scripts/pm_write.py` | agents, commands, the single writer | public |
| `.claude/skills/frontend-design/` | Anthropic's design skill, with its license | public |
| `templates/` | one template per stage file, plus empty profile and lessons | public |
| `projects/` | your profile, lessons and every project. Own git repo, never pushed | **private** |
| `projects/<name>/app/` | the prototype: `backend/`, `frontend/` | private |

## Fixed prototype stack
React (Vite) + Tailwind, Python FastAPI, SQLite, pytest, Playwright. Run with `npm run dev` and `uvicorn`.

Full spec: `PM_WORKFLOW_BUILD_BRIEF.md`. What changed in v4 and why: `PM_WORKFLOW_V4_PLAN.md`.

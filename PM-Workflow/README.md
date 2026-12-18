# PM Workflow

A set of AI agents that help a product manager (PM) go from a rough idea to a researched, planned and working local prototype. **The agents draft. You decide.** Nothing moves forward until you approve it.

Everything here is a plain `.md` file you can read. Local only: nothing is deployed.

## What goes in, what comes out
- **In:** a PM job: a client ask, a feature idea or a problem.
- **Out:** research, a validated problem, 3 options, a PRD (product requirements document), an API contract (how frontend and backend talk), a design, a working prototype and a QA report.

## The flow

```
 0 Brief ─▶ 1 Research ─▶ 2 Context (Why chain) ─▶ [Gate 0]
                                                        │
 3 Options ─▶ [Gate 1] ─▶ 4 PRD ─▶ [Gate 2] ◀───────────┘
                                       │
   5 API contract ─▶ 6 Design ─▶ you pick a design path
                                       │
                 ┌─────────────────────┴─────────────────────┐
          Path A (default)                              Path B
   Claude builds the frontend                    You design in Google Stitch,
   from 06-design.md                             export to stitch-export/, confirm
                 └─────────────────────┬─────────────────────┘
                                       ▼
        7 Backend + Frontend ─▶ 8 QA ──fail──▶ fix run (max 2) ─▶ 8 QA
                                       │pass
                                       ▼
                                   [Gate 3] ─▶ 9 Tech stack (optional)
```

`[Gate N]` is a stop sign. You review the file and run `/pm-approve N`. Agents can never approve a gate.

## Your commands
| Command | What it does |
|---|---|
| `/pm-start <name>` | New project. Asks you for the brief, one question at a time. |
| `/pm-next` | Runs the next stage. Refuses if a gate is not approved. |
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
| 6 | `design-prompter` | 6 | `06-design.md`, `06-design-prompt.md` |
| 7 | `backend-dev` | 7 | `app/backend` (FastAPI + SQLite) |
| 8 | `frontend-dev` | 7 | `app/frontend` (React Vite + Tailwind) |
| 9 | `qa-tester` | 8 | `08-qa.md` |
| 10 | `tech-stack-advisor` | 9 | `09-tech-stack.md` |
| 11 | `frontend-redesigner` | redesign | `redesign-N-plan.md`, `app/frontend` |

Agents cannot ask you questions while they run. So the brief, the Why chain (asking "why?" until you hit the real pain), the design path and every approval happen in the commands.

## Safety rules, in plain words
- **Gates:** only `/pm-approve` writes an approval, and it asks you first.
- **File scope:** an agent that needs to change a file outside its list stops and asks you.
- **One writer:** `.claude/scripts/pm_write.py` is the only thing that writes the log, gate lines, lessons and `STALE` marks.
- **Append-only log:** `log.md` is never edited. Going back adds a `REVOKED` line. The latest line for a gate wins.
- **Git is the undo button:** every stage and gate is committed to the private `projects/` repo. If something breaks, the command suggests a rollback command. You run it.

## Redesign
After Gate 3, you can change how the app looks without redoing the project.

```
/pm-redesign ─▶ you drop a design in redesign-input/ ─▶ agent writes the plan
      ─▶ BLOCKED? ─yes─▶ stop, suggest /pm-back 5 (API) or 4 (PRD)
      ─▶ you approve the plan ─▶ agent applies it to app/frontend
      ─▶ QA regression check ─▶ you run /pm-approve redesign N
```
It never touches the backend, the database or the API contract. If a new design needs a new field, it stops and tells you which stage to go back to.

## Where things live
| Path | What | Public? |
|---|---|---|
| `CLAUDE.md`, `README.md` | rules, this guide | public |
| `.claude/agents`, `.claude/commands`, `.claude/scripts/pm_write.py` | agents, commands, the single writer | public |
| `templates/` | one template per stage file, plus empty profile and lessons | public |
| `projects/` | your profile, lessons and every project. Own git repo, never pushed | **private** |
| `projects/<name>/app/` | the prototype: `backend/`, `frontend/` | private |

## Fixed prototype stack
React (Vite) + Tailwind, Python FastAPI, SQLite, pytest, Playwright. Run with `npm run dev` and `uvicorn`.

Full spec: `PM_WORKFLOW_BUILD_BRIEF.md`.

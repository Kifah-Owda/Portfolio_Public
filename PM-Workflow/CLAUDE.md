# PM Workflow

A multi-agent PM workflow. A PM job (client ask, feature idea, problem) goes in. Research, problem framing, 3 options, a PRD and a local prototype come out. Agents draft; the human PM decides. Local dev only, no deployment.

## Stages
0 Brief → 1 Research → 2 Context (discussion) → **[Gate 0]** → 3 Options → **[Gate 1]** → 4 PRD → **[Gate 2]** → 5 API contract → 6 Design → *(human picks design path A or B)* → 7 Backend + Frontend → 8 QA → **[Gate 3]** → 9 Tech stack (optional)

- Path A (default): Claude builds the frontend from `06-design.md`. Path B: the human designs in Google Stitch and confirms the export before stage 7.
- If QA fails, stage 7 reruns in fix-only mode, at most 2 tries, then ask the human.

## Where the human must approve
- **The human** writes the brief, answers the discussion and the `challenger`'s objections, picks the design path, and approves every gate.
- **Gates 0–3** must be approved with `/pm-approve` before the next stage runs. `/pm-next` checks the log, not the agents. Missing approval → stop and tell the human.
- **Redesign** needs plan approval and then `/pm-approve redesign N`.
- Gate line format (latest line per gate wins):
  `GATE 1: APPROVED — option 2 — 2026-12-17` · `GATE 1: REVOKED — reason — 2026-12-17` · `REDESIGN 1: APPROVED — note — 2026-12-17`

## Rules for every agent
1. Read `projects/owner-profile.md` and `projects/lessons.md` first (only lessons tagged for you + `[general]`).
2. Hand off by files only. Read only your `May read` list; change only your `May modify` list.
3. Before modifying any file not listed in `May modify`, stop and ask for human approval. Report the file, the change and the reason. Never call `pm_write.py`.
4. Never write gate lines, never approve a gate.
5. Protected — no agent edits: `CLAUDE.md`, `projects/owner-profile.md`, `projects/lessons.md`, `.claude/**`, `.active-project`, `log.md`, or another stage's file. Changes to approved files go through `/pm-back`.
6. Problem line: `00-brief.md` = human's words. `01-research.md` starts `Problem (from brief): …`. `02-context.md` writes the validated statement. Stages 3–9 start `Problem we're solving: …` copied from `02-context.md`.
7. Mark evidence in research and context: `[fact: source URL, date]`, `[assumption]`, `[open question]`.
8. About 1 page per stage file (research up to 2). Code has no limit.
9. Plain words. Explain any jargon in one line.

## Rules for commands
- Before anything else, read the `[general]` lines in `projects/lessons.md` (skip if missing).
- Open with the command's "what to expect" note. End with exactly **one** next action.
- Report results in 5 lines at most: what we learned, what was decided, what is still open. Link the file.
- Only commands talk to the human; subagents can't ask questions while they run.
- `log.md` is append-only. Write the log, gates, lessons and `STALE` marks only through `.claude/scripts/pm_write.py`.
- Act on the project in `.active-project` unless a `<name>` is given.
- Git commit in the private `projects/` repo after every stage and gate: `git -C projects commit -m "<project>: stage N done"`.
- On a break or half-done stage, suggest the rollback (e.g. `git -C projects reset --hard <commit>`). The human runs it; commands never do.

## Where files live
| Path | What | Public? |
|---|---|---|
| `CLAUDE.md`, `README.md` | rules, plain-language guide | public |
| `.claude/agents/`, `.claude/commands/`, `.claude/scripts/pm_write.py` | agents, commands, the single writer | public |
| `templates/` | one template per stage file + empty profile and lessons | public |
| `.active-project` | current project name | local |
| `projects/` | own local git repo, never pushed, ignored by the public repo | **private** |
| `projects/owner-profile.md`, `projects/lessons.md` | real profile and lessons | private |
| `projects/<name>/` | `log.md`, stage files `00-brief.md` … `09-tech-stack.md`, `02-why-chain.md` (discussion), `02-challenge.md`, `04-challenge.md`, `06-design.md`, `06-design-prompt.md`, `07-build-notes.md`, `redesign-N-plan.md` | private |
| `projects/<name>/app/` | `backend/` (FastAPI + SQLite), `frontend/` (React Vite + Tailwind), `frontend/stitch-export/`, `frontend/redesign-input/` | private |

Full spec: `PM_WORKFLOW_BUILD_BRIEF.md`.

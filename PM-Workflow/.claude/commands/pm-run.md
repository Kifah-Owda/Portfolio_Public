---
description: Open the finished app in the browser and give 3 things to try. "/pm-run stop" closes it.
argument-hint: [project-name] | stop [project-name]
---

Open or close the app: `$ARGUMENTS`. If the first word is `stop`, go to "Stop". Any other word is the project name (if missing, use `.active-project`). Work from `projects/<project>/`.

**Say first (what to expect), before anything else:**
- What happens: I start both parts of the app and open it in the browser.
- You do: try 3 things and tell me what felt wrong.
- You get: a working app on your computer. `/pm-run stop` closes it.

## Start
1. Read `07-build-notes.md`. If it is missing, `STALE`, or has no `Run:` or `Port:` under `## Backend` or `## Frontend`, stop and say: "The app is not built yet. Run `/pm-next`."
2. Check both ports: `Get-NetTCPConnection -State Listen -LocalPort <backend>,<frontend> -ErrorAction SilentlyContinue | Select-Object LocalPort,OwningProcess`
   - `app/.run` exists and its process numbers still listen on its ports: the app is already open. Go to step 6.
   - Another program uses a port: name it and stop. Never close a program you did not start.
3. If the `Install:` step was never done (no `app/backend/.venv` or no `app/frontend/node_modules`), do it now and say so.
4. Start the backend, then the frontend, with their `Run:` commands. Run each one in the background, so it keeps running. Do not add test data: this is the human's own app.
5. Wait up to 60 seconds until both ports listen and the frontend address answers. Then save one line per port to `app/.run`: `<port> <process number>` (from the command in step 2). If one part does not start, show the shortest useful error line, close the part that did start, and stop.
6. Open the frontend address in the browser (the built-in one if you have it, else the default browser). Give the human the link.
7. Check that the page shows real content, not an error or a blank page. If it fails, say so.
8. Give **3 things to try**, from the Must items in `04-prd.md`. Start with what a new user does first. One line each: what to do, and what should happen. If the app uses AI, one of them is the "Use AI" switch.
9. Ask "What felt wrong?" Log the answer in the human's words: `python .claude/scripts/pm_write.py --project <project> log "TRIED: <answer>"`.

End with one next action: `/pm-approve 3` if QA passed and Gate 3 is not approved, else `/pm-run stop` when they are done.

## Stop
1. Read `app/.run`. If it is missing, say the app was not started with `/pm-run`, and stop.
2. For each line, check that this process number still listens on this port (command in step 2 above). Only then close it: `taskkill /PID <process number> /T /F`. If the number does not match, leave it alone: another program has the port now.
3. Check that the ports are free, delete `app/.run`, and say the app is closed. The data stays. A "failed, exit code 1" notice for the two background commands is normal here: it only means they were closed.

## Rules
- Change no app code and no stage file. If something is broken, report it.
- Never print what is in a `.env` file.
- `app/.run` is only a note about what is running. Git ignores it.

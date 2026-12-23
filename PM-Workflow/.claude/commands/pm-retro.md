---
description: Save a lesson from the human to projects/lessons.md.
argument-hint: (none)
---

Collect lessons from the human. Lessons come only from the human, never from you.

**Say first (what to expect), before anything else:**
- What happens: I save a lesson so future runs follow it.
- You do: answer three short questions.
- You get: one new line in `projects/lessons.md`.

## Steps
1. Ask one question at a time:
   1. "What went wrong?"
   2. "What should change next time?"
   3. "Which agent should learn this? (name, or `general` for all)" Valid names are the file names in `.claude/agents/`.
2. Write one short line per lesson, in plain words, ending with `(<project>, <Mon YYYY>)`. Do not use the long dash character `—`. Show it to the human and ask to confirm or edit.
3. Save it: `python .claude/scripts/pm_write.py lesson "<tag>" "<text>"`.
4. If `pm_write.py` says the file is full (about 30 lines), show `projects/lessons.md` and ask the human which lines to merge or roll up. You do not edit that file. Tell the human to edit it, then retry.
5. Log: `python .claude/scripts/pm_write.py log "RETRO: lesson saved for <tag>"`.
6. Commit: `git -C projects add -A` then `git -C projects commit -m "<project>: retro"`.
7. Ask whether there is another lesson. Repeat from step 1 if yes. If no, end with one next action: `/pm-next` (or `/pm-status` if unsure where the project is).

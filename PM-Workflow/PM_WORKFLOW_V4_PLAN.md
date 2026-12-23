# PM Workflow v4: improvement plan

**Status:** steps 1 and 2 are built (not committed, not yet tried in a real run). Steps 3 to 6 are not started.

**Goal:** you always know what to do next, nothing moves on with open questions, and you see a working app you'd want to use.

**Limits:** one new agent (`challenger`) and no new stages. Most changes are a few lines in files you already have. Use the Claude desktop app instead of VS Code.

## How a project will feel

| Moment | Today | After v4 |
|---|---|---|
| Starting a command | It just runs | A short "what to expect" note: what happens, what you do, what you get |
| Being asked questions | Several at once, in a small space | One at a time, with examples, reacting to your last answer |
| Reading results | Open a long `.md` file | A 5-line summary in the chat. The file is there if you want more |
| Open questions | You can approve anyway | The gate refuses until each one is settled |
| Design | You see it after everything is built | You approve one sample screen before the build |
| Build | Run `/pm-next` again and again | API, design, build and test run together, stopping only when you are needed |
| Finished app | A test report | The app opens in the browser and you try it before Gate 3 |

## The steps
Build in this order. Each step works alone, so we can stop after any of them.

### Step 1. Clear guidance and strict gates
**Fixes:** "I didn't know what to do" and "it let me go on with open questions".

- Every command opens with *what to expect* and ends with *one* next action.
- Results come as a 5-line summary: what we learned, what was decided, what is still open.
- Before a gate, each open question is asked in the chat. You have three choices:
  - answer it
  - accept a guess, marked `[assumption]`
  - move it, marked `[later: stage N]`. Stage N will not start until it is settled.
- The script refuses to approve a gate while its file contains `[open question]`. The API contract gets the same check before the build.

- Commands read `projects/lessons.md` too. Today only the agents do, so a lesson about gates changes nothing.

**Files:** all commands, `pm_write.py`
**You learn:** how commands, gates and the log work together.
**Check:** approve a test file with one open question. It must refuse.

### Step 2. A discussion instead of a Why chain
**Fixes:** weak whys, questions at odd moments, typos in the files, and brief and research points that never reached the final solution.

- One discussion, after research. Research questions are asked here, not before.
- Two whys for the motive, then questions about the product:
  1. Walk me through the last time this happened.
  2. What did you do instead, and what was annoying about it?
  3. What must the first version do to be worth opening again?
  4. What would make you stop using it?
- Weak or vague answers get a follow-up question.
- It ends with "Here is what I understood. What did I get wrong?"
- **No question gets lost.** Questions can stay open in the brief and research, because those stages are for exploring. But `02-context.md` must list every one of them, each marked as:
  - answered, with the answer and where it came from (your discussion or the research)
  - still `[open question]`, so Gate 0 stops until you answer it, accept a guess or move it to a later stage
- Before Gate 0, the `challenger` gives its strongest objections to the problem (see below).
- Spelling is fixed when your answers are saved. Meaning and wording stay yours.

**The `challenger` agent:** it argues with the plan like a tough colleague.
- It runs twice: before Gate 0 ("is this the real problem?") and before Gate 2 ("is this too big, or too much work for the user?").
- It gives at most 3 objections, each with a simpler alternative.
- You answer each one in the chat: change it, or keep it and say why. Your reason is saved. It never decides.

**Files:** `pm-start.md`, `pm-next.md`, `context-analyst.md`, `templates/why-chain.md`, `templates/context.md`, new `challenger.md`
**You learn:** why only commands can talk to you, and agents cannot.
**Check:** give one vague answer and one typo. Expect a follow-up question and clean spelling. Leave one research question unanswered: it must appear in `02-context.md` and block Gate 0.

### Step 3. Research that tells you something new
**Fixes:** "it felt wrong and finished too fast".

**What went wrong:** in the first test, four of the five pains were copied from your own brief. The fifth was an open question. No other person's experience was in there, so it repeated your problem back to you.

- Your brief is the starting point. It no longer counts as evidence.
- Look for real people with the problem: reviews, forums, complaints. Summarise what they say, with links.
- Open the competitors' own pages, not only "best apps" lists.
- Search again when a result is thin. Say what was searched and not found.
- Start the file with **3 things you probably didn't know**, and end with **what this means for the product**.
- Separate "true for you" from "true for others".

**Files:** `researcher.md`, `templates/research.md`
**You learn:** how an agent's instructions shape its output. This is the best file to practise on.
**Check:** rerun it on the same brief and compare the two versions side by side.

### Step 4. Smaller scope and better design
**Fixes:** "bad look, giant buttons, too many buttons".

**What went wrong:** each feature in the PRD became its own always-visible button. A full week showed up to 35 buttons: 5 on each of 7 day cards. The design also asked for large buttons everywhere, and its colours and rounded cards are a common AI look.

- The PRD has at most 5 Must items. The rest waits.
- **Only Must items get API endpoints.** Today `api-designer.md` says every Must *and Should* story needs one, so optional ideas were built too.
- Each endpoint names the Must item it serves. If it has none, it is removed. If the total passes about 15, the agent explains why.
- You see a plain list of "what the app can do" instead of the technical contract, and remove what you don't want.
- The PRD answers: how soon does a new user get something useful?
- Each screen has one main job and one main button. Rare actions go in a menu.
- Add Anthropic's `frontend-design` skill to the three design and frontend agents.
- Before the build, you see **one sample screen** in the browser and say yes or what to change.
- The frontend agent takes screenshots at phone and laptop size, and fixes what looks wrong.
- Google Stitch stays as an option.

**Files:** `prd-writer.md`, `api-designer.md`, `design-prompter.md`, `frontend-dev.md`, `frontend-redesigner.md`, `templates/prd.md`, `templates/design.md`, `pm-next.md`, new `.claude/skills/frontend-design/`
**You learn:** how scope decisions turn into screens, and what a skill is.
**Check:** redesign the first test app and count the buttons before and after.

### Step 5. Build without stops, then open the app
**Fixes:** the pointless stop after the backend, and never seeing the app.

- After Gate 2, one `/pm-next` runs API contract, design, build and test. It stops only for a question, your sample screen, or a failure.
- The command waits for the backend agent, then starts the frontend agent itself.
- New command `/pm-run` starts both parts, opens the browser and gives you 3 things to try. `/pm-run stop` closes it.
- It runs by itself after QA. Gate 3 asks "Did you try it? What felt wrong?"
- **An untested Must item means QA does not pass.**
- **Apps with AI get a visible "Use AI" on/off switch.** QA tests both and gives two results: `WITHOUT AI` and `WITH AI`. If AI is a Must item, both must pass, using the real AI service.
- If a key is needed, `/pm-next` asks you to add it to the app's `.env` file before the build. You never paste it in the chat.

**Files:** `pm-next.md`, `pm-approve.md`, `qa-tester.md`, `backend-dev.md`, `frontend-dev.md`, `templates/qa.md`, new `pm-run.md`
**You learn:** how stages hand over to each other through files.
**Check:** `/pm-run` opens the first test app.

### Step 6. Update the guide, then test
- Update `README.md`, `CLAUDE.md` and the build brief to match.
- Save your review notes as lessons with `/pm-retro`, so the agents read them next time.
- Test A: `/pm-redesign` on the first test app.
- Test B: one very small new idea, start to finish.

## Problems you didn't mention
1. **QA passed with a main feature untested.** The AI ranking was a Must item, but it never ran against the real AI service. The report said so, under a PASS. *(Step 5)*
2. **The first use was a lot of work.** The 10-meal start was the owner's choice, and it can stay. But no agent asked "could it plan from 3 meals and grow?" The `challenger` will ask this kind of question. *(Step 2)*
3. **Agents agree too easily.** Nobody's job is to push back. *(Step 2, `challenger`)*
4. **Optional features were built.** The 25 endpoints are not bad code: most are add, edit, delete and list for each kind of data. But about 10 could have waited or been combined. *(Step 4)*
5. **The one saved lesson could not work.** It said not to approve gates with open questions. All 11 agents read it, but gates are run by commands, and commands don't read lessons. Gate 2 was approved again with open questions about 40 minutes later. *(Step 1)*

## Not doing now
- No custom app or website for the workflow. The desktop app comes first.
- No agent for running the app. `/pm-run` is a command, because an agent can't show you a browser and wait for your reaction.
- No model changes. Better instructions come first; they cost less.

## Known limits
- The gate check finds only questions marked `[open question]`. An agent could still forget to mark one, or forget to carry one from the research into the context.
- The extra research will take longer and use more tokens.
- The license of the `frontend-design` skill must be checked before a copy goes into this public repo.

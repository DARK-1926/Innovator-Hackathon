---
name: retro
description: Use after a hackathon ends or results are announced, or when the user says "retro", "what went wrong", "why didn't we win", or shares their rank or judge feedback. Records the event and updates the global lessons memory so the next hackathon starts smarter.
---

# Retro: make every event teach the next one

The memory lives outside this project (`~/.hackkit`), so lessons carry across all future events.
At every session start the hook shows the top lessons with ids like `L12`. All commands below run
from the project root.

## 1. Collect the facts (ask the user; do not guess)
- Result: rank, number of teams, prizes won, sponsor prizes.
- Judge feedback (exact words if any) and what judges reacted to during the demo.
- What the top 3 projects built and why the user thinks they won.
- Reconstruct the real timeline from checkpoints:
  `git log --reverse --format="%ad %s" --date=format:"%a %H:%M"`
  Compare with the plan in `spec/tasks.md`: where did time go? When did the hero feature first work?
- What broke, what was cut, what the user would do differently.

## 2. Write `spec/retro.md`
Start with a heading `# <Event name> retro` and the event date as YYYY-MM-DD. Sections: result,
judge feedback, winners and why, timeline vs plan, what worked, what hurt, root causes.
Root causes must go beyond symptoms: "demo crashed" is a symptom; "no demo-path check after the
last refactor" is a cause.
Save it to global memory: `node .hackkit/bin.mjs event save spec/retro.md`

## 3. Update lessons with small deltas (never rewrite the store)
- For each lesson shown at session start that mattered this event:
  - followed it and it helped: `node .hackkit/bin.mjs lessons vote L12 up --source "<event>"`
  - followed it and it hurt, or it was wrong for this kind of event: `vote L12 down`
  - not relevant: no vote.
- Add at most 5 new lessons, each specific and actionable, tied to a root cause:
  `node .hackkit/bin.mjs lessons add --section demo --source "<event>" "Run the demo check after every refactor in the last 6 hours; a refactor broke the upload step 40 minutes before judging."`
  Good: says what to do, when, and why. Bad: "be more careful", "make a better UI".
  Sections: idea, scope, ui, demo, pitch, tech, tools, judging, process.
- If a lesson is right but badly worded, fix it: `node .hackkit/bin.mjs lessons edit L7 "..."`
- Adding a lesson that already exists counts as another confirmation; that is fine.

## 4. Close
Show the user `node .hackkit/bin.mjs lessons list` and the 3 lessons that would most change the
next result. Ask them to confirm or adjust before ending.

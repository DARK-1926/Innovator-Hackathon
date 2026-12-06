---
name: history-import
description: Use when the user wants to import or describe past hackathons, shares a list of previous events, results, projects or judge feedback, or asks to "learn from my past hackathons". Turns past events into event records and weighted lessons in the global memory.
---

# History import: learn from past hackathons

Goal: find the **repeating** reasons the user places top 10-20 but does not win, and store them as
lessons that load into every future event.

## 1. Collect each past event
Accept whatever the user gives (a pasted list, a file, links to Devpost pages). For any gaps, ask
briefly, one event at a time, only what matters:
- Event name, date (month/year is fine), theme/track, solo or team, duration.
- What they built (one line) and the hero feature.
- Result: rank and number of teams.
- Judge feedback, if any.
- What the winners built.
- Their own guess at why they did not win, and what broke or was cut.
If a Devpost or project link is given, read it (use the `scout` agent) instead of asking.

## 2. Record each event
For each event write `spec/history/<yyyy-mm>-<slug>.md` with a `# <Event name>` heading and a
`YYYY-MM-DD` date (use the 1st of the month if the day is unknown), then save it:
`node .hackkit/bin.mjs event save spec/history/<file>.md`

## 3. Find patterns across events
Build a table: event | rank | idea type | what lost points | what the winners had that they lacked.
Look for causes that repeat in 2+ events. Those are the valuable lessons. Typical candidates:
generic idea, weak domain problem, UI looked generic, demo broke or confused judges, scope too big,
weak opening of the pitch, no sponsor-track strategy.

## 4. Write weighted lessons
For each repeating cause, add one specific, actionable lesson weighted by how many events showed it:
`node .hackkit/bin.mjs lessons add --section idea --weight 4 --source "history import" "<what to do, when, and why>"`
Single-event observations get weight 1. Keep it to about 10-15 lessons total; quality over volume.
If an existing starter lesson matches, vote it up instead of adding a near-duplicate:
`node .hackkit/bin.mjs lessons vote L1 up --source "history import"`

## 5. Show the result
Show `node .hackkit/bin.mjs lessons list` and summarise in three sentences the user's pattern:
what consistently gets them into the top 20, and what consistently stops them winning.

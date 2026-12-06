---
name: spec-first
description: Use after an idea is chosen and before writing project code, or when the user says "let's build", "start coding", or asks for a plan. Produces spec/spec.md, spec/demo.md and spec/tasks.md so that agents build the right thing and nothing breaks.
---

# Spec first

Spec-driven development (intent, then spec, then plan, then tasks, then code) is the most consistent
pattern among 2026 hackathon winners: the precision of the spec drives the quality of the output.
Write these from the templates in `.hackkit/templates/`.

## 1. `spec/spec.md` (keep it to about one page)
- Problem, user, and the one-sentence pitch.
- **Hero feature**: the single thing that must be impressive. Everything else is supporting.
- Non-goals: explicitly list what you will NOT build (login systems, settings pages, admin panels
  are usually non-goals; fake them with a seeded user).
- Architecture: components, data flow, external APIs, and which model runs where.
- Stack: prefer what the user and the agents know best. Novel tech only where it is the point.
- Risks: the top 3 technical unknowns, each with a 30-minute spike to de-risk it.

## 2. `spec/demo.md` (write it BEFORE building)
The exact 90-second demo, click by click, with the data you will use. This is the contract: if it is
not on the demo path, it is optional. Include a "wow moment" timestamp and a fallback if the live
call fails (cached response, recorded clip).

Also write `spec/demo-steps.json` (template: `.hackkit/templates/demo-steps.json`): the same path
as machine steps (goto, click, fill, waitFor, expectText, scroll, caption, screenshot, pause), using
stable selectors (`#id`, `text=...`, `[data-demo=...]`). Add `data-demo` attributes while building.
For steps that wait on an AI or other slow call, use `waitFor` on the result element with
`"timeout": 60000` (a cold local model can take 20 s+), never a fixed `pause`.
`node .hackkit/bin.mjs demo check` then proves the demo path works at any moment, and
`node .hackkit/bin.mjs demo record` turns it into the backup video.

## 3. `spec/tasks.md`
- Ordered tasks of 30-90 minutes each. Hero feature and demo path first, polish last.
- Each task: goal, files, done-check (a command, test or click path that proves it).
- Tag tasks `[claude]` (design, tricky logic) or `[bulk]` (well-specified, can go to Antigravity).
- Mark the cut line: tasks below it are dropped automatically at feature freeze.
- Keep a "Handoff notes" section at the bottom for agents to leave one-line notes.

## 4. Design brief (web pack installed and the project has a UI)
Run the `art-direction` skill (its 20-30 source inspiration sweep first, saved in `spec/refs/README.md`) to
produce `spec/design-brief.md` and `DESIGN.md` before any UI task. The first UI task in `spec/tasks.md`
links to both.

## 5. De-risk first
Run the riskiest spike (the API you have never called, the model you have never loaded) before
building anything around it. If it fails, change the spec now, not at hour 20.

Then start task 1. Keep the spec current: when reality changes the plan, update the spec first.

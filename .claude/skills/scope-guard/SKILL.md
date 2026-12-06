---
name: scope-guard
description: Use when planning the event timeline, when the user wants to add a feature mid-build, when behind schedule, or when the event clock reports feature freeze. Keeps a solo builder on a schedule that ends with a polished, working demo.
---

# Scope guard

Incomplete or buggy features in the demo are one of the top reasons good projects lose.
A simpler project the judges understand beats a stronger one with a confusing or broken demo.

## Timeline (percent of total event time; the clock hook tracks this)
| Phase | 24h event | 48h event | Output |
|---|---|---|---|
| Recon + idea (0-6%) | 0-1.5h | 0-3h | `spec/recon.md`, `spec/ideas.md`, decision |
| Spec (6-12%) | 1.5-3h | 3-6h | spec, demo script, tasks, design brief |
| Build (12-60%) | 3-14.5h | 6-29h | hero feature end to end, then supporting |
| Polish, frozen (60-75%) | 14.5-18h | 29-36h | bugs, UI, empty/error/loading states |
| Demo + story (75-90%) | 18-21.5h | 36-43h | video, README, pitch rehearsal |
| Submit (90-100%) | 21.5-24h | 43-48h | submitted early, buffer for upload problems |
Sleep: in a 48h event, sleep 5-6 hours during the build phase. Tired pitching loses.

## When the user asks to add a feature
Ask three questions, out loud:
1. Is it on the demo path in `spec/demo.md`?
2. Does it make the wow moment stronger?
3. Can it be done and verified before the freeze without touching the hero feature?
If not all three: put it under "Future work" in the README (judges like a roadmap) and move on.

## When behind schedule
Cut in this order: secondary features, then auth/settings (seed a demo user), then live
integrations (replace with cached real responses, labelled as such), then breadth of data.
Never cut: the hero feature, the demo path working end to end, the visual polish of the first screen.

## At feature freeze
List remaining tasks below the cut line and mark them dropped. Switch to the `ui-polish-check`
skill (web pack) or the `qa` agent and harden the demo path.

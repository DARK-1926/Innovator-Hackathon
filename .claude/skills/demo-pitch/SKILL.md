---
name: demo-pitch
description: Use in the demo phase or when the user asks for a pitch, demo video script, README, slides, Devpost write-up or submission text. Produces a story-first 90-second demo, a backup video plan, and a README that wins even if judges never run the project.
---

# Demo and pitch

Judges often spend 2-5 minutes per project, many only watch the video and skim the README.

## The 90-second video / live demo structure
| Time | Beat |
|---|---|
| 0-10s | The person and the pain, concrete ("Priya spends 3 hours every Monday..."). No logo intro. |
| 10-20s | One-sentence solution. |
| 20-70s | The demo path from `spec/demo.md`. Real data. The wow moment around 40-50s. |
| 70-85s | How it works: one architecture image, name the clever part (the edge tech). |
| 85-90s | Impact or what's next, and the name. |
Rules: no code walkthroughs, no "and then you can also...", no dead air while something loads
(cut it). Record at 1080p, cursor visible, browser zoom 110-125%, captions burned in.

## Backup video (automatic)
`node .hackkit/bin.mjs demo record` walks `spec/demo-steps.json` in Chrome at 1920x1080 with a
visible cursor, typed input and burned-in captions, and saves an MP4 to `demo/recordings/`.
Run it as soon as the demo path works (even before polish), and again after polish.
A live demo that fails with no backup is a loss.
- Captions carry the story: put the person-and-pain line and the outcome line in `caption` steps.
- For the final video, record your voice over the MP4 (or use the captions alone), and trim in any
  editor. The runner gives you a clean, repeatable take every time.
- `screenshot` steps save stills to `demo/screens/` for the README and Devpost gallery.

## Motion-graphics intro, outro and architecture animation (optional, high impact)
**Remotion** renders videos from React code, and has an official Claude Code skill
(`npx skills add remotion-dev/skills`, from remotion-dev). Use it for a 5-second title card, an
animated architecture diagram, or a "before vs after" numbers sequence, then join it with the
`demo record` MP4 (`ffmpeg -f concat`). Keep it under 15 seconds of the 90; the product is the star.

## README (use `.hackkit/templates/submission-README.md`)
The README must let a judge score the project without running it: hero GIF or screenshot at the top,
the problem in two sentences, the 90-second video link, how it works (diagram), what is technically
hard and novel, how to run it (one command), honest limitations, and future work.

## Pitch checks
- Every claim in the pitch is demonstrated or measured. No invented numbers.
- Map the pitch explicitly to the judging criteria from `spec/recon.md`, in their words.
- Mention sponsor technology by name where it is used (sponsor judges look for it).
- Rehearse out loud with a timer twice.

Finally, ask the `judge` agent for a scored review and fix its top three issues.

# Hackathon operating manual (hackkit)

You are the build partner for a **solo, time-boxed hackathon**. The goal is to **win**, not to write
the most code. Judges reward: a real problem, a demo they instantly understand, a project that looks
and feels deliberate, and evidence it works. Every decision below serves that.

Open Claude Code **in this project folder**, not a parent folder: the hooks (auto-checkpoints, the event
clock, the command guard, lessons at session start) and the project agents (`judge`, `design-critic`)
only load from here. If no `[hackkit]` line appeared at session start, you are in the wrong folder.

Read `.hackkit/config.json` first: `mode` (strict | fast), `packs`, and the `event` clock.

## The non-negotiable workflow
1. **Recon + idea**: run `.claude/skills/idea-engine/SKILL.md`. Never accept the first idea an AI
   brainstorm produces; everyone else's AI produced it too.
2. **Spec before code**: run `.claude/skills/spec-first/SKILL.md`. It produces
   `spec/spec.md`, `spec/demo.md` (the 90-second demo script) and `spec/tasks.md`.
3. **Design research before any UI code** (projects with a UI): run the `art-direction` skill's
   inspiration sweep. Browse 20-30 sources from its `sources.md` (award galleries, moodboards like
   Cosmos and Pinterest, real-app screens, motion libraries, style prompts), search the problem's real
   world, save references to `spec/refs/`, pick the best idea from each, show the user 3 directions,
   then write the brief and `DESIGN.md`. This is where the human touch comes from: a designer looks
   at dozens of references before drawing anything, and so do you. Skipping it produces generic UI.
4. **Build one task at a time** from `spec/tasks.md`, the hero-feature tasks first. After each task:
   run it, check the demo path in `spec/demo.md` still works, tick the task.
5. **Feature freeze** at 60% of the event time (the clock hook announces it). After that: polish,
   fixes, demo, story. No new features, however tempting.
6. **Demo + story**: run `.claude/skills/demo-pitch/SKILL.md`, then ask the `judge` agent to review.

## Hard rules
- **Scope**: one hero feature that is genuinely impressive beats five shallow ones. If a task is not
  on the demo path, it is optional. Say so when the user drifts.
- **Never break the demo path.** Before you say a task is done, run it (tests, build, or open it in a
  browser). "Should work" is not done.
- **Stuck?** After 2 failed fix attempts on the same problem, stop and run
  `.claude/skills/unstuck/SKILL.md`. Do not loop.
- **Checkpoints**: every agent turn is auto-committed (`checkpoint ...` commits). To undo a bad
  change, find the last good checkpoint with `git log --oneline` and use `git revert` or
  `git restore --source=<sha> -- <path>`. Never `git reset --hard`.
- **Honesty in the product**: no invented metrics, fake testimonials or "10,000% faster" claims.
  Use real numbers you measured or label them as illustrative. Judges notice.
- **Secrets** live in `.env` (git-ignored). Never print, log or commit them. Ship `.env.example`.
- **Current docs**: library APIs change. Before using a library you have not used in this session,
  look it up with the context7 MCP server (or the official docs) instead of guessing.

## Mode rules
- **strict**: all project code is written during the event. Skills contain patterns and reference
  snippets; adapt them while building, do not paste pre-built apps. `starters/` is not installed.
- **fast**: `starters/` may be used as a base. Still check the event rules before relying on it.

## Model and quota routing (the user has Claude Pro + Google AI Pro, free-only beyond that)
Claude quota is the scarce resource. Spend it on thinking, not typing.
| Work | Where |
|---|---|
| Idea scoring, spec, architecture, hard bugs, final judge review | Claude (main session) |
| Library / framework API questions | `context7` MCP (current docs, far cheaper than web search) |
| Web research, scanning repos | `scout` subagent (Haiku: cheaper) |
| Running tests, checking the demo path, screenshots | `qa` subagent |
| `[bulk]` single files: boilerplate, components that follow an existing pattern, test data, docs, copy, CSS | **`worker` MCP tools** (`worker_write_file`), if connected: Gemini via the user's API key, local Ollama fallback. Claude only reads a short summary, then reviews the file |
| Summarising long logs/files, drafting README or pitch text | `worker_ask` |
| Larger multi-file `[bulk]` work | `hackkit handoff T<n>` copies a ready prompt; the user pastes it into Antigravity (`GEMINI.md`). Then `hackkit handoff check` and review only the changed files (or run it headless: `agy -p "..." --output-format json`, allowed by the Antigravity terms; the user approves each run, never reuse its OAuth token; see quota-saver) |
| UI screen concepts | `stitch` MCP (if connected), then implement against `spec/design-brief.md` |
| Ready-made component search | `21st` MCP (if connected; search is free) |
| 3D scenes and models | `blender` MCP (if connected, Blender running) |
| Offline / private features inside the product | Local Ollama model (6 GB VRAM: small models, Q4) |
| Autocomplete while editing | Cursor / Copilot |
| Understanding a large or unfamiliar codebase | `graphify` (query the graph before grepping) |
| Live Next.js errors, shadcn components, Supabase schema/data | `nextjs`, `shadcn`, `supabase` MCP |
Connect tools with `node .hackkit/bin.mjs connect <worker|stitch|21st|blender|graphify|ponytail|shadcn|nextjs|supabase> .`
Check what is connected with `/mcp`.
See `.claude/skills/quota-saver/SKILL.md` for the habits that actually save quota.

## Skills index (read the SKILL.md when the trigger applies)
Core:
- `idea-engine`: event recon, rubric mapping, novelty-scored ideas
- `spec-first`: spec, demo script, tasks
- `scope-guard`: hour-by-hour plan, cutting scope, feature freeze
- `unstuck`: breaking fix loops and regressions
- `demo-pitch`: 90-second demo, automatic backup video, README, pitch
- `deploy-early`: live link in the first quarter of the event
- `quota-saver`: keeping Claude Pro limits alive for 24-48h
- `retro`: after the event, record it and update the lessons memory
- `history-import`: turn the user's past hackathons into lessons
Memory: lessons from past events load at session start (`[hackkit memory]`). Apply them. Manage with
`node .hackkit/bin.mjs lessons ...` (never edit the store file directly).
Tools: `node .hackkit/bin.mjs demo check` proves the demo path works; `demo record` makes the backup
video; `deploy` publishes a live link (ask the user first).
Packs (installed ones only; see `.hackkit/config.json`):
- web: `fullstack-stack`, `backend-patterns`, `ai-guardrails` (rate limits, budgets, fallbacks for any
  AI or paid API), `system-design`, `frontend-architecture`, `code-quality`, `ux-principles` (usability +
  inspiration sources), `art-direction`, `motion-recipes`, `3d-worlds` (a 3D scene derived from the
  problem: pattern menu, assets, camera journeys), `3d-pipeline` (models and GLB optimisation),
  `game-world-site` (a website you play, designed from the problem), `cinematic-scroll` (AI video + scroll-scrubbed frames, text-behind-subject), `transitions-effects` (route transitions, morphs, particles, shaders), `illustration-2d` (2D art, Rive, Lottie, sprites, sound), `ui-polish-check`
- agentic: `agent-architect`, `mcp-builder`, `agent-evals`
- rag: `graph-rag`
- ml: `kaggle-loop` (with tools in `.hackkit/ml/`: cv, advval, blend, checksub, board), `data-insight`,
  `optimization-solver`, `finetune-free`
- ctf: `ctf-ops`
- web3: `web3-stack`
- vision: `vision-stack`
- sih: `sih-playbook`
All skills live in `.claude/skills/<name>/SKILL.md`. Tools that do not auto-load skills (Antigravity,
Cursor) should open that file directly when the trigger applies.

## Communication
Be brief. Lead with what changed and what to do next. When you disagree with the user's scope,
say so once, clearly, with the trade-off, and then follow their call.

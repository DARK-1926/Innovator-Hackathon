---
name: quota-saver
description: Use when Claude usage limits are a concern, at the start of a long event, or when the user mentions running out of Claude, Gemini or Antigravity quota. Describes routing and habits that measurably reduce usage.
---

# Quota saver

Most third-party "token saver" tools underdeliver: independent tests found Caveman at about 8.5%
against 65% advertised, rtk only affecting shell output (Claude Code's own Read and Grep bypass it), and
rtk + headroom + caveman together trimming a real bill by about 3.7%. The exception is **Ponytail**
(JetBrains' test: the only one that worked, ~10% per task, by making the agent write less code).
It is available as `hackkit connect ponytail` (pinned v5.3.3, project scope). For large codebases,
**Graphify** (`hackkit connect graphify`) replaces repeated grep/read passes with graph queries.

What does work: sending less context, fewer times, to the right model.

## The levers that move the weekly limit (check these first)
Opus burns the Pro weekly limit several times faster than Sonnet. Parallel sessions and subagents
each re-read the context, so 3 sessions cost about 3x.
| Lever | Do this |
|---|---|
| Model | Kit projects default to **Sonnet** (`.claude/settings.json`). Switch with `/model opus` only for the spec, architecture and a stuck bug, then back to `/model sonnet`. |
| Effort | Keep thinking effort low or medium for edits; high only for design and debugging. |
| Sessions | One working session at a time. No parallel "blind test" or review sessions unless the user asks. |
| Subagents | Only `scout` (Haiku) by default. A general-purpose subagent on Opus costs as much as a new session. |
| Context | `/clear` after every finished task; `/compact` when a session passes about half its window. `/context` shows what is filling it. |
| Output | Short replies: no recap of what the user can see, no repeating code back, diffs not whole files. (The idea behind Caveman; worth about 8%, free.) |
| Docs | Look up library APIs with the `context7` MCP (user scope) instead of web searches and trial-and-error. |
| Bulk code | `hackkit handoff T<n>` copies a ready prompt for Antigravity; paste it there, or run it headless with `agy -p` (step 4). Then `hackkit handoff check` lets Claude review only the changed files. |
| Status | The `claude-hud` plugin shows context use live in the status line. |

## Habits (biggest effect first)
1. **Short sessions.** Every turn resends the conversation. Use `/clear` between tasks; `spec/`
   files carry the state, so a fresh session loses nothing.
2. **Plan once, then execute.** A precise `spec/tasks.md` entry gets the job done in 1-2 turns
   instead of 6 rounds of clarification.
3. **Delegate reading.** Research, doc lookups and repo scans go to the `scout` agent (Haiku).
   Test runs and checks go to the `qa` agent. Only their summary enters the main context.
4. **Route bulk work out of Claude.** Writing a file costs output tokens, the most expensive kind.
   If the `worker` MCP server is connected, hand `[bulk]` single-file tasks to `worker_write_file`:
   - Give it precise instructions and `context_files` (spec, design brief, a similar existing file).
   - It writes the file itself and returns one line; then review the file (read it or run it).
   - Use `worker_ask` to summarise long logs or files instead of reading them into context.
   - `backend: "local"` forces Ollama (offline/private); default `auto` tries Gemini first.
   - Never delegate security-sensitive code, tricky logic or multi-file refactors.
   Bigger `[bulk]` work: run `hackkit handoff T<n>` (writes `.hackkit/handoff/T<n>.md` and copies it to
   the clipboard); the user pastes it into an Antigravity agent. Afterwards `hackkit handoff check`
   shows the notes and changed files, so Claude reviews a diff instead of rereading the project.
   Antigravity uses `GEMINI.md`
   (its quota refreshes on a ~5-hour cycle and lockouts have been reported; keep it off the critical
   path).
   **Headless (allowed since the Antigravity terms checked 2026-12-02, item 6):** Claude may call
   `agy -p "<prompt from .hackkit/handoff/T<n>.md>" --output-format json` as a tool, after the user has
   signed in once with an interactive `agy`. Rules: the user approves each run (no
   `--dangerously-skip-permissions`; use `permissions.allow` in `~/.gemini/antigravity-cli/settings.json`
   if they want fewer prompts); never read or reuse its OAuth token in other tools; never use it as a raw
   model proxy; then `hackkit handoff check` and review the diff. Copy-paste stays the fallback.
5. **Point, don't paste.** Reference files by path; never paste whole logs. Pipe long output through
   `tail -50` or a grep for the error.
6. **Pick the model per job.** Use the strongest model for spec and architecture; a faster one for
   routine edits.
7. **Front-load the hard thinking** in hours 0-6 when quota is full. Keep a reserve for the final
   judge review and last-minute bugs.

## Check the worker
`worker_status` shows whether Gemini and Ollama are configured and how many worker calls ran today.

## When Claude quota runs out mid-event
- Continue `[bulk]` and polish tasks in Antigravity using `GEMINI.md`.
- Use Cursor for small edits.
- Use a local Ollama model only for small, well-scoped edits; a 6 GB GPU runs 3-4B models, which
  are not reliable for multi-file changes.
